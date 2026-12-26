# Turnstile: calls refused by the tenant network allowlist

T2 tenants can limit API access to listed CIDR ranges. A call from any other address is refused with `403 network_not_allowed` before authentication is even looked at, so a perfectly valid PAT fails.

The typical ticket follows a move: a job was shifted to a new cloud region, an office changed provider, or a vendor's integration began calling from different egress addresses.

- `nimctl turnstile tenant allowlist show <tenant>` prints the ranges.
- The refused source address is in the Turnstile access log, and in the tenant's own audit log under `api.denied`.

Only a tenant admin may edit the list, in the admin console under the API settings. We do not add ranges on request.

The allowlist covers the API only. The native and web clients have a separate tenant policy, `client_network_policy`, which is switched off by default.
