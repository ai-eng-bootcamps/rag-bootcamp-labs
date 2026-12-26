# Kestrel: relay brownout

Symptoms on our side: heartbeat timeouts climbing across many replicas at once, relay CPU pinned, `kestrel_relay_queue_depth` above 50k. Replicas respond by backing off, up to five minutes between attempts, so recovery lags the fix.

Usual causes are a deploy that restarted too many relays together, or one tenant doing a huge bulk change that fans out to thousands of lanes.

Runbook:

1. Post in #kestrel-oncall and open an incident; this one is visible to a large share of principals.
2. Scale the relay pool by 50 percent: `nimctl kestrel relay scale +50%`.
3. If one tenant is behind more than a third of the queue, shed it with `nimctl kestrel tenant defer <tenant>`. Its ops are kept and drain later.
4. Do not restart relays. A restart drops leases and makes the queue worse.

Status page wording lives in the incident template.
