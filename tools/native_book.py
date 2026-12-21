# SPDX-License-Identifier: GPL-3.0-or-later
"""Create real GnuCash engine books from an authored synthetic profile."""
import argparse
from datetime import date,datetime,timezone
from fractions import Fraction
import json
import os
import re
import subprocess
from pathlib import Path
from book_model import load


def generate(profile,fmt,output,report):
    p=load(profile)
    if output.exists() or report.exists() or output.resolve()==report.resolve():raise ValueError('refuse existing or overlapping output')
    version_text=subprocess.check_output(['gnucash-cli','--version'],text=True)
    version=re.search(r'GnuCash (\d+)\.(\d+)',version_text)
    if version is None or tuple(map(int,version.groups()))<(5,14):raise ValueError('GnuCash 5.14 or newer required; older SQL backends are not accepted')
    from gnucash import Session,SessionOpenMode,Account,Transaction,Split,GncNumeric,GncCommodity,GncPrice
    from gnucash import gnucash_core_c as c
    from gnucash.gnucash_business import Customer,Vendor,Invoice,Entry
    def num(v):
        f=Fraction(v);return GncNumeric(f.numerator,f.denominator)
    s=Session(('sqlite3' if fmt=='sqlite' else 'xml')+'://'+str(output.resolve()),SessionOpenMode.SESSION_NEW_STORE)
    try:
        book=s.book;root=book.get_root_account();root.SetName(p.get('rootName','Bifurcate 软件应用示例 Demo only'))
        table=book.get_table();units={p['functionalCurrency']:table.lookup('CURRENCY',p['functionalCurrency'])}
        for u in p['commodities']:
            v=GncCommodity(book,u['name'],u['namespace'],u['id'],'',u['fraction']);table.insert(v);units[u['id']]=v
        accounts={}
        for a in p['accounts']:
            v=Account(book);v.SetName(a['name']);v.SetCode(a['code']);v.SetType(getattr(c,'ACCT_TYPE_'+a['type']));v.SetCommodity(units[a['unit']]);v.SetPlaceholder(a['placeholder'])
            (root if a['parent'] is None else accounts[a['parent']]).append_child(v);accounts[a['code']]=v
        for q in p['valuations']:
            v=GncPrice(book);v.set_commodity(units[q['unit']]);v.set_currency(units[q['currency']]);v.set_value(num(q['rate']));v.set_time64(int(datetime.fromisoformat(q['date']).replace(tzinfo=timezone.utc).timestamp()));v.set_source(c.PRICE_SOURCE_USER_PRICE);v.set_typestr('last');book.get_price_db().add_price(v)
        customer=Customer(book,'DEMO-CUSTOMER',units[p['functionalCurrency']],'示例软件客户 Demo customer')
        customer.GetAddr().SetName('Synthetic customer');customer.GetAddr().SetAddr1('Fictional address; no real customer')
        vendor=Vendor(book,'DEMO-VENDOR',units[p['functionalCurrency']],'示例托管与软件供应商 Demo vendor')
        vendor.GetAddr().SetName('Synthetic vendor');vendor.GetAddr().SetAddr1('Fictional address; no real supplier')
        invoices={}
        def stamp(t,e):
            t.BeginEdit();t.SetNum(e['id']);t.SetDescription(e['description']);t.SetNotes(json.dumps({'eventId':e['id'],'profileVersion':p['version'],**e['metadata']},ensure_ascii=False,sort_keys=True));t.CommitEdit()
            if t.GetImbalanceValue().num()!=0:raise ValueError('native imbalance')
        for e in p['events']:
            day=date.fromisoformat(e['date']);kind=e['kind']
            if kind in ('customer-invoice','vendor-bill'):
                is_customer=kind=='customer-invoice';invoice=Invoice(book,e['metadata']['invoice'],units[p['functionalCurrency']],customer if is_customer else vendor)
                for l in e['legs']:
                    a=next(x for x in p['accounts'] if x['code']==l['account'])
                    if a['type'] not in ('INCOME','EXPENSE'):continue
                    entry=Entry(book,invoice);entry.SetDescription(a['name']);entry.SetQuantity(num('1'));entry.SetDateEntered(datetime.combine(day,datetime.min.time()))
                    if is_customer:
                        entry.SetInvTaxable(False);entry.SetInvAccount(accounts[a['code']]);entry.SetInvPrice(num(-Fraction(l['value'])))
                    else:
                        entry.SetBillTaxable(False);entry.SetBillAccount(accounts[a['code']]);entry.SetBillPrice(num(l['value']))
                invoice.PostToAccount(accounts['1120' if is_customer else '2210'],day,day,e['id'],True,False)
                invoices[e['metadata']['invoice']]=invoice;stamp(invoice.GetPostedTxn(),e)
            elif kind in ('customer-payment','vendor-payment'):
                invoice=invoices[e['metadata']['invoice']];control=accounts['1120' if kind=='customer-payment' else '2210']
                before={sp.GetParent().GetGUID().to_string() for sp in control.GetSplitList()}
                amount=abs(Fraction(next(l['value'] for l in e['legs'] if l['account'] in ('1120','2210'))))
                invoice.ApplyPayment(None,accounts['1110'],num(amount if kind=='customer-payment' else -amount),num('1'),day,e['description'],e['id'])
                after={sp.GetParent().GetGUID().to_string():sp.GetParent() for sp in control.GetSplitList() if sp.GetParent().GetGUID().to_string() not in before}
                if len(after)!=1:raise ValueError('expected exactly one native payment transaction')
                stamp(next(iter(after.values())),e)
                if not invoice.IsPaid():raise ValueError('native invoice not paid: '+e['id'])
            else:
                t=Transaction(book);t.BeginEdit();t.SetCurrency(units[p['functionalCurrency']]);t.SetDate(day.day,day.month,day.year)
                for l in e['legs']:
                    sp=Split(book);sp.SetParent(t);sp.SetAccount(accounts[l['account']]);sp.SetValue(num(l['value']));sp.SetAmount(num(l['quantity']));sp.SetMemo(e['id'])
                t.CommitEdit();stamp(t,e)
        s.save()
    finally:s.end();s.destroy()
    s=Session(('sqlite3' if fmt=='sqlite' else 'xml')+'://'+str(output.resolve()),SessionOpenMode.SESSION_NORMAL_OPEN)
    try:
        book=s.book;all_accounts=book.get_root_account().get_descendants();actual_accounts={a.GetCode():a for a in all_accounts};tx={};rows=[]
        for code,a in actual_accounts.items():
            b=a.GetBalance();rows.append({'code':code,'name':a.GetName(),'unit':a.GetCommodity().get_mnemonic(),'quantity':str(Fraction(b.num(),b.denom()))})
            for sp in a.GetSplitList():tx[sp.GetParent().GetNum()]=sp.GetParent()
        if set(tx)!={e['id'] for e in p['events']}:raise ValueError('native event inventory mismatch')
        for e in p['events']:
            t=tx[e['id']]
            actual=sorted((sp.GetAccount().GetCode(),Fraction(sp.GetValue().num(),sp.GetValue().denom()),Fraction(sp.GetAmount().num(),sp.GetAmount().denom())) for sp in t.GetSplitList() if sp.GetValue().num()!=0 or sp.GetAmount().num()!=0)
            expected=sorted((l['account'],Fraction(l['value']),Fraction(l['quantity'])) for l in e['legs'])
            if actual!=expected:raise ValueError('native split refinement mismatch: '+e['id'])
            if json.loads(t.GetNotes())['eventId']!=e['id']:raise ValueError('source link lost')
        for code,value in p['expected']['quantities'].items():
            b=actual_accounts[code].GetBalance()
            if Fraction(b.num(),b.denom())!=Fraction(value):raise ValueError('native closing quantity mismatch')
        for code in p['controls']['mustCloseZero']:
            if actual_accounts[code].GetBalance().num()!=0:raise ValueError('native control balance mismatch')
        customer=book.CustomerLookupByID('DEMO-CUSTOMER');vendor=book.VendorLookupByID('DEMO-VENDOR')
        if customer.GetName()=='' or vendor.GetName()=='':raise ValueError('native counterparty missing')
        for q in p['valuations']:
            prices=book.get_price_db().get_prices(book.get_table().lookup('BIZIOPS-CREDIT',q['unit']),book.get_table().lookup('CURRENCY',q['currency']))
            if len(prices)!=1:raise ValueError('native valuation inventory mismatch')
            value=prices[0].get_value()
            numerator=value.num() if callable(value.num) else value.num
            denominator=value.denom() if callable(value.denom) else value.denom
            if Fraction(numerator,denominator)!=Fraction(q['rate']):raise ValueError('native valuation lost after reopen')
        statuses=[]
        for e in p['events']:
            if e['kind'] in ('customer-invoice','vendor-bill'):
                invoice=(book.InvoiceLookupByID if e['kind']=='customer-invoice' else book.BillLookupByID)(e['metadata']['invoice'])
                if not invoice.IsPaid():raise ValueError('native invoice payment lost after reopen')
                statuses.append({'id':invoice.GetID(),'paid':True})
        result={'schema':'biziops.native-book-acceptance/v1','demoOnly':True,'nativeEngineReopened':True,'engineVersion':version.group(0),'format':fmt,'accountCount':len(rows),'eventCount':len(tx),'allSplitsRefined':True,'nativeInvoices':statuses,'expected':p['expected'],'cashExchanged':False,'ownerMigrationApproval':False,'accounts':rows}
        report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k not in ('accounts','expected','nativeInvoices')}))
    finally:s.end();s.destroy()


if __name__=='__main__':
    os.umask(0o077);a=argparse.ArgumentParser();a.add_argument('--profile',type=Path,required=True);a.add_argument('--format',choices=['sqlite','xml'],required=True);a.add_argument('--output',type=Path,required=True);a.add_argument('--report',type=Path,required=True);p=a.parse_args();generate(p.profile,p.format,p.output,p.report)
