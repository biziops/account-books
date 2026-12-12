# Sources and design decisions

Official GnuCash 5.14 examples are referenced through the pinned
`upstream/gnucash` Git submodule. OpenCost documentation is also referenced
through `upstream/opencost-website`. Gitlinks and `sources.lock.json` fix the
exact commits; no upstream repository files are copied into this repository. The upstream C Business
Accounts template supplies the ordinary five-category business hierarchy and
receivable/payable structure. The Chinese Business Accounts template provides a
localized comparison. Our software-specific chart, codes and event examples are
our own authored design, not an unchanged upstream chart. Refer to the upstream
license overview in its submodule; newly authored code and models use GPL-3.0-or-later.

| Reference | Design input | Implemented decision |
|---|---|---|
| [GnuCash official business XML](https://github.com/Gnucash/gnucash/blob/603e6ced4673c10269b078259d31f1668a33b129/data/accounts/C/acctchrt_business.gnucash-xea) | Hierarchical business accounts | Five root categories, native account types, stable codes and placeholder parents |
| [Snowflake FY2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1640147/000164014725000052/snow-20250131.htm), revenue recognition and cost of revenue | Usage earned through consumption; advance consideration remains deferred; hosting is a delivery cost | Separate available/reserved customer obligations, usage revenue, and direct hosting/API costs |
| [Salesforce FY2026 annual report](https://s205.q4cdn.com/626266368/files/doc_financials/2026/ar/Salesforce-FY26-Annual-Report_Bookmarked.pdf), financial statements and revenue policies | Subscription/support, delivery costs, R&D, sales and administration | Distinct subscription/support revenues, cost of revenue and operating expense branches |
| [IFRS 15 overview](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/) and [software reseller principal/agent decision](https://www.ifrs.org/content/dam/ifrs/supporting-implementation/agenda-decisions/2022/principal-versus-agent-software-reseller-may-2022.pdf) | Performance obligations and principal/agent distinction | Prepayments are not automatically revenue; agency provider proceeds are liabilities and only the commission is platform revenue |
| [OpenCost custom pricing](https://opencost.io/docs/configuration/on-prem/) | Customer cost parameters and reference estimates | Keep cost observations/estimates separate from recognized vendor bills and customer selling prices |

Public companies publish financial statements and policies, not their complete
internal chart of accounts. We do not claim to reproduce one, nor claim their
business facts or IFRS classification apply automatically to every customer.
Contract terms, accounting entity, functional currency, taxes and local reporting
need explicit profile decisions. This prototype uses disclosed synthetic policies.
