"""Audit a recursive Omega development checkout before building or activating it."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'releases' / 'compatibility.json'


def load():
    return json.loads(MANIFEST.read_text(encoding='utf-8'))


def git(*args, cwd=ROOT):
    return subprocess.check_output(['git', *args], cwd=cwd, text=True).strip()


def pins(revision=None):
    output = git('ls-tree', revision) if revision else git('ls-files', '--stage')
    links = {}
    for line in output.splitlines():
        if line.startswith('160000 '):
            fields, path = line.split('\t', 1)
            links[path] = fields.split()[2 if revision else 1]
    return links


def validate(release, expected):
    supported = {'schemaVersion': 1, 'channel': 'development', 'node': '26.15.1', 'protocolMajor': 1,
                 'migrationLevels': {'hostuiState': 1, 'stackPostgres': 0}}
    actual = {key: release.get(key) for key in supported}
    if json.dumps(actual, sort_keys=True) != json.dumps(supported, sort_keys=True):
        raise ValueError('Unsupported development runtime, protocol or migration level')
    if not {'omega-hostui', 'omega-stack'} <= expected.keys() or release.get('gitlinks') != expected:
        raise ValueError('Release revisions do not match the submodule pins')
    descriptor = {'id': 'omega-stack', 'api': 1, 'action': 'pipeline.readiness', 'version': '1.0.0'}
    body = json.dumps(descriptor, sort_keys=True, separators=(',', ':')).encode()
    digest = 'sha256:' + hashlib.sha256(body).hexdigest()
    allowed = [{**descriptor, 'digest': digest, 'approved': True}]
    # Comparing JSON also distinguishes booleans from integers and rejects extra fields.
    if json.dumps(release.get('packages'), sort_keys=True) != json.dumps(allowed, sort_keys=True):
        raise ValueError('Unknown or unapproved solution package')
    return digest


def check_source(env):
    source = env.get('HOSTUI_SOURCE') or '../omega-hostui'
    if (ROOT / 'omega-stack' / source).resolve() != ROOT / 'omega-hostui':
        raise ValueError('Use the audited sibling omega-hostui for a release build')


def rollback_target(previous, expected):
    old = pins(previous)
    changes = {name: sha for name, sha in old.items() if expected.get(name) != sha}
    additions = sorted(expected.keys() - old.keys())
    if not changes and not additions:
        raise ValueError('Rollback pins must refer to a different baseline')
    packages = []
    path = 'releases/compatibility.json'
    if git('ls-tree', previous, '--', path):
        prior = json.loads(git('show', f'{previous}:{path}'))
        validate(prior, old)
        packages = prior['packages']
    result = {'platform': previous, 'packages': packages, **changes}
    if additions:
        result['removeGitlinks'] = additions
    return result


def audit(release):
    expected = pins('HEAD')
    if expected != pins() or git('diff', '--name-only', 'HEAD', '--', '.gitmodules', 'releases/compatibility.json'):
        raise ValueError('Release manifest and submodule pins must match the committed parent')
    check_source(os.environ)
    digest = validate(release, expected)
    rollback = release['rollback']
    previous = rollback['platform']
    if not re.fullmatch('[a-f0-9]{40}', previous) or subprocess.run(
        ['git', 'merge-base', '--is-ancestor', previous, 'HEAD'], cwd=ROOT, stderr=subprocess.DEVNULL
    ).returncode:
        raise ValueError('Missing rollback ancestor. Use a full-history clone of the parent')
    target = rollback_target(previous, expected)
    if json.dumps(rollback, sort_keys=True) != json.dumps(target, sort_keys=True):
        raise ValueError('Rollback pins must restore the previous development baseline')
    for name, revision in expected.items():
        path = ROOT / name
        if not (path / '.git').exists() or git('rev-parse', 'HEAD', cwd=path) != revision:
            raise ValueError(f'{name} is missing or at a different revision. Update submodules recursively')
        if git('status', '--porcelain', '--untracked-files=normal', cwd=path):
            raise ValueError(f'{name} has local changes or untracked files')
    return digest


if __name__ == '__main__':
    try:
        release = load()
        digest = audit(release)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f'Release rejected: {error}')
    print(f"{release['release']} verified {len(release['gitlinks'])} revisions, omega-stack {digest}")
