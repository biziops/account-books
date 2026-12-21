# SPDX-License-Identifier: GPL-3.0-or-later
"""Present the distributor book from one participant's side (the Bifurcate rule).

One native split is never copied. A participant's own splits (its wallets and quota
escrows, marked by ``party``) change sign and become its assets; the rest of the
transaction is summarised by the profile's rule for the transaction kind: purchase
source, consumption, gross service income with its platform fee, refunds, payouts.
"""
from collections import defaultdict
from fractions import Fraction as F


def parties(book):
    return sorted({l['party'] for e in book['events'] for l in e['legs'] if 'party' in l})


def participant(book, party):
    """Return a statements()-compatible book for ``party``. Raises on any gap."""
    spec = book['perspectives']['participant']
    chart = {a['code']: a for a in book['accounts']}
    rate = {v['unit']: F(v['rate']) for v in book['valuations']}
    rate[book['functionalCurrency']] = F(1)
    events = []
    for e in book['events']:
        own = [l for l in e['legs'] if l.get('party') == party]
        if not own:
            continue
        rules = spec['rules'].get(e['kind'])
        if rules is None:
            raise ValueError('no participant rule for kind ' + e['kind'])
        legs = defaultdict(F)
        units = {chart[l['account']]['unit'] for l in own}
        if len(units) != 1:
            raise ValueError('participant legs must share one unit')
        unit = units.pop()
        for l in own:
            role = chart[l['account']].get('role')
            if role not in spec['own']:
                raise ValueError('party on a non-participant account')
            legs[spec['own'][role]] -= F(l['quantity'])
        s = sum(legs.values(), F())
        if s:
            rule = rules.get('inflow' if s > 0 else 'outflow')
            if rule is None:
                raise ValueError('unexpected ' + ('inflow' if s > 0 else 'outflow') + ' in ' + e['id'])
            fee = F()
            if 'fee' in rule:
                if e['metadata'].get('provider') != party:
                    raise ValueError('fee attributed to a party that is not the provider')
                fee = abs(sum((F(l['quantity']) for l in e['legs']
                               if chart[l['account']].get('role') == rule['feeRole']), F()))
                sign = 1 if s > 0 else -1
                legs[rule['fee']] += sign * fee
                legs[rule['account']] -= s + sign * fee
            else:
                legs[rule['account']] -= s
        if sum(legs.values(), F()):
            raise ValueError('participant view unbalanced: ' + e['id'])
        events.append(dict(id=e['id'], date=e['date'], description=e['description'], kind=e['kind'],
                           legs=[dict(account=a, quantity=str(q), value=str(q * rate[unit]))
                                 for a, q in legs.items() if q],
                           metadata=dict(cashMovement=False, native=e['id'], **{k: v for k, v in e['metadata'].items()
                                                                                 if k in ('quota', 'service', 'original')})))
    return dict(id=book['id'] + '/' + party, functionalCurrency=book['functionalCurrency'],
                accounts=spec['accounts'], events=events)


def reconcile(book):
    """Participants' own positions must equal the distributor's obligations, per account."""
    spec = book['perspectives']['participant']
    chart = {a['code']: a for a in book['accounts']}
    native = defaultdict(F)
    for e in book['events']:
        for l in e['legs']:
            if chart[l['account']].get('role') in spec['own']:
                native[spec['own'][chart[l['account']]['role']]] -= F(l['quantity'])
    seen = defaultdict(F)
    for p in parties(book):
        for e in participant(book, p)['events']:
            for l in e['legs']:
                if l['account'] in spec['own'].values():
                    seen[l['account']] += F(l['quantity'])
    if {k: v for k, v in seen.items() if v} != {k: v for k, v in native.items() if v}:
        raise ValueError('participant positions do not reconcile to the distributor book')
    return dict(native)
