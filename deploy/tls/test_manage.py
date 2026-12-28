import subprocess
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import manage


class Publication(unittest.TestCase):
    def test_untrusted_renewal_never_replaces_a_live_gateway(self):
        with tempfile.TemporaryDirectory() as root:
            cert, key = Path(root) / 'server.crt', Path(root) / 'server.key'
            subprocess.run(['openssl', 'req', '-x509', '-newkey', 'ec', '-pkeyopt',
                            'ec_paramgen_curve:P-256', '-nodes', '-days', '1',
                            '-subj', '/CN=example.org', '-addext', 'subjectAltName=DNS:example.org',
                            '-out', cert, '-keyout', key], check=True, capture_output=True)
            with patch.object(manage, 'paths', return_value=(cert, key)), patch.object(
                    manage, 'engine') as engine, patch.object(manage, 'verify'):
                with self.assertRaisesRegex(ValueError, 'trust'):
                    manage.publish('test', 'example.org', [], [], 0)
                engine.assert_not_called()

    def test_dev_server_is_a_separate_https_origin(self):
        row, = manage.catalog('hostui', [('vite', 5184, '127.0.0.1', 5184)])
        self.assertEqual((row['port'], row['protocol']), (5184, 'https'))

    def mappings(self):
        return [(name, port, '127.0.0.1', 10432 + index)
                for index, (name, port) in enumerate(manage.PORTS['stack'])]

    def test_every_listener_has_exactly_one_backend(self):
        routes = manage.catalog('stack', self.mappings())
        self.assertEqual(len(routes), 19)
        self.assertEqual(sorted(r['protocol'] for r in routes if r['protocol'] != 'https'),
                         ['bolt', 'grpc', 'kafka', 'kafka', 'postgres', 'redis'])
        self.assertIn({'name': 'postgres', 'protocol': 'postgres', 'port': 10432,
                       'backend': '169.254.1.1:10432'}, routes)
        factory = manage.catalog('factory', [('gateway', port, '127.0.0.1', port)
                                              for _, port in manage.PORTS['factory']])
        self.assertEqual(len(factory), 6)
        self.assertTrue(all(r['protocol'] == 'https' for r in factory))

    def test_no_external_cleartext_or_unclassified_port(self):
        rows = self.mappings()
        for invalid in (rows[1:], rows + [('new', 8888, '127.0.0.1', 8888)], rows + [rows[0]],
                        [(*rows[0][:2], '0.0.0.0', 5432), *rows[1:]]):
            with self.assertRaises(ValueError):
                manage.catalog('stack', invalid)

    def test_host_specific_certificates_and_no_wildcard_publication(self):
        for server in ('node1', 'node2'):
            host = server + '.example.org'
            self.assertEqual(manage.paths(host, {}), (Path('/etc/ssl/certs', host + '.crt'),
                                                      Path('/etc/ssl/certs', host + '.key')))
        for ip in ('127.0.0.1', '0.0.0.0', '::1', '224.0.0.1', 'host.example'):
            with self.assertRaises(ValueError):
                manage.addresses([ip])
        self.assertEqual(manage.addresses(['198.51.100.42', '192.0.2.10', '192.0.2.10']),
                         ['192.0.2.10', '198.51.100.42'])
