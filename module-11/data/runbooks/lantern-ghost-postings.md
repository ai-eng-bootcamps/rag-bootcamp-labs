# Lantern: ghost postings for tombstoned notes

When a note is tombstoned, Almanac emits a delete op and Lantern should drop the note's postings. If that op is lost (it has happened during consumer rebalances), the postings stay. Queries then return a hit whose note id resolves to a tombstone, and the client shows an error page on click.

Ghosts are harmless but they generate tickets, and for tenants under a legal hold they are a compliance problem, since the title remains visible in the result list.

Clean up with the reconcile job:

`nimctl lantern reconcile --tenant <tenant>`

It walks the postings, checks each note id against primary storage and drops the entries that have no live note. It is safe to run at any time and takes about a minute per 100k notes. If the ghosts return, the change stream is dropping deletes; escalate to the Kestrel team.
