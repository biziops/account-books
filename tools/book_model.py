# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the authored book model independently of a native engine."""
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path


def load(path):
    p=json.loads(Path(path).read_text())
    if p['schema']!='biziops.native-account-book/v1' or p['demoOnly'] is not True:raise ValueError('synthetic versioned profile required')
    accounts={};units={p['functionalCurrency']:100,**{x['id']:x['fraction'] for x in p['commodities']}}
    rates={p['functionalCurrency']:Fraction(1),**{x['unit']:Fraction(x['rate']) for x in p['valuations']}}
    for a in p['accounts']:
        if a['code'] in accounts or a['unit'] not in units:raise ValueError('duplicate account or invalid unit')
        if a['parent'] is not None and a['parent'] not in accounts:raise ValueError('parent must precede child')
        accounts[a['code']]=a
    roots=[a for a in accounts.values() if a['parent'] is None]
    if {a['type'] for a in roots}!={'ASSET','LIABILITY','EQUITY','INCOME','EXPENSE'} or len(roots)!=5:raise ValueError('five accounting roots required')
    quantities=defaultdict(Fraction);values=defaultdict(Fraction);seen={};last=''
    for e in p['events']:
        if e['id'] in seen or e['date']<last or e['metadata']['cashMovement'] is not False:raise ValueError('invalid event chronology or cash boundary')
        if sum(Fraction(l['value']) for l in e['legs'])!=0:raise ValueError('unbalanced values')
        for l in e['legs']:
            a=accounts[l['account']];q=Fraction(l['quantity']);v=Fraction(l['value'])
            if a['placeholder'] or (q*units[a['unit']]).denominator!=1 or q*rates[a['unit']]!=v:raise ValueError('invalid posting unit, valuation or placeholder')
            quantities[a['code']]+=q;values[a['code']]+=v
        original=e['metadata'].get('original')
        if original and original not in seen:raise ValueError('original event must already exist')
        seen[e['id']]=e;last=e['date']
    for a in p['controls']['mustCloseZero']:
        if quantities[a]!=0 or values[a]!=0:raise ValueError('control account not closed')
    for a,b in p['expected']['quantities'].items():
        if quantities[a]!=Fraction(b):raise ValueError('incorrect expected quantity')
    income=-sum(v for a,v in values.items() if accounts[a]['type']=='INCOME')
    expense=sum(v for a,v in values.items() if accounts[a]['type']=='EXPENSE')
    actual={'assets':sum(v for a,v in values.items() if accounts[a]['type'] in ('ASSET','RECEIVABLE')),'liabilities':sum(v for a,v in values.items() if accounts[a]['type'] in ('LIABILITY','PAYABLE')),'capital':sum(v for a,v in values.items() if accounts[a]['type']=='EQUITY'),'netIncome':income-expense}
    if actual!={k:Fraction(v) for k,v in p['expected']['functionalTotals'].items()}:raise ValueError('functional balance-sheet or income mismatch')
    if actual['assets']+actual['liabilities']+actual['capital']!=actual['netIncome']:raise ValueError('balance sheet does not tie to income')
    return p
