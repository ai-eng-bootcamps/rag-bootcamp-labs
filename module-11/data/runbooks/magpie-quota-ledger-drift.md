# Magpie: quota ledger drift

A principal's usage figure is not computed on demand. It is a running total in the quota ledger, incremented when a blob is committed and decremented when the last reference to it is tombstoned and the Almanac sweep finally purges it.

Two facts follow. Usage does not fall when a note is deleted; it falls up to 30 days later, when the tombstone is swept. And if a decrement is lost, the total stays too high for good and new uploads are refused with `quota_exceeded` on an account that looks half empty.

Recount from the source of truth:

`nimctl magpie quota recount <principal-id>`

The command prints the old and new totals. A difference above 5 percent should be reported in #magpie with the principal id, since it suggests a new leak. To free space at once, the owner can purge tombstones early from the client.
