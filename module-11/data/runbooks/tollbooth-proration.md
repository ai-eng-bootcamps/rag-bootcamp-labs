# Tollbooth: proration lines on seat changes

T2 subscriptions are billed per seat for a term. Adding a seat mid-term creates a proration line: the seat price multiplied by the fraction of the term that remains, captured immediately. Removing a seat creates no refund; the seat stays paid until the term ends and the count drops at renewal.

Finance gets questions because the line is small and oddly specific (for example 31.56 for a seat added with 80 days left) and arrives as a separate invoice.

To explain a line, run `nimctl tollbooth invoice explain <invoice-id>`. It prints the seat delta, the days remaining and the arithmetic.

Known wart: seats added and removed on the same day are still charged for that day. If a tenant admin did this by mistake, reverse the line with reason `same-day-seat`. That reversal needs no approval.
