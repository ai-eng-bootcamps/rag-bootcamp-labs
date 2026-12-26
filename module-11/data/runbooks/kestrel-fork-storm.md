# Kestrel: fork storm from a skewed replica clock

Kestrel orders concurrent ops by hybrid timestamp. When a replica's wall clock is far off (we have seen one set eleven years ahead), every op it emits wins or loses against the wrong peers, and the merge step gives up and writes a fork for each affected note. One replica can produce hundreds of forks in an hour.

How to spot it: `kestrel_forks_created` spikes for one principal, and all forks share a single origin replica.

What to do:

1. Fence the replica: `nimctl kestrel replica fence <replica-id>`. It stops emitting but keeps its unsent ops.
2. Ask the owner to correct the date and time on that machine.
3. Unfence. Kestrel re-stamps the held ops on the way in.
4. Run `nimctl kestrel forks collapse --principal <id> --identical-only` to remove the forks whose body matches the original.
