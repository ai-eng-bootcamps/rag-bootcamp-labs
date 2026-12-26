# Kestrel: oplog trim and long-absent replicas

The oplog is trimmed to 90 days. A replica that returns after a longer absence cannot replay from its cursor, because the ops it needs are gone, so the relay orders a reset: the den is rehydrated from current state.

The dangerous part is unsent work. Ops the replica produced while it was away were stamped against a base the oplog no longer has. Client 6.5 and later rebases them and, where it cannot, writes them out as forks. Older clients drop them during the reset.

Before telling anyone to reconnect an old machine:

1. Check the client version in the replica record.
2. If it is below 6.5, have the owner update the app first, while still disconnected from the network.
3. After the reset, look for forks dated around the reconnect and review them with the owner.

Dropped ops cannot be brought back from our side.
