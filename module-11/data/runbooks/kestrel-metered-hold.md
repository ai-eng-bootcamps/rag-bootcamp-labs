# Kestrel: lanes held by the metered-link policy

Not an outage. The mobile clients hold their lane closed when the OS reports a metered or constrained link, or when battery saver is active, unless the principal has turned on "use mobile data" in the app. The desktop client honours the OS metered flag as well, which surprises people who tether.

While a lane is held, the replica queues ops in its den and applies nothing from the relay. The fleet board shows the replica as `held`, not `stalled`.

Triage:

- `nimctl kestrel replica show <replica-id>` gives `hold_reason`: `metered`, `battery` or `background_restricted`.
- `background_restricted` is Android vendor power management killing our service. The fix is on the handset: exempt the app from battery optimisation.

There is no server-side override, and we do not want one.
