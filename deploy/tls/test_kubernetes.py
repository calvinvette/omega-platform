import json
import unittest

from kubernetes import manifest


IMAGE = 'registry.example.org/omega/tls@sha256:' + 'a' * 64


def service(name, port, kind='ClusterIP', namespace='omega-test'):
    return {'kind': 'Service', 'metadata': {'name': name, 'namespace': namespace},
            'spec': {'type': kind, 'ports': [{'port': port}]}}


def render(services, routes, project='stack', image=IMAGE):
    return manifest(services, routes, project=project, image=image, host='omega.example.org',
                    namespace='omega-test', secret='external-cert')


class ClusterTLS(unittest.TestCase):
    def test_mounted_pair_only_and_private_service(self):
        doc = render([service('postgres', 5432), service('spark-connect', 15002)],
                     ['postgres:5432:5432', 'spark-connect:15002:15002'])
        deployment, svc, policy = doc['items']
        self.assertEqual(svc['spec']['type'], 'ClusterIP')
        self.assertEqual(policy['spec']['podSelector']['matchLabels'], svc['spec']['selector'])
        self.assertNotIn('namespaceSelector', str(policy))
        pod = deployment['spec']['template']['spec']
        self.assertFalse(pod['automountServiceAccountToken'])
        self.assertTrue(pod['securityContext']['runAsNonRoot'])
        secret = pod['volumes'][0]['secret']
        self.assertEqual(secret['secretName'], 'external-cert')
        self.assertEqual([x['key'] for x in secret['items']], ['tls.crt', 'tls.key'])
        self.assertNotIn('stringData', json.dumps(doc))
        container = pod['containers'][0]
        self.assertTrue(container['volumeMounts'][0]['readOnly'])
        self.assertTrue(container['securityContext']['readOnlyRootFilesystem'])
        env = {entry['name']: entry['value'] for entry in container['env']}
        routes = json.loads(env['TLS_ROUTES'])
        self.assertEqual([r['protocol'] for r in routes], ['postgres', 'grpc'])
        self.assertEqual(routes[0]['backend'], 'postgres:5432')

    def test_factory_maps_only_selected_frontends(self):
        doc = render([service('jenkins', 8080), service('plane-db', 5432)],
                     ['jenkins:8080:8180'], project='factory')
        self.assertEqual([p['port'] for p in doc['items'][1]['spec']['ports']], [8180])
        self.assertNotIn('plane-db', json.dumps(doc))
        with self.assertRaises(ValueError):
            render([service('plane-db', 5432)], ['plane-db:5432:5432'], project='factory')

    def test_undeclared_or_external_backends_and_ambiguous_ports_are_rejected(self):
        for services, routes in [
            ([], []), ([], ['web:3000:3000']),
            ([service('web', 3000, 'ExternalName')], ['web:3000:3000']),
            ([service('web', 3000, namespace='other')], ['web:3000:3000']),
            ([service('web', 3000)], ['web:3000:443']),
            ([service('web', 3000)], ['web:3000:3000'] * 2),
            ([service('web', 3000)], ['web:3000:3000', 'web:3000:3001']),
            ([service('web', 3000)], ['web:3000:65536']),
            ([service('kafka', 29092)], ['kafka:29092:9092']),
            ([service('kafka', 9093)], ['kafka:9093:9093']),
            ([service('redis', 6379)], ['redis:1234:6379']),
        ]:
            with self.subTest(routes=routes), self.assertRaises(ValueError):
                render(services, routes)
        with self.assertRaises(ValueError):
            render([service('web', 3000)], ['web:3000:3000'], image='floating:latest')
