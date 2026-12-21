#!/usr/bin/env python3
"""Tests for tools/entitlements.py (reference entitlement model). Run: python3 -I interactive/learn-site/tests/test_entitlements.py"""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import entitlements as E  # noqa: E402

H = 3600


def acct():
    return {'user': {'id': 'demo-user-001', 'name': 'Alex Demo (fictitious)'},
            'entitlements': [{'id': 'f', 'product': 'LEARN', 'scope': 'FREE_DEMO'}], 'attempts': [], 'certificates': []}


class TestEntitlements(unittest.TestCase):
    def test_watch(self):
        a = acct()
        self.assertTrue(E.can_watch(a, 'FREE_DEMO'))
        self.assertFalse(E.can_watch(a, 'MEMBERS'))
        E.grant_purchase(a, 'LEARN', scope='ALL', starts='2026-01-01', ends='2099-01-01')
        self.assertTrue(E.can_watch(a, 'MEMBERS'))

    def test_expired_subscription(self):
        a = acct(); E.grant_purchase(a, 'LEARN', scope='ALL', starts='2020-01-01', ends='2020-02-01')
        self.assertFalse(E.can_watch(a, 'MEMBERS'))

    def test_certificate_not_sellable(self):
        for p in ('CERTIFICATE', 'PASS', 'RESULT'):
            with self.assertRaises(ValueError):
                E.grant_purchase(acct(), p)

    def test_paid_attempt_failed_gives_no_certificate(self):
        a = acct(); E.grant_purchase(a, 'CERT_ATTEMPT', level='L1', attempts=1)
        E.start_attempt(a, 'A1', 'EX-L1', 'L1', 1000)
        E.finish_attempt(a, 'A1', 60.0, 80)
        self.assertEqual(a['certificates'], [])

    def test_pass_with_flags_gives_no_certificate(self):
        a = acct(); E.grant_purchase(a, 'CERT_ATTEMPT', level='ANY', attempts=1)
        E.start_attempt(a, 'A1', 'EX-L1', 'L1', 1000)
        E.finish_attempt(a, 'A1', 100.0, 80, flags=['TOO_FAST'])
        self.assertEqual(a['certificates'], [])

    def test_pass_issues_certificate_and_unlocks_next_level(self):
        a = acct(); E.grant_purchase(a, 'CERT_ATTEMPT', level='ANY', attempts=2)
        self.assertEqual(E.can_start_exam(a, 'L2', 0), (False, 'requires L1 certificate'))
        E.start_attempt(a, 'A1', 'EX-L1', 'L1', 1000)
        E.finish_attempt(a, 'A1', 87.5, 80)
        self.assertEqual(len(a['certificates']), 1)
        self.assertEqual(E.can_start_exam(a, 'L1', 10 * 86400), (False, 'already certified'))
        self.assertTrue(E.can_start_exam(a, 'L2', 1000 + H)[0])

    def test_attempt_consumed_on_start_and_retake_rules(self):
        a = acct(); E.grant_purchase(a, 'CERT_ATTEMPT', level='L1', attempts=5)
        E.start_attempt(a, 'A1', 'EX-L1', 'L1', 0)
        self.assertEqual(a['entitlements'][-1]['used'], 1)
        E.finish_attempt(a, 'A1', 10.0, 80)
        self.assertEqual(E.can_start_exam(a, 'L1', 2 * H), (False, 'retake wait'))
        E.start_attempt(a, 'A2', 'EX-L1', 'L1', 25 * H); E.finish_attempt(a, 'A2', 10.0, 80)
        E.start_attempt(a, 'A3', 'EX-L1', 'L1', 50 * H); E.finish_attempt(a, 'A3', 10.0, 80)
        self.assertEqual(E.can_start_exam(a, 'L1', 75 * H), (False, 'max attempts per 30 days'))
        self.assertTrue(E.can_start_exam(a, 'L1', 31 * 86400)[0])

    def test_no_entitlement(self):
        self.assertEqual(E.can_start_exam(acct(), 'L1', 0), (False, 'no attempt entitlement'))
        with self.assertRaises(PermissionError):
            E.start_attempt(acct(), 'A1', 'EX-L1', 'L1', 0)

    def test_finish_twice(self):
        a = acct(); E.grant_purchase(a, 'CERT_ATTEMPT', level='L1', attempts=1)
        E.start_attempt(a, 'A1', 'EX-L1', 'L1', 0); E.finish_attempt(a, 'A1', 90.0, 80)
        with self.assertRaises(ValueError):
            E.finish_attempt(a, 'A1', 100.0, 80)


if __name__ == '__main__':
    unittest.main(verbosity=1)
