# Foghorn: duplicate digests

The daily digest is assembled by a scheduled job, one run per timezone bucket. Each run writes a row to `digest_runs` and skips principals who already have a row for that date.

Duplicates mean the guard was bypassed. Known ways:

- A failed run is retried by the scheduler after it had already sent to part of its bucket but before the rows were committed. The retry sends to those people again.
- A principal changed timezone during the day and falls into a second bucket.
- Someone ran the job by hand for a tenant with `--force`.

Sent mail cannot be recalled.

Stop further copies: `nimctl foghorn digest pause --date <date>`, then work out which case applies from the scheduler history.

Since build 230 each recipient's row is committed before the send, so a retry can skip a digest but never repeat one. If duplicates appear on a newer build, it is something new: open an incident.
