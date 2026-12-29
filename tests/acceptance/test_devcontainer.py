"""Guard both standalone consumer builds and the recursive Platform workspace."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT / 'omega-devcontainer'


class DevContainerTests(unittest.TestCase):
    def test_every_consumer_uses_the_released_recipe(self):
        pins = json.loads((ROOT / 'releases/compatibility.json').read_bytes())['gitlinks']
        self.assertIn('omega-llm-router', pins)
        revision = pins['omega-devcontainer']
        command = [sys.executable, '-B', str(SHARED / 'scripts/render.py'), '--check', '--ref', revision]
        consumers = [str(ROOT / name) for name in sorted(pins) if name != SHARED.name]
        # The parent checkout may have a local name such as 'release' or 'workspace'.
        subprocess.run([*command, '--name', 'omega-platform', str(ROOT)], check=True)
        subprocess.run([*command, *consumers], check=True)

    def test_shared_definition_matches_the_platform_runtime(self):
        manifest = json.loads((ROOT / 'releases/compatibility.json').read_bytes())
        recipe = (SHARED / 'Dockerfile').read_text()
        self.assertIn(f'/node/v{manifest["node"]}/bin:', recipe)
        definition = json.loads((SHARED / '.devcontainer/devcontainer.json').read_bytes())
        self.assertEqual(definition['build'], {'dockerfile': '../Dockerfile', 'context': '..'})
        self.assertEqual(definition['remoteUser'], 'vscode')
        self.assertEqual(definition['containerUser'], 'vscode')
        self.assertEqual(definition['postCreateCommand'], ['omega-init'])
        self.assertEqual(definition['remoteEnv'], {
            key: '${localEnv:' + key + '}'
            for key in ('OMEGA_LLM_URL', 'OMEGA_LLM_MODEL', 'OMEGA_LLM_CONTEXT', 'OMEGA_LLM_ISSUER')
        })
        self.assertEqual(definition['mounts'], [
            'source=omega-${devcontainerId}-state,target=/home/vscode/.omega,type=volume'
        ])


if __name__ == '__main__':
    unittest.main()
