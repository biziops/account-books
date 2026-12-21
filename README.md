# biziops account books

Versioned native GnuCash account-book templates, official upstream XML sources
and synthetic acceptance. This library does not publish or migrate production
Identity/Billing services.

- [Book set](books/index.json): separate accounting entities and planned profiles.
- [Bifurcate software book](books/bifurcate-software/README.md): first implemented profile.
- [Cloud service distribution book](books/cloud-service-distribution/README.md): the distributor's book behind Catalog, with participant perspectives.
- [Design sources and decisions](docs/SOURCES.md): official chart examples and public software reporting.
- [Accounting boundaries](docs/ACCOUNTING-POLICY.md): internal Credits, valuations, estimates and cash pools.
- [Reproduce and validate](docs/ACCEPTANCE.md): native XML/SQLite creation and read-back.

All demo transactions and valuations are synthetic. No production migration is
accepted until the owner reviews the complete native book in GnuCash.

## Period reports

Call `tools.statements.statements(book, start, end)` with a validated native profile and ISO dates. The period includes start and excludes end. Use exact functional values from posted legs. Results are Fractions. The income report includes contra revenue, expenses and a signed chart breakdown. The closing balance sheet carries prior-period earnings. Direct cash flow groups only explicitly marked cash-equivalent accounts and classified operating, investing and financing movements. Credit balances and pool receivables are not bank cash. Inputs without mapped bank activity describe the book's scope only.
