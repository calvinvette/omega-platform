"""Exercise release policy without loading any private configuration."""
import copy
import json
import os
import sys
import unittest
from unittest.mock import patch

from releases import verify


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release = verify.load()
        cls.pins = verify.pins()

    def test_checked_out_revisions_and_rollback_match_parent(self):
        verify.audit(self.release)

    def test_missing_or_mismatched_pin_is_rejected(self):
        for replacement in (None, '1' * 40):
            release = copy.deepcopy(self.release)
            if replacement is None:
                del release['gitlinks']['omega-stack']
            else:
                release['gitlinks']['omega-hostui'] = replacement
            with self.assertRaises(ValueError):
                verify.validate(release, self.pins)

    def test_unapproved_digest_unknown_solution_and_api_are_rejected(self):
        for change in ({'approved': False}, {'approved': 1}, {'digest': 'sha256:' + '0' * 64},
                       {'id': 'unknown'}, {'api': 2}, {'version': '1.0.1'}, {'action': 'run.anything'}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                release = copy.deepcopy(self.release)
                release['packages'][0].update(change)
                verify.validate(release, self.pins)

    def test_duplicate_and_empty_package_sets_fail_closed(self):
        for count in (0, 2):
            release = copy.deepcopy(self.release)
            release['packages'] *= count
            with self.assertRaises(ValueError):
                verify.validate(release, self.pins)

    def test_incompatible_runtime_or_state_level_is_rejected(self):
        for key, replacement in [('protocolMajor', 2), ('migrationLevels', {}), ('node', '21')]:
            with self.assertRaises(ValueError):
                verify.validate({**self.release, key: replacement}, self.pins)

    def test_protocol_and_migration_levels_require_json_integers(self):
        for change in ({'protocolMajor': True}, {'schemaVersion': True}, {'schemaVersion': 1.0},
                       {'migrationLevels': {'hostuiState': True, 'stackPostgres': False}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify.validate({**self.release, **change}, self.pins)

    def test_build_override_cannot_substitute_another_client(self):
        with patch.dict(os.environ, HOSTUI_SOURCE='../another-ui'), self.assertRaises(ValueError):
            verify.audit(self.release)

    def test_working_manifest_and_index_must_match_committed_release(self):
        actual = verify.git
        for mismatch in ('gitlink', 'manifest', 'untracked'):
            def changed(*args, cwd=verify.ROOT):
                if mismatch == 'gitlink' and args == ('ls-tree', 'HEAD'):
                    return actual(*args).replace(self.pins['omega-hostui'], 'a' * 40)
                if mismatch == 'manifest' and args[0] == 'diff' and 'releases/compatibility.json' in args:
                    return 'releases/compatibility.json'
                if mismatch == 'untracked' and args[0] == 'status' and cwd.name == 'omega-hostui':
                    return '' if '--untracked-files=no' in args else '?? src/local.ts'
                return actual(*args, cwd=cwd)
            with self.subTest(mismatch=mismatch), patch.object(verify, 'git', changed), self.assertRaises(ValueError):
                verify.audit(self.release)

    def test_rollback_must_be_a_prior_platform_commit(self):
        release = copy.deepcopy(self.release)
        release['rollback']['platform'] = '0' * 40
        with self.assertRaises(ValueError):
            verify.audit(release)

    def test_approved_manifest_matches_pipeline_package_bytes(self):
        with patch.object(sys, 'path', [str(verify.ROOT / 'omega-stack'), *sys.path]), patch.dict(os.environ, {}, clear=True):
            from deploy.tools import status
        package = dict(self.release['packages'][0])
        self.assertIs(package.pop('approved'), True)
        self.assertEqual(package.pop('digest'), status.DIGEST)
        self.assertEqual(json.dumps(package, sort_keys=True, separators=(',', ':')).encode(), status.PACKAGE)
