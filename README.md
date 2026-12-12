# biziops account books

Versioned native GnuCash account-book templates, official upstream XML sources
and synthetic acceptance. This library does not publish or migrate production
Identity/Billing services.

- [Book set](books/index.json): separate accounting entities and planned profiles.
- [Bifurcate software book](books/bifurcate-software/README.md): first implemented profile.
- [Design sources and decisions](docs/SOURCES.md): official chart examples and public software reporting.
- [Accounting boundaries](docs/ACCOUNTING-POLICY.md): internal Credits, valuations, estimates and cash pools.
- [Reproduce and validate](docs/ACCEPTANCE.md): native XML/SQLite creation and read-back.

All demo transactions and valuations are synthetic. No production migration is
accepted until the owner reviews the complete native book in GnuCash.
