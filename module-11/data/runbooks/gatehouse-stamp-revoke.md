# Gatehouse: revoking stamps

A stamp is the long-lived credential a replica holds after sign-in. Access tokens are minted from it every 15 minutes. Revoking a stamp cuts that replica off at its next mint, so at most 15 minutes later.

When to use it: a machine was lost or stolen, a principal suspects someone else is in their account, or offboarding without SCIM.

- One replica: `nimctl gatehouse stamp revoke --replica <replica-id>`
- Everything for a principal: `nimctl gatehouse stamp revoke --principal <id> --all`

The principal can do the same from the session list in account settings ("sign out everywhere").

Revocation does not wipe a den. A revoked replica keeps whatever note bodies it already held, encrypted with the den key, until the client next starts and sees the revocation; at that point it erases the den. For a stolen machine, say this clearly: the data is removed only if the client runs again.
