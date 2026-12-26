# Tollbooth: double capture on one renewal

A renewal is two calls to the processor: authorise, then capture. If the capture call times out on our side, the renewal worker retries it. Workers before build 412 did not send an idempotency key on the retry, so the processor could execute both, and the ledger then holds two capture rows for one invoice.

Find them: `nimctl tollbooth ledger dupes --since 7d` lists invoices with more than one capture.

For each invoice:

1. Verify with the processor dashboard that both captures settled. A capture that is still pending will void by itself.
2. Reverse the later one: `nimctl tollbooth ledger reverse <capture-id> --reason duplicate`.
3. The reversal reaches the cardholder in 5 to 10 business days. Add that to the ticket.

Do not reverse both rows. The entitlement hangs off the first capture.
