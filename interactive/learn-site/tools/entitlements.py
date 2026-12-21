#!/usr/bin/env python3
"""Reference (server-side) implementation of the E2A Learn entitlement model. PROPOSAL, owner decision pending.
Mirrors interactive/learn-site/src/app.js (DEMO, browser-only). No payments, no prices (TBD), no real users.

Data structure: user -> entitlements
  {"user": {"id": "demo-user-001", "name": "Alex Demo (fictitious)"},
   "entitlements": [
     {"id": "e1", "product": "LEARN", "scope": "ALL" | "FREE_DEMO", "source": "plan:learn_monthly",
      "starts": "2027-01-01", "ends": "2027-02-01" | null},
     {"id": "e2", "product": "PRACTICE", "scope": "ALL" | "FREE_DEMO", ...},
     {"id": "e3", "product": "CERT_ATTEMPT", "level": "L1" | "L2" | "L3" | "ANY", "attempts": 1, "used": 0, ...}],
   "attempts": [{"id", "exam", "level", "started" (epoch s), "finished", "pct", "flags", "passed"}],
   "certificates": [{"id", "attempt", "level", "issued"}]}

Invariants (tested):
  - A payment can only ever create LEARN / PRACTICE / CERT_ATTEMPT entitlements: never a certificate or a pass.
  - A certificate is issued only from a finished attempt with pct >= pass_pct and no anti-guessing flags.
  - A CERT_ATTEMPT is consumed when an attempt STARTS (abandoning does not refund it), so paying more cannot buy
    unlimited retries; retake rules (wait, max per 30 days) apply on top of entitlements.
  - Level prerequisites: L2 requires an L1 certificate, L3 requires L2.
"""
from datetime import date

RULES = {'retake_wait_h': 24, 'retake_max_30d': 3}
REQUIRES = {'L1': None, 'L2': 'L1', 'L3': 'L2'}
SELLABLE = {'LEARN', 'PRACTICE', 'CERT_ATTEMPT'}


def active(e, today=None):
    t = (today or date.today()).isoformat()
    return (e.get('starts') or '0000') <= t and (e.get('ends') is None or t < e['ends'])


def can_watch(acct, lesson_access, today=None):
    if lesson_access == 'FREE_DEMO':
        return True
    return any(e['product'] == 'LEARN' and e.get('scope') == 'ALL' and active(e, today) for e in acct['entitlements'])


def has_certificate(acct, level):
    return any(c['level'] == level for c in acct.get('certificates', []))


def can_start_exam(acct, level, now_s, today=None):
    """Return (ok, reason)."""
    req = REQUIRES[level]
    if req and not has_certificate(acct, req):
        return False, f'requires {req} certificate'
    if has_certificate(acct, level):
        return False, 'already certified'
    hist = sorted(a['started'] for a in acct.get('attempts', []) if a['level'] == level)
    if hist and now_s - hist[-1] < RULES['retake_wait_h'] * 3600:
        return False, 'retake wait'
    if sum(1 for t in hist if now_s - t < 30 * 86400) >= RULES['retake_max_30d']:
        return False, 'max attempts per 30 days'
    if not _attempt_ent(acct, level, today):
        return False, 'no attempt entitlement'
    return True, ''


def _attempt_ent(acct, level, today=None):
    for e in acct['entitlements']:
        if e['product'] == 'CERT_ATTEMPT' and e.get('level') in (level, 'ANY') and e.get('used', 0) < e.get('attempts', 0) \
                and active(e, today):
            return e
    return None


def start_attempt(acct, attempt_id, exam_id, level, now_s, today=None):
    ok, why = can_start_exam(acct, level, now_s, today)
    if not ok:
        raise PermissionError(why)
    e = _attempt_ent(acct, level, today)
    e['used'] = e.get('used', 0) + 1
    a = {'id': attempt_id, 'exam': exam_id, 'level': level, 'started': now_s, 'finished': False, 'entitlement': e['id']}
    acct.setdefault('attempts', []).append(a)
    return a


def finish_attempt(acct, attempt_id, pct, pass_pct, flags=()):
    a = next(x for x in acct['attempts'] if x['id'] == attempt_id)
    if a['finished']:
        raise ValueError('attempt already finished')
    a.update(finished=True, pct=pct, flags=list(flags), passed=pct >= pass_pct and not flags)
    if a['passed']:
        acct.setdefault('certificates', []).append({'id': f'CERT-{attempt_id}', 'attempt': attempt_id, 'level': a['level'],
                                                    'issued': date.today().isoformat()})
    return a


def grant_purchase(acct, product, **fields):
    """The ONLY path a (future) payment may take. Certificates/passes are not sellable."""
    if product not in SELLABLE:
        raise ValueError(f'{product} cannot be sold')
    e = {'id': f'ent-{len(acct["entitlements"]) + 1}', 'product': product, 'used': 0, 'source': 'purchase', **fields}
    acct['entitlements'].append(e)
    return e
