"""Render a private TLS front end from kubectl get services -o json. Never apply or read keys."""
import argparse
import json
import re
import sys

from manage import PORTS, paths

# Use ports from the actual ClusterIP Services. Internal Kafka listeners advertise
# cluster DNS and plaintext and must never be repurposed for an external client.
PROTOCOLS = {
    'stack': {key: value for key, value in PORTS['stack'].items() if value != 'kafka'},
    'factory': {(name, port): 'https' for name, port in [
        ('gitlab', 80), ('jenkins', 8080), ('nexus', 8081), ('argocd-server', 8080),
        ('plane', 80), ('factory-mlflow', 5000),
    ]},
}


def cluster_routes(services, selected, project, namespace):
    available = set()
    for svc in services:
        meta, spec = svc.get('metadata', {}), svc.get('spec', {})
        if (svc.get('kind') != 'Service' or meta.get('namespace') != namespace
                or spec.get('type', 'ClusterIP') != 'ClusterIP' or spec.get('externalIPs')):
            continue
        for port in spec.get('ports', []):
            if port.get('protocol', 'TCP') == 'TCP':
                available.add((meta['name'], port['port']))
    rows = []
    for choice in selected:
        name, private, public = choice.split(':')
        key = (name, int(private))
        protocol = PROTOCOLS[project].get(key)
        if not protocol or key not in available or not 1024 <= int(public) <= 65535:
            raise ValueError('Unsupported service, namespace or port: ' + choice)
        backend = f'{name}:{key[1]}'
        if any(r['port'] == int(public) or r['backend'] == backend for r in rows):
            raise ValueError('Duplicate listener or backend: ' + choice)
        rows.append({'name': name, 'protocol': protocol, 'backend': backend, 'port': int(public)})
    if not rows:
        raise ValueError('Select at least one Service port')
    return sorted(rows, key=lambda row: row['port'])


def manifest(services, selected, *, project, image, host, namespace, secret):
    paths(host, {})
    for value in (namespace, secret, *host.split('.')):
        if not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', value):
            raise ValueError('Supply DNS labels for namespace, secret and host')
    if not re.fullmatch(r'[a-z0-9][a-z0-9.\-/:_]+@sha256:[0-9a-f]{64}', image):
        raise ValueError('Supply the published TLS image pinned by sha256 digest')
    routes = cluster_routes(services, selected, project, namespace)
    name = 'omega-' + project + '-tls'
    labels = {'app.kubernetes.io/name': name}
    meta = {'name': name, 'namespace': namespace, 'labels': labels}
    ports = [{'name': 'tls-' + str(r['port']), 'port': r['port'], 'targetPort': r['port']} for r in routes]
    container = {
        'name': 'tls', 'image': image,
        'env': [{'name': 'TLS_HOST', 'value': host}, {'name': 'TLS_ROUTES', 'value': json.dumps(routes)}],
        'ports': [{'containerPort': p['port'], 'name': p['name']} for p in ports],
        'securityContext': {'readOnlyRootFilesystem': True, 'allowPrivilegeEscalation': False,
                            'capabilities': {'drop': ['ALL']}},
        'volumeMounts': [{'name': 'certificate', 'mountPath': '/run/tls', 'readOnly': True}],
        'readinessProbe': {'tcpSocket': {'port': ports[0]['port']}, 'periodSeconds': 5},
        'resources': {'requests': {'cpu': '20m', 'memory': '32Mi'}},
    }
    pair = {'secretName': secret, 'defaultMode': 0o440,
            'items': [{'key': key, 'path': key} for key in ('tls.crt', 'tls.key')]}
    pod = {'automountServiceAccountToken': False, 'enableServiceLinks': False,
           'securityContext': {'runAsNonRoot': True, 'runAsUser': 65532, 'runAsGroup': 65532,
                               'fsGroup': 65532, 'seccompProfile': {'type': 'RuntimeDefault'}},
           'volumes': [{'name': 'certificate', 'secret': pair}], 'containers': [container]}
    selector = {'matchLabels': labels}
    return {'apiVersion': 'v1', 'kind': 'List', 'items': [
        {'apiVersion': 'apps/v1', 'kind': 'Deployment', 'metadata': meta,
         'spec': {'replicas': 1, 'selector': selector,
                  'template': {'metadata': {'labels': labels}, 'spec': pod}}},
        {'apiVersion': 'v1', 'kind': 'Service', 'metadata': meta,
         'spec': {'type': 'ClusterIP', 'selector': labels, 'ports': ports}},
        {'apiVersion': 'networking.k8s.io/v1', 'kind': 'NetworkPolicy', 'metadata': meta,
         'spec': {'podSelector': selector, 'policyTypes': ['Ingress'], 'ingress': [{
             'from': [{'podSelector': {'matchLabels': {'omega-tls-client': project}}}],
             'ports': [{'protocol': 'TCP', 'port': p['port']} for p in ports],
         }]}},
    ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, choices=PROTOCOLS)
    for name in ('host', 'namespace', 'secret', 'image'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--route', dest='selected', action='append', required=True,
                        metavar='SERVICE:BACKEND_PORT:TLS_PORT')
    args = parser.parse_args()
    try:
        print(json.dumps(manifest(json.load(sys.stdin)['items'], **vars(args)), indent=2))
    except (KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
