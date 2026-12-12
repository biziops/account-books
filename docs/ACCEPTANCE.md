# Native acceptance

1. `python3 -m unittest discover -s tests` validates source locks, chart structure,
   exact event balances, account roles, per-Credit controls and no-cash boundary.
2. On a GnuCash 5.14 or newer installation with official Python bindings, run:

```sh
python3 tools/native_book.py --profile books/bifurcate-software/book.json \
  --format sqlite --output /private/bifurcate-software.gnucash \
  --report /private/bifurcate-software-report.json
python3 tools/native_book.py --profile books/bifurcate-software/book.json \
  --format xml --output /private/bifurcate-software.xml.gnucash \
  --report /private/bifurcate-software-xml-report.json
```

On Debian/Ubuntu the distribution package is `python3-gnucash`; its private
libraries may need `LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu/gnucash`.
Existing outputs are refused. No force, password argument or production database
mode is provided. The optional native unit test runs only where bindings exist;
calling the generator itself always requires the real engine.

3. The real engine must save and reopen each backend, match every declared event
   and exact quantity/value, native customer/vendor/invoice records and expected
   closing balances. A balanced template alone is not runtime acceptance.
4. Open the resulting native book in desktop GnuCash. Expand the five-category
   hierarchy and verify journal chronology, multiple Credit quantities, priced
   valuations, refund source, deferred balances, agency payable, cost estimates
   versus actual bills, income statement and reconciliation controls.
5. Have the owner review completeness. Do not turn this demonstration, a GUI
   opening, a green check or a third-party web UI into migration approval.

The `.gnucash-xea` output is an account hierarchy example, not a transaction book.
The XML `.gnucash` output is a complete native-engine demo book. Keep these distinct.
No public evidence includes actual customer records.

The generator rejects older versions. The hosted Ubuntu 24 distribution SQL
backend reproduced a duplicate-book insertion failure; the native acceptance
container pins Ubuntu 26.04 and tests its current GnuCash rather than silently
claiming old-engine support. Desktop acceptance uses GnuCash 5.14.
