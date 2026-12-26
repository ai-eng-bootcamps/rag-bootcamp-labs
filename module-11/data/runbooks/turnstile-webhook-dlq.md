# Turnstile: webhook deliveries in the DLQ

Turnstile posts an event to each subscribed endpoint and expects a 2xx within ten seconds. On failure it retries five times with growing delays, the last about an hour after the first. After that the event is moved to the subscription's DLQ and kept for seven days.

A subscription with 100 consecutive failures is paused, and the owner is mailed.

Replaying is self-service through `POST /v2/webhooks/{id}/replay`, or from our side:

`nimctl turnstile dlq replay <subscription-id> --since <timestamp>`

Events are replayed in their original order and carry their original event ids, so a receiver that de-duplicates on id is safe. One that does not will process repeats.

Events older than seven days are gone from the DLQ. To close a larger gap, the receiver should list changes through the API using `updated_since`.
