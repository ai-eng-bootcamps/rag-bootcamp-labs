# Almanac: bulk tombstone lift

For mass deletions: a member emptied a team notebook, an integration with a bad filter, or an account takeover. Hundreds or thousands of tombstones are written within minutes, usually by one principal.

Scope it first:

`nimctl almanac tombstone list --tenant <tenant> --by <principal-id> --between <start> <end>`

Review the count with the requester, then lift:

`nimctl almanac tombstone lift --from-list <file>`

Lifts go at 50 notes per second and come back with their notebooks, grants and snapshots intact. Notebooks that were tombstoned themselves must be lifted before the notes inside them.

If a takeover is suspected, revoke the principal's stamps through Gatehouse before lifting anything, or the notes may simply be deleted again. The 30-day sweep limit applies here as everywhere. For a tenant in the middle of an incident, place a sweep hold while the scope is being worked out.
