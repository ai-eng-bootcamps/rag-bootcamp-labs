# Gatehouse: SAML assertions rejected for time skew

Gatehouse validates the `NotBefore` and `NotOnOrAfter` conditions on every assertion with a tolerance of 60 seconds. When the IdP's clock drifts ahead of ours, fresh assertions arrive "from the future" and are rejected with `assertion_not_yet_valid`. It hits every principal of that tenant at once, typically first thing on a Monday after the IdP host was patched.

Check `gatehouse_assertion_rejects` grouped by tenant and reason.

Short-term: widen the tolerance for the tenant, `nimctl gatehouse tenant set-skew <tenant> 300`. This is allowed up to 300 seconds without security review.

Real fix: the tenant's IT corrects NTP on the IdP. Send them the reject sample, which includes both timestamps. Set the skew back to 60 afterwards; the override expires by itself after seven days in any case.

Break-glass admins with a local password are not affected and can still get in.
