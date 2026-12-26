# Tollbooth: the dunning ladder

When a renewal capture is declined, the subscription enters dunning. The ladder:

| Day | Action |
|---|---|
| 0 | Decline recorded, first notice sent |
| 3 | Retry, second notice |
| 7 | Retry, final notice |
| 14 | Subscription lapses, entitlement drops to F0 |

During days 0 to 14 the principal keeps the paid entitlement. After the lapse nothing is deleted, but F0 limits apply at once: the replica cap, the 1 GB blob quota (blobs become read-only above it) and 60 days of snapshots.

To take someone off the ladder they must update the payment method, which triggers an immediate retry. We can also retry by hand: `nimctl tollbooth dunning retry <subscription-id>`.

A lapsed subscription is reinstated by any successful capture within 60 days. After that the principal has to subscribe again from scratch.
