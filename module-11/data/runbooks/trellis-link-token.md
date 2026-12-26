# Trellis: link tokens that stop resolving

A link token is an anonymous read grant on one note, addressed by an unguessable URL. Tokens die for four reasons, and the resolver answers the same 404 for all of them so that it leaks nothing:

1. The owner revoked it.
2. It passed its expiry. Tenants can set a maximum lifetime, and the T2 default is 30 days.
3. The owner's entitlement no longer includes link tokens. On a lapse to F0, tokens beyond the first five are suspended, oldest kept.
4. The note was moved into a notebook whose policy forbids anonymous grants.

`nimctl trellis token show <token-prefix>` gives the state and the reason.

Suspended tokens come back by themselves when the entitlement returns. Expired and revoked tokens do not; the owner must mint a new one, and its URL will differ. We cannot extend or reactivate a token for anybody.
