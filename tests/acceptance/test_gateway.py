"""A persisted success is insufficient evidence of a working live connection."""
import unittest
from unittest.mock import Mock, patch

from gateway import DISCOVERY, EXECUTE, INBOX, VIEWS, Gateway


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.gateway = Gateway(0, {'operator': 'o', 'viewer': 'v', 'runtime': 'r'}, {'id': 'omega-stack'})

    def test_unexpired_registration_without_a_new_heartbeat_fails(self):
        responses = {'/': b'<html>', DISCOVERY: {'revision': 5, 'entries': [self.gateway.entry]},
                     EXECUTE: {'status': 'ok'}}
        self.gateway.call = lambda path, *args: responses[path]
        with patch('gateway.time.sleep'), patch('gateway.time.monotonic', side_effect=range(0, 2000, 20)):
            with self.assertRaises(TimeoutError):
                self.gateway.registered()

    def test_old_receipt_or_pending_event_cannot_prove_delivery(self):
        def call(path, role='operator', data=None, **kwargs):
            if path == INBOX:
                if data and 'replay' in data:
                    self.fail('replayed over a pre-existing receipt')
                return existing
            if path == VIEWS + '/share-id':
                return {'references': ['M01', 'M02']}
            return {'version': 1, 'id': 'saved', 'link': 'share-id'}

        self.gateway.registered = Mock()
        self.gateway.permissions = Mock()
        self.gateway.call = call
        for existing in ({'enabled': True, 'entries': [{'eventId': 'ev-45'}], 'pending': 0},
                         {'enabled': True, 'entries': [], 'pending': 1}):
            with self.subTest(existing=existing), self.assertRaisesRegex(RuntimeError, 'fresh'):
                self.gateway.exercise(Mock())
