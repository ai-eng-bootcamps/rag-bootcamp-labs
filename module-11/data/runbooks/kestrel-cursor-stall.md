# Kestrel: lane cursor stall

**Pager:** `kestrel_lane_cursor_age > 15m` on a single replica.

A replica's lane cursor stops advancing when the relay that held its lease died mid-batch and never released it. The replica keeps heartbeating, so it shows green on the fleet board, but no ops are delivered down its lane and the ones it produced sit unacknowledged.

Confirm with `nimctl kestrel lane show <replica-id>`: a `lease_owner` that points at a relay which is no longer in the pool is the giveaway.

Fix: `nimctl kestrel lane release <replica-id>`. Another relay picks the lane up within a minute and replays from the last acknowledged op. Nothing is lost, because the oplog still holds everything past the cursor. If more than twenty lanes are stalled at once, treat it as a relay brownout and follow that runbook.
