# Bifurcate software accounting boundary

One book represents one application operator/accounting entity. It can contain
that entity's own customer and vendor subledgers, never another entity's complete
private books. The sample has only fictional counterparties.

The operator sells software usage, subscriptions and support, and may arrange
customer-published models as an agent. It does not own RE8CH hardware or operate
the funds pool. No cash/bank account or external cash movement is used here.
Funds-pool receivables/clearing are claims and settlement control accounts.

Internal BFC and MODEL Credits are separate native GnuCash commodities. Each
split preserves commodity quantity and functional-currency value. Sample USD
valuations (0.10/BFC, 0.02/MODEL) come from explicit synthetic accounting policies;
they are not a 1:1 assumption, public market price, exchange order, redemption
promise or authority to move cash. All native price observations are dated and
refer back to that policy. Changes require valuation/FX treatment, not rewriting
historical split values. This first profile deliberately uses a constant rate.

Customer prepayments create obligations; quota reservation reclassifies the
obligation and earns no revenue. Approved usage earns revenue against the model
revision. Unused reservation returns to available obligations. A linked refund
uses contra-revenue and restores a customer obligation; the original usage is
retained. Subscription earnings are released only for the delivered period.
Customer-owned selling prices are not inferred from device costs.

Direct delivery hosting/API costs are separated from development, sales and
administration. A raw OpenCost estimate never creates a financial entry. The
fixture has an explicitly authorized estimate provision, its full reversal,
then an actual fictional bill, avoiding duplicate costs. Missing, placeholder or
expired price data is unavailable, not free. Production policy resolution stays
in `biziops/identity-gitops`; this library only defines the resulting book roles.

In the agency example gross buyer proceeds create a provider payable; only the
fee is revenue. Own application services use separate gross revenue accounts.
Which role applies is a contract-level decision, not an operator toggle to
inflate revenue. Tax accounts are present but inactive; no tax jurisdiction or
statutory compliance is asserted.

The template is not production acceptance. Quota concurrency, replay, multi-party
identity isolation, native engine crash recovery and complete historical migration
remain separately required. The owner's explicit native-book approval precedes
any migration of the live OmniLedger writer or data.
