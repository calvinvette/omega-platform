"""Provision the initial, explicitly approved HostUI development installation."""
import argparse
import os
from pathlib import Path
import re
import runpy
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory

from . import verify

STACK = verify.ROOT / 'omega-stack'
MANAGER = STACK / 'scripts' / 'config-manager'
TOKENS = ('HOSTUI_STACK_TOKEN', 'HOSTUI_VIEWER_TOKEN', 'HOSTUI_RUNTIME_TOKEN')


def parse(path):
    return runpy.run_path(str(MANAGER))['parse_env'](path)


def provision(path, approval):
    digest = verify.audit(verify.load())
    if approval != digest:
        raise ValueError('Explicit approval must match the audited development package')
    if path.is_symlink() or not path.is_file():
        raise ValueError('Initialize the local Stack .env with scripts/config-manager first')
    before = path.read_bytes()
    manager = runpy.run_path(str(MANAGER))
    values, comments = manager['parse_env'](path)
    verify.check_source(values)
    settings = runpy.run_path(str(STACK / 'deploy' / 'tools' / 'registry.py'))['registration_settings']
    settings(values)
    if values.get('HOSTUI_STACK_DIGEST') not in (None, '', digest):
        raise ValueError('Existing package approval differs. Review the upgrade and generation separately')
    for key in TOKENS:
        values[key] = values.get(key) or secrets.token_urlsafe(32)
    if len({values[k] for k in TOKENS}) != 3 or not all(re.fullmatch('[A-Za-z0-9_-]{32,}', values[k]) for k in TOKENS):
        raise ValueError('Use three distinct URL-safe credentials of at least 32 characters')
    values['HOSTUI_STACK_DIGEST'] = digest
    content = manager['render_env'](manager['load_manifest'](), values, comments, example=False)
    # Keep the candidate private even when the caller has a permissive umask. Only install a valid file.
    with TemporaryDirectory(dir=path.parent, prefix='.env.') as tmp:
        candidate = Path(tmp) / '.env'
        candidate.touch(mode=0o600)
        candidate.write_text(content, encoding='utf-8')
        subprocess.run([sys.executable, MANAGER, 'status'], check=True, capture_output=True,
                       env={**os.environ, 'OMEGA_ENV_FILE': str(candidate)})
        parsed, _ = manager['parse_env'](candidate)
        if any(parsed.get(k) != v for k, v in values.items()) or path.read_bytes() != before:
            raise ValueError('Configuration changed during provisioning')
        os.replace(candidate, path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--approve', required=True, help='Reviewed sha256 digest from releases/compatibility.json')
    args = parser.parse_args()
    try:
        provision(STACK / '.env', args.approve)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f'Configuration rejected: {error}')
    print('Provisioned omega-stack/.env. Restart the pipeline and web services to activate the settings.')
