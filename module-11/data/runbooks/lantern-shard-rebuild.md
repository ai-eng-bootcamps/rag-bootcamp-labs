# Lantern: damaged shard, partial results

Each tenant's postings are spread over shards keyed by notebook. If a shard fails its checksum on load, the query node skips it and serves what remains. The response carries `partial=true`, but no client surfaces that flag, so from outside it looks as if certain notebooks simply are not covered.

Detection: `lantern_shard_load_failures` above zero, or a ticket in which the gaps line up with whole notebooks.

Repair one shard:

1. `nimctl lantern shard list --tenant <tenant> --state failed`
2. `nimctl lantern shard rebuild <shard-id>`

A rebuild reads the notes from primary storage and normally completes within ten minutes. Do it one shard at a time. If more than five shards failed on the same node, cordon the node and page storage, because the disk is the likely culprit.
