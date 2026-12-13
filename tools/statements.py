"""Functional-currency, double-entry reports. Debit-positive input, no FX inference."""
from collections import defaultdict
from datetime import date
from fractions import Fraction as F


def statements(book, start, end):
    """Return [start,end) activity and ending balances, including prior earnings."""
    if date.fromisoformat(start) >= date.fromisoformat(end):
        raise ValueError('empty reporting period')
    chart = {a['code']: a for a in book['accounts']}
    cash = {c for c, a in chart.items() if a.get('cashEquivalent') is True}
    if any(chart[c]['type'] not in ('ASSET', 'BANK', 'CASH') for c in cash):
        raise ValueError('cash classification')
    groups = dict.fromkeys(('ASSET', 'BANK', 'CASH', 'RECEIVABLE'), 'assets')
    groups.update(LIABILITY='liabilities', PAYABLE='liabilities', EQUITY='capital',
                  INCOME='income', EXPENSE='expenses')
    ending, period = defaultdict(F), defaultdict(F)
    flows = dict.fromkeys(('operating', 'investing', 'financing'), F())
    opening_cash = F()
    for event in book['events']:
        when = date.fromisoformat(event['date'])
        if when >= date.fromisoformat(end):
            continue
        before = when < date.fromisoformat(start)
        delta = cash_delta = F()
        for leg in event['legs']:
            code, amount = leg['account'], F(leg['value'])
            if chart[code]['placeholder']:
                raise ValueError('posting to group')
            ending[code] += amount
            if not before:
                period[code] += amount
            if code in cash:
                cash_delta += amount
            delta += amount
        if delta:
            raise ValueError('unbalanced transaction')
        meta = event['metadata']
        if bool(cash_delta) != meta['cashMovement']:
            raise ValueError('cash boundary mismatch')
        if before:
            opening_cash += cash_delta
        elif cash_delta:
            category = meta.get('cashFlow')
            if category not in flows:
                raise ValueError('cash flow classification required')
            flows[category] += cash_delta

    def total(values, group):
        return sum((v for c, v in values.items() if groups[chart[c]['type']] == group), F())

    revenue, costs = -total(period, 'income'), total(period, 'expenses')
    net = revenue - costs
    assets, liabilities = total(ending, 'assets'), -total(ending, 'liabilities')
    retained = -total(ending, 'income') - total(ending, 'expenses')
    capital = -total(ending, 'capital')
    closing_cash = sum((ending[c] for c in cash), F())
    if assets != liabilities + capital + retained or closing_cash != opening_cash + sum(flows.values()):
        raise ValueError('reports do not reconcile')
    return dict(currency=book['functionalCurrency'],
                income=dict(revenue=revenue, expenses=costs, net=net,
                            accounts={c: v for c,v in period.items() if chart[c]['type'] in ('INCOME','EXPENSE')}),
                balance=dict(assets=assets, liabilities=liabilities, capital=capital,
                             broughtForward=retained-net, current=net, equity=capital+retained),
                cash=dict(opening=opening_cash, **flows, closing=closing_cash))
