# SPDX-License-Identifier: GPL-3.0-or-later
import copy
from fractions import Fraction
import json
from pathlib import Path
import sys
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from book_model import load
from perspective import participant, parties, reconcile
from statements import statements
from template import render
PROFILE = ROOT/'books/cloud-service-distribution/book.json'
CONSUMER, PROVIDER = 'org:demo-consumer', 'org:demo-provider'


class CloudDistribution(unittest.TestCase):
    def setUp(self):
        self.book = load(PROFILE)

    def test_roles_are_unique_and_only_on_leaf_accounts(self):
        roles = [a['role'] for a in self.book['accounts'] if 'role' in a]
        self.assertEqual(len(roles), len(set(roles)))
        self.assertFalse(any(a['placeholder'] for a in self.book['accounts'] if 'role' in a))
        for role in ('consumer-wallet', 'quota-escrow', 'issuance', 'platform-fee', 'own-usage-revenue'):
            self.assertIn(role, roles)

    def test_distributor_statements_reconcile(self):
        r = statements(self.book, '2026-01-01', '2026-02-01')
        self.assertEqual(r['income']['net'], Fraction(-1309))
        self.assertEqual(r['balance']['assets'], Fraction(29600))

    def test_one_settlement_forks_into_asymmetric_views(self):
        consumer = {e['id']: e for e in participant(self.book, CONSUMER)['events']}
        provider = {e['id']: e for e in participant(self.book, PROVIDER)['events']}
        legs = lambda e: {l['account']: Fraction(l['quantity']) for l in e['legs']}
        self.assertEqual(legs(consumer['005-settle-provider']), {'P1120': -12000, 'P5110': 12000})
        self.assertEqual(legs(provider['005-settle-provider']), {'P1110': 10800, 'P5210': 1200, 'P4110': -12000})
        self.assertEqual(legs(consumer['007-refund']), {'P1110': 1000, 'P5110': -1000})
        self.assertEqual(legs(provider['007-refund']), {'P1110': -900, 'P5210': -100, 'P4910': 1000})
        self.assertNotIn('006-settle-own', provider)

    def test_participant_statements_reconcile_and_positions_tie_to_distributor(self):
        self.assertEqual(parties(self.book), [CONSUMER, PROVIDER])
        native = reconcile(self.book)
        self.assertEqual(native['P1110'], -sum(Fraction(l['quantity']) for e in self.book['events']
                                               for l in e['legs'] if l['account'] == '2110'))
        c = statements(participant(self.book, CONSUMER), '2026-01-01', '2026-02-01')
        p = statements(participant(self.book, PROVIDER), '2026-01-01', '2026-02-01')
        self.assertEqual(c['income']['net'], Fraction(-140))
        self.assertEqual(p['income']['net'], Fraction(99))
        self.assertEqual(c['balance']['assets'] + p['balance']['assets'], Fraction(959))

    def test_fee_cannot_be_attributed_to_a_consumer(self):
        book = copy.deepcopy(self.book)
        next(e for e in book['events'] if e['id'] == '005-settle-provider')['metadata']['provider'] = CONSUMER
        with self.assertRaises(ValueError):
            participant(book, PROVIDER)

    def test_unknown_kind_and_foreign_party_are_rejected(self):
        book = copy.deepcopy(self.book)
        book['events'][1]['kind'] = 'mint'
        with self.assertRaises(ValueError):
            participant(book, CONSUMER)
        book = copy.deepcopy(self.book)
        book['events'][1]['legs'][0]['party'] = CONSUMER
        with self.assertRaises(ValueError):
            participant(book, CONSUMER)

    def test_escrow_closes_and_template_is_generated(self):
        self.assertEqual(self.book['expected']['quantities']['2120'], '0')
        self.assertEqual(render(PROFILE), (ROOT/'books/cloud-service-distribution/cloud-service-distribution.gnucash-xea').read_bytes())


if __name__ == '__main__':
    unittest.main()
