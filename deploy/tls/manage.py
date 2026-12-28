"""Run one external TLS container per project on a Linux host with rootless Podman."""
import argparse
import concurrent.futures
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import ssl
import struct
import subprocess
import time

HERE = Path(__file__).resolve().parent
IMAGE = 'localhost/omega-platform-tls:local'
LOOPBACK = '169.254.1.1'  # explicit pasta mapping to the operator's loopback interface
PORTS = {
    'hostui': {('vite', 5184): 'https'},
    'stack': {
        ('postgres', 5432): 'postgres', ('redis', 6379): 'redis',
        ('rustfs', 9000): 'https', ('rustfs', 9001): 'https',
        ('lakefs', 8000): 'https', ('opensharing', 8090): 'https', ('delta-sharing', 8085): 'https',
        ('kafka', 9092): 'kafka', ('kafka', 19092): 'kafka', ('mlflow', 5000): 'https',
        ('neo4j', 7474): 'https', ('neo4j', 7687): 'bolt', ('unity-catalog', 8080): 'https',
        ('spark-master', 8080): 'https', ('spark-worker', 8081): 'https', ('spark-connect', 15002): 'grpc',
        ('airflow-webserver', 8080): 'https', ('pipeline', 8000): 'https', ('web', 3000): 'https',
    },
    'factory': {('gateway', port): 'https' for port in (8180, 8181, 8182, 8183, 8929, 15000)},
}
FACTORY = {8180: 'jenkins', 8181: 'nexus', 8182: 'argocd', 8183: 'plane', 8929: 'gitlab', 15000: 'mlflow'}


def engine(*args, native=True, capture=False):
    env = os.environ.copy()
    if native:
        for name in ('CONTAINER_HOST', 'CONTAINER_CONNECTION', 'DOCKER_HOST'):
            env.pop(name, None)
        env['CONTAINERS_CONF_OVERRIDE'] = str(HERE / 'native.conf')
    return subprocess.run(['podman', *args], env=env, text=True, check=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def bindings(project, native):
    ids = engine('ps', '--filter', f'label=com.docker.compose.project=omega-{project}',
                 '-q', native=native, capture=True).split()
    if not ids:
        raise ValueError('Start omega-' + project + ' before publishing its TLS ports')
    fmt = '{{index .Config.Labels "com.docker.compose.service"}} {{json .NetworkSettings.Ports}}'
    for row in engine('inspect', '--format', fmt, *ids, native=native, capture=True).splitlines():
        service, raw = row.split(' ', 1)
        for key, maps in (json.loads(raw) or {}).items():
            port, proto = key.split('/')
            for item in maps or []:
                if proto != 'tcp':
                    raise ValueError('Unclassified transport ' + key)
                yield service, int(port), item['HostIp'], int(item['HostPort'])


def catalog(project, rows, *, preview=False):
    expected = PORTS[project].copy()
    routes = []
    for service, port, bind, public in rows:
        if not preview and bind != '127.0.0.1':
            raise ValueError(f'Bind {service} port {public} to 127.0.0.1 before enabling external TLS')
        protocol = expected.pop((service, port), None)
        if not protocol or public in {r['port'] for r in routes}:
            raise ValueError(f'Unexpected or duplicate port {service} {port}')
        routes.append({'name': FACTORY[port] if project == 'factory' else service,
                       'port': public, 'backend': f'{LOOPBACK}:{public}', 'protocol': protocol})
    if expected:
        raise ValueError(f'Missing published service ports {sorted(expected)}')
    return sorted(routes, key=lambda r: r['port'])


def addresses(supplied):
    if not supplied:
        interfaces = json.loads(subprocess.check_output(['ip', '-j', '-4', 'addr', 'show', 'up', 'scope', 'global']))
        supplied = [info['local'] for dev in interfaces for info in dev['addr_info'] if info['scope'] == 'global']
    for address in supplied:
        ip = ipaddress.IPv4Address(address)
        if ip.is_loopback or ip.is_multicast or ip.is_unspecified:
            raise ValueError('Supply a non-loopback interface address')
    if not supplied:
        raise ValueError('No active external IPv4 interface')
    return sorted(set(supplied))


def paths(host, env):
    if not host or not re.fullmatch(r'(?:[a-z0-9-]+\.)+[a-z]{2,63}', host):
        raise ValueError('Set TLS_HOST to the name on the external certificate')
    return (Path(env.get('TLS_CERT_FILE', f'/etc/ssl/certs/{host}.crt')),
            Path(env.get('TLS_KEY_FILE', f'/etc/ssl/certs/{host}.key')))


def verify(host, cert, routes, ips, offset=0):
    first = cert.read_text().split('-----END CERTIFICATE-----')[0] + '-----END CERTIFICATE-----'
    expected = ssl.PEM_cert_to_DER_cert(first)
    context = ssl.create_default_context()
    h2 = ssl.create_default_context()
    h2.set_alpn_protocols(['h2'])

    def probe(pair):
        address, route = pair
        port = route['port'] + offset
        grpc = route['protocol'] == 'grpc'
        for attempt in range(6):
            try:
                with socket.create_connection((address, port), timeout=5) as sock:
                    if route['protocol'] == 'postgres':
                        sock.sendall(struct.pack('!II', 8, 80877103))
                        if sock.recv(1) != b'S':
                            raise OSError('PostgreSQL refused TLS')
                    with (h2 if grpc else context).wrap_socket(sock, server_hostname=host) as secure:
                        if secure.getpeercert(binary_form=True) != expected:
                            raise ValueError(f'Certificate does not match the external file at {address}:{port}')
                        if grpc and secure.selected_alpn_protocol() != 'h2':
                            raise ValueError('Spark Connect did not negotiate HTTP/2')
                        return
            except OSError as error:
                if attempt == 5:
                    raise RuntimeError(f'{address}:{port} failed TLS verification') from error
                time.sleep(.4)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(probe, [(ip, r) for ip in ips for r in routes]))
    print(f'{host} • verified {len(routes)} TLS ports on {", ".join(ips)}')


