# Magpie: region pinning and cross-region fetches

A tenant's blobs live in the region chosen at account creation, `us` or `eu`, and never leave it. There is no replication across regions and no edge cache for blob bytes, only for previews.

So a member of an `eu` tenant working from Singapore fetches every blob from Frankfurt. Text arrives quickly, because Kestrel relays exist in every region, while embeds trickle in. This is the expected cost of residency and not a fault.

What can be offered:

- Pinning notebooks before travel, so that Marmot holds the bodies and blobs locally.
- Nothing else. We cannot place a copy of pinned-region data elsewhere, even temporarily.

Changing a tenant's region is a migration project run by the storage team, takes weeks and needs a contract amendment. `nimctl magpie tenant show <tenant>` prints the region for anyone who asks where their data is held.
