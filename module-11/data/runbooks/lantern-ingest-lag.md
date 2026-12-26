# Lantern: ingest lag

Lantern consumes note ops from Kestrel's change stream and updates postings asynchronously. Normal lag is under five seconds. The pager fires when `lantern_ingest_lag_seconds` passes 120.

While lag is high, queries still succeed but answer from stale postings: anything created or edited inside the lag window is absent from results, and edited notes match on their old text.

Causes we have seen:

- A consumer group rebalance that never settles, visible as flapping partition ownership.
- One tenant bulk-loading through Ferry and filling the queue.
- A slow shard blocking its whole partition.

Actions: scale consumers with `nimctl lantern consumers scale`, move a noisy tenant to the bulk queue with `lantern tenant deprioritise`, and check shard health. Lag drains without any backfill once throughput recovers. On-device queries are not affected, since each replica keeps its own postings.
