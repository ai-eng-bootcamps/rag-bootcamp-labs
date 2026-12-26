# Tollbooth: capture settled, entitlement not granted

The entitlement service learns about a successful capture from the processor's webhook, not from our own API response. If the webhook is delayed or our receiver is down, the ledger has no capture row yet and the principal stays on the old SKU although the money has moved.

The pager fires on `tollbooth_webhook_age_seconds > 300`.

To unblock one principal without waiting:

1. Look the payment up in the processor dashboard and copy its id.
2. `nimctl tollbooth ledger import <payment-id>` pulls the capture and writes the row.
3. `nimctl tollbooth entitlement refresh <principal-id>`.

Clients cache the entitlement for ten minutes; a sign-out and sign-in picks it up sooner.

If the receiver itself is down, fix that first. The processor redelivers for 72 hours, so nothing has to be imported in bulk.