def publish(name, host, routes, ips, offset):
    cert, key = (p.resolve(strict=True) for p in paths(host, os.environ))
    if key.stat().st_mode & 0o027:
        raise PermissionError('Use a private key with mode 0600 or 0640')
    checked = subprocess.run(['openssl', 'verify', '-purpose', 'sslserver', '-untrusted', cert,
                              '-verify_hostname', host, cert], capture_output=True)
    if checked.returncode:
        raise ValueError('Check TLS trust chain, expiration, server use and hostname')
    opts = ['--read-only', '--group-add', 'keep-groups', '--cap-drop', 'all',
            '--security-opt', 'no-new-privileges', '--pids-limit', '128',
            '-v', f'{cert}:/run/tls/tls.crt:ro', '-v', f'{key}:/run/tls/tls.key:ro',
            '-e', f'TLS_HOST={host}', '-e', 'TLS_ROUTES=' + json.dumps(routes)]
    engine('run', '--rm', '--network=none', *opts, IMAGE, '-check')
    ports = []
    for address in ips:
        for route in routes:
            port = route['port']
            ports.extend(['-p', f'{address}:{port + offset}:{port}'])
    engine('run', '-d', '--replace', '--name', name, '--restart', 'no' if offset else 'unless-stopped',
           '--network=pasta:--map-host-loopback,' + LOOPBACK, *ports, *opts, IMAGE, capture=True)
    verify(host, cert, routes, ips, offset)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['build', 'preview', 'up', 'reload', 'verify', 'stop'])
    parser.add_argument('--project', choices=[*PORTS, 'all'], default='all')
    parser.add_argument('--host', default=os.getenv('TLS_HOST'))
    parser.add_argument('--bind', action='append', help='Publish only on this IPv4 address (repeatable)')
    parser.add_argument('--native-stack', action='store_true', help='Stack also uses native Linux Podman')
    args = parser.parse_args()
    if args.action == 'build':
        engine('build', '-t', IMAGE, '-f', str(HERE / 'Containerfile'), str(HERE))
        return
    for project in (PORTS if args.project == 'all' else [args.project]):
        name = 'omega-' + project + '-tls'
        if args.action == 'stop':
            engine('stop', '--ignore', name)
            continue
        if project == 'hostui' and args.project == 'all' and not engine(
                'ps', '--filter', 'label=com.docker.compose.project=omega-hostui', '-q', capture=True).strip():
            continue  # The dev server is optional. The registered app is served by Stack.
        preview = args.action == 'preview'
        routes = catalog(project, bindings(project, project != 'stack' or args.native_stack), preview=preview)
        if preview:
            try:
                publish(name + '-preview', args.host, routes, ['127.0.0.1'], 20000)
            finally:
                engine('rm', '-f', '--ignore', name + '-preview')
        elif args.action == 'verify':
            verify(args.host, paths(args.host, os.environ)[0], routes, addresses(args.bind))
        else:
            publish(name, args.host, routes, addresses(args.bind), 0)


if __name__ == '__main__':
    main()
