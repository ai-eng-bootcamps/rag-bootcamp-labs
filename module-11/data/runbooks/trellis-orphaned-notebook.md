# Trellis: notebook with no owner principal

Every notebook has exactly one owner grant. If the owning principal is deleted, as opposed to suspended, the notebook is orphaned: its other grants still work, so editors keep editing, but nobody can manage membership, rename the notebook or delete it.

For T2, SCIM deletes are meant to trigger an automatic reassignment to the tenant's default admin. Orphans appear when no default admin was set at that moment.

List them with `nimctl trellis orphans --tenant <tenant>`.

Reassign one with `nimctl trellis owner set <notebook-id> <principal-id>`. This requires a request from a tenant admin, on a ticket.

For personal accounts (F0, P1) an orphan can only mean that account deletion is still in its 30-day grace period. Do nothing. The notebook goes with the account, and the editors lose it.
