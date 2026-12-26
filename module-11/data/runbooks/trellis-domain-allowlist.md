# Trellis: grants refused by the domain allowlist

T2 tenants can restrict who may receive grants. With `external_sharing=allowlist`, a grant to an address outside the listed domains fails with `domain_not_allowed`. With `external_sharing=off`, every grant to a non-member fails.

The message shown to the person inviting is deliberately vague, so the ticket usually comes from a member who has no idea the policy exists.

What we can do:

- Confirm the policy: `nimctl trellis tenant policy show <tenant>`.
- Point the member to their own admin. Only a tenant admin can add a domain, in the admin console.

Subdomains are not matched implicitly: `example.com` on the list does not cover `eu.example.com`. Consumer mail domains such as gmail.com can be listed, but the console asks for a second confirmation.

Link tokens are governed by a separate policy, `anonymous_links`, so one can be allowed while the other is off.
