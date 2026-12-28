"""Provision only private, disposable Stack configuration during CI."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from releases import configure, verify


class ConfigTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / '.env'
        self.digest = verify.load()['packages'][0]['digest']
        subprocess.run([sys.executable, configure.MANAGER, 'init'], check=True, capture_output=True,
                       env={**os.environ, 'OMEGA_ENV_FILE': str(self.path)})

    def test_private_distinct_stable_tokens_and_preserved_settings(self):
        original, _ = configure.parse(self.path)
        configure.provision(self.path, self.digest)
        configured, _ = configure.parse(self.path)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(configured['HOSTUI_STACK_DIGEST'], self.digest)
        tokens = {configured[key] for key in configure.TOKENS}
        self.assertEqual(len(tokens), 3)
        self.assertTrue(all(len(token) >= 43 for token in tokens))
        self.assertTrue(all(configured[k] == v for k, v in original.items() if not k.startswith('HOSTUI_')))
        configure.provision(self.path, self.digest)
        self.assertTrue(configured == configure.parse(self.path)[0])

    def test_incorrect_approval_does_not_write(self):
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            configure.provision(self.path, 'sha256:' + '0' * 64)
        self.assertTrue(before == self.path.read_bytes())

    def test_invalid_lease_schedule_and_generation_do_not_install(self):
        initial = self.path.read_text()
        for name, value in [('GENERATION', '0'), ('RENEW_SECONDS', '30'), ('LEASE_SECONDS', '5')]:
            candidate = initial + f'\nHOSTUI_{name}={value}\n'
            self.path.write_text(candidate)
            with self.subTest(name=name), self.assertRaises(ValueError):
                configure.provision(self.path, self.digest)
            self.assertTrue(self.path.read_text() == candidate)

    def test_reused_credentials_are_rejected_without_replacing_them(self):
        configure.provision(self.path, self.digest)
        values, _ = configure.parse(self.path)
        body = self.path.read_text().replace(values[configure.TOKENS[0]], values[configure.TOKENS[1]])
        self.path.write_text(body)
        with self.assertRaises(ValueError):
            configure.provision(self.path, self.digest)
        self.assertTrue(self.path.read_text() == body)
