# Turnstile: token bucket exhaustion

Turnstile meters every API principal with a token bucket: 120 tokens per minute on P1, 600 on T2, refilled continuously, with a burst allowance of one minute's worth. An empty bucket answers `429` with a `Retry-After` header.

Before doing anything, find out which case it is:

- A caller that ignores `Retry-After` and hammers. `turnstile_429_ratio` near 1.0 for one PAT. The fix is theirs.
- A bulk job with a legitimate need, such as a nightly export of everything. Point them to the batch endpoints, which cost one token per 50 notes.
- A T2 tenant where many integrations share a single PAT. Buckets are per PAT, so separate PATs give separate buckets.

A temporary uplift is possible for T2: `nimctl turnstile bucket set <pat-id> --rate 1200 --expires 7d`. It needs the account manager's name on the ticket. There is no uplift for P1.
