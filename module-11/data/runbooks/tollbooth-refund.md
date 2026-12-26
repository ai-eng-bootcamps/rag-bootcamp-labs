# Tollbooth: refunds and the 14-day window

Policy: an annual capture can be refunded in full within 14 days if the principal asks. Monthly captures are not refundable, but support may grant one as goodwill, at most once per principal.

Mechanics:

1. `nimctl tollbooth ledger reverse <capture-id> --reason customer-request`
2. The entitlement drops to F0 immediately, not at the end of the term. Warn the customer before you run it, because over-quota blobs turn read-only.
3. The processor returns the funds in 5 to 10 business days.

Outside the window, an annual subscriber can be offered a switch to the monthly term at expiry and nothing more. Partial refunds for unused months need a finance lead's approval and are rare.

Captures made through the App Store or Google Play are not in our ledger at all. Those requests go to the store.
