"""Loopback-only assertions shared by disposable and supervised development checks."""
from http.client import HTTPConnection
import json
from pathlib import Path
import secrets
import time

FIXTURE = json.loads(Path(__file__).with_name('fixtures').joinpath('workspace.json').read_text())
DISCOVERY = '/v1/workspaces/stack/solutions'
EXECUTE = '/api/solutions/omega-stack/pipeline.readiness'
WORKSPACE = '/v1/workspaces/' + FIXTURE['workspaces']['W1']
VIEWS = WORKSPACE + '/views'
INBOX = WORKSPACE + '/notifications'


def eventually(label, check, seconds=90):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            result = check()
            if result:
                return result
        except (OSError, ConnectionError):
            pass
        time.sleep(1)
    raise TimeoutError(label)


class Gateway:
    def __init__(self, port, tokens, package):
        self.port = port
        self.tokens = tokens
        self.entry = {k: v for k, v in package.items() if k != 'approved'}
        assert len(set(tokens.values())) == 3 and all(tokens.values())

    def call(self, path, role='operator', data=None, *, expected=200, method=None):
        # Never follow a redirect, log a bearer token, or consult proxy settings.
        conn = HTTPConnection('127.0.0.1', self.port, timeout=7)
        headers = {'Authorization': 'Bearer ' + self.tokens[role]} if role else {}
        if data is not None:
            headers['Content-Type'] = 'application/json'
        try:
            conn.request(method or ('POST' if data is not None else 'GET'), path,
                         json.dumps(data) if data is not None else None, headers)
            response = conn.getresponse()
            body = response.read()
            assert response.status == expected, f'Expected HTTP {expected}, got {response.status}'
            assert all(value.encode() not in body for value in self.tokens.values())
            return body if path == '/' else json.loads(body)
        finally:
            conn.close()

    def registered(self):
        assert b'<html' in eventually('gateway assets', lambda: self.call('/', None))
        def active_after(revision):
            snapshot = self.call(DISCOVERY)
            if snapshot['entries'] == [self.entry] and snapshot['revision'] > revision:
                return snapshot['revision']
            return None

        first = eventually('approved registration', lambda: active_after(0))
        current = eventually('new heartbeat', lambda: active_after(first))
        assert self.call(EXECUTE) == {'status': 'ok'}
        print(f'Registration renewed ({first} -> {current}) and authorized execution passed', flush=True)

    def permissions(self):
        viewer = self.call(DISCOVERY, 'viewer')
        assert viewer['principal'] == 'viewer' and viewer['entries'] == []
        assert viewer['demoRecordIds'] == FIXTURE['analyst']['allowed']
        for role in (None, 'runtime'):
            self.call(DISCOVERY, role, expected=403)
        self.call('/v1/registrations', data=self.entry, expected=403)
        self.call('/v1/registrations', 'runtime', {'manifestDigest': 'sha256:' + '0' * 64}, expected=403)
        self.call(EXECUTE, 'viewer', expected=404)
        self.call(WORKSPACE + '/errors', 'viewer', expected=403)
        self.call(INBOX, 'viewer', expected=403)
        self.call(WORKSPACE + '/locations', 'viewer', expected=404)
        self.call('/v1/workspaces/' + FIXTURE['workspaces']['W2'] + '/views', expected=404)
        assert {row['recordId'] for row in self.call(WORKSPACE + '/locations')} == {'M01', 'M02', 'M04'}
        print('Role boundaries, unapproved digest rejection and PostGIS passed', flush=True)

    def exercise(self, replace_gateway):
        self.registered()
        self.permissions()
        view = dict(FIXTURE['view'])
        view['name'] += ' ' + secrets.token_hex(5)
        enabled = self.call(INBOX)['enabled']
        saved = self.call(VIEWS, data={'view': view})
        path = VIEWS + '/' + saved['id']
        try:
            self.call(path, 'viewer', expected=404)
            shared = self.call(path + '/share', data={'version': saved['version'], 'shared': True})
            link = VIEWS + '/' + shared['link']
            assert self.call(link, 'viewer')['references'] == FIXTURE['analyst']['allowed']
            before = self.call(INBOX, data={'enabled': True})
            if before['entries'] or before['pending']:
                raise RuntimeError('Cannot prove a fresh R1 delivery with an existing receipt or pending event')
            for _ in range(2):
                self.call(INBOX, data={'replay': 'ev-45'})
            entries = eventually('Kafka notification', lambda: self.call(INBOX)['entries'])
            assert [item['eventId'] for item in entries] == ['ev-45']
            assert self.call(INBOX)['pending'] == 0
            print('One received notification for two replays', flush=True)
            self.port = replace_gateway()
            self.registered()
            assert self.call(INBOX)['entries'] == entries
            assert self.call(path)['view'] == view
            assert self.call(link, 'viewer')['references'] == FIXTURE['analyst']['allowed']
            self.call(path + '/share', data={'version': shared['version'], 'shared': False})
            assert self.call(link, 'viewer', expected=404) == {}
            print('Registration, view, inbox persistence and link revocation passed', flush=True)
        finally:
            current = self.call(path)
            self.call(path, data={'version': current['version']}, method='DELETE')
            if not enabled:
                self.call(INBOX, data={'enabled': False})
