# Bifurcate pure-software application book 0.1.0

A native GnuCash hierarchy with sample software usage/subscription/support,
internal Credit settlement, vendor bills and principal/agent separation.
`book.json` is the authored specification; `bifurcate.gnucash-xea` is its generated
account template. The generator produces real XML or SQLite transaction books.

The five roots are Assets, Liabilities, Equity, Revenue and Expenses. Pure
software hosting/API delivery costs and operating expenses are distinct. Hardware,
physical device depreciation, cash custody and Credit issuance belong elsewhere.

Functional USD and the two Credit valuations are fictional profile choices,
not imposed on customers. All events are synthetic and dated in sequence.
Check `expected` balances and `controls` in the profile against native read-back.
