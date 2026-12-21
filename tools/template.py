# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate a GnuCash account-example hierarchy; native books bind Credit units."""
import argparse
from pathlib import Path
import uuid
import xml.etree.ElementTree as E
from book_model import load

NS={'':'http://www.gnucash.org/XML/','gnc':'http://www.gnucash.org/XML/gnc','act':'http://www.gnucash.org/XML/act','cmdty':'http://www.gnucash.org/XML/cmdty','gnc-act':'http://www.gnucash.org/XML/gnc-act','slot':'http://www.gnucash.org/XML/slot'}
for prefix,uri in NS.items():E.register_namespace(prefix,uri)
def tag(p,n):return '{'+NS[p]+'}'+n

def render(profile):
    p=load(profile);root=E.Element(tag('','gnc-account-example'))
    for name,value in [('title',p.get('title','Bifurcate 软件应用账户模板')),('short-description',p.get('shortDescription','Software operator business hierarchy')),('long-description',p.get('longDescription','Synthetic software book hierarchy. Functional currency skeleton; the versioned native generator binds BFC and MODEL commodities and valuations.')),('exclude-from-select-all','1')]:E.SubElement(root,tag('gnc-act',name)).text=value
    guid=lambda code:uuid.uuid5(uuid.NAMESPACE_URL,'https://github.com/biziops/account-books/'+p['id']+'/'+code).hex
    a=E.SubElement(root,tag('gnc','account'),version='2.0.0');E.SubElement(a,tag('act','name')).text='Root Account';E.SubElement(a,tag('act','id'),type='new').text=guid('root');E.SubElement(a,tag('act','type')).text='ROOT';E.SubElement(a,tag('act','commodity-scu')).text='0'
    for item in p['accounts']:
        a=E.SubElement(root,tag('gnc','account'),version='2.0.0')
        E.SubElement(a,tag('act','name')).text=item['name'];E.SubElement(a,tag('act','id'),type='new').text=guid(item['code']);E.SubElement(a,tag('act','type')).text=item['type']
        c=E.SubElement(a,tag('act','commodity'));E.SubElement(c,tag('cmdty','space')).text='ISO4217';E.SubElement(c,tag('cmdty','id')).text=p['functionalCurrency'];E.SubElement(a,tag('act','commodity-scu')).text='100';E.SubElement(a,tag('act','code')).text=item['code'];E.SubElement(a,tag('act','description')).text='Native profile commodity: '+item['unit']
        E.SubElement(a,tag('act','parent'),type='new').text=guid(item['parent'] or 'root')
        if item['placeholder']:
            slots=E.SubElement(a,tag('act','slots'));s=E.SubElement(slots,tag('','slot'));E.SubElement(s,tag('slot','key')).text='placeholder';E.SubElement(s,tag('slot','value'),type='string').text='true'
    E.indent(root);return E.tostring(root,encoding='utf-8',xml_declaration=True)+b'\n'

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--profile',type=Path,required=True);a.add_argument('--output',type=Path,required=True);p=a.parse_args();p.output.write_bytes(render(p.profile))
