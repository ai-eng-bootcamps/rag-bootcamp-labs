# Tollbooth: chargeback received

A chargeback means the cardholder disputed a capture with their bank. The processor withdraws the funds and notifies us, and Tollbooth reacts automatically: the subscription is flagged `disputed`, the entitlement is frozen at F0 and new captures on that card are blocked.

The principal can still sign in and read everything. What they lose is paid features, and they cannot buy again with the same card until the dispute closes.

On-call does not fight disputes; finance does, inside the processor's portal. Our part:

- If the customer says the dispute was a mistake, they must withdraw it with their bank. We cannot.
- Once the processor reports `dispute_won` or `dispute_withdrawn`, Tollbooth lifts the flag by itself, usually within a day.
- For a known-good T2 tenant, a finance lead may lift the freeze early: `nimctl tollbooth dispute override <subscription-id>`.
