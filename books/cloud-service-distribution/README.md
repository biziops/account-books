# Cloud service distribution book 0.1.0

The distributor's book for a cloud service catalog where billing and service are one:
no service is delivered without a posting. `book.json` is the authored specification;
`cloud-service-distribution.gnucash-xea` is its generated account template. The native
generator builds real XML or SQLite transaction books from it. All events are synthetic.

## Bifurcate: one resource, asymmetric purposes

A standard resource (compute, storage, network, model calls) is consumed once and forks
into purposes whose contexts differ. The same settlement is:

| Party | What the settlement is to them |
|---|---|
| Consumer | Its prepaid Credit asset decreases; service consumption is its expense |
| Provider (publishing organization) | Gross service income; the platform fee is its expense |
| Distributor (this book) | Customer obligations move from the consumer to the provider; only the fee is revenue |
| Infrastructure supplier | Hosting costs billed to the distributor (5110–5170) |

This book records the distributor side once. `perspectives.participant` defines how
an organization or person sees the same splits (`tools/perspective.py`): its wallets
and quotas become its assets (`P1110`, `P1120`) and the rest of each transaction is
classified by kind. Nothing is copied; `reconcile()` proves participants' positions
equal the distributor's obligations, and each participant's statements reconcile.

## Chart

- 1100 pool clearing and receivables; 1210 the platform's own Credit; 1300 infrastructure
  equipment and depreciation.
- 2110 customer wallets (available), 2120 quota escrow, 2130 subscription deferral, 2140 exchange-pool Credits;
  2210 provider payout pending; 2310/2320 supplier payables; 2400 approved cost
  provision; 2500 tax (inactive).
- 3100 capital, 3200 Credit issuance (grants without cash), 3300 retained earnings,
  3400 migration openings.
- 4110–4130 the platform's own services (principal); 4210 platform fee (agent);
  4910–4930 refunds and fee refunds as contra revenue.
- 5110 CPU, 5120 RAM, 5130 storage, 5140 external model API, 5150 delivery support,
  5160 network, 5170 equipment depreciation, 5180 the platform's own consumption of
  Credits; 5200–5500 operating expenses. Codes 5110–5160, 4110 and 4910 keep the
  meanings used by Catalog's current statements.

Every postable account has a unique `role`. Production should mount wallets and
system accounts by role rather than by hard-coded code.

## Production mapping (identity-gitops `billing.ensure_gnc_account`)

| Production today | Role | This chart |
|---|---|---|
| personal and organization wallets → 2111 | `consumer-wallet` | 2110 |
| `quota-escrow:*` → 2112 | `quota-escrow` | 2120 |
| `system:issuance` → 3100 | `issuance` | 3200 (3100 is real capital) |
| `system:revenue` → 4200 | `platform-fee` | 4210; own-service income splits to 4110–4130 |
| `funds-pool:*` (Credits held by an exchange pool) → 2111 | `exchange-pool` | 2140 (still a Credit obligation, not cash) |

Production posts cash purchases as issuance because cash custody lives in the funds-pool
book; this profile shows the complete distributor entry (pool clearing against the
customer obligation). Moving production to these mounts is a separate, owner-approved
identity-gitops migration.

## Boundaries

Credits are a separate commodity valued only by the dated synthetic policy (0.01 CNY);
no implicit cash value. Cash custody, exchange and redemption belong to the planned
funds-pool book; a provider's own complete books belong to the customer-service-provider
book. Taxes are present but inactive.
