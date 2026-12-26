# Tollbooth: switching a P1 subscription between terms

Monthly to annual takes effect immediately. The ledger credits the unused days of the current month and captures the annual price minus that credit. So the first annual capture is always a little under list price, which people take for an error.

Annual to monthly is deferred. The subscription is marked `switch_pending` and the monthly term starts when the annual one runs out. Nothing is refunded for the remaining months.

`nimctl tollbooth subscription show <id>` prints the current term, any pending switch and the credit that was applied.

If someone asks to move to monthly now and get the difference back, that is a refund request, not a term switch. Handle it under the refund runbook. The credit from a monthly-to-annual switch cannot be paid out; it only ever offsets the next capture.
