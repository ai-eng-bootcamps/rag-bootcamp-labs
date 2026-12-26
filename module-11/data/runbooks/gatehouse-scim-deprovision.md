# Gatehouse: SCIM deprovision did not take effect

When an IdP removes a person, it sends a SCIM `PATCH active=false` or a `DELETE`. Gatehouse then suspends the principal, revokes their stamps and tells Trellis to drop their grants. If any link in that chain fails, the leaver keeps working access.

Where it breaks:

- The IdP only unassigned the app and its SCIM connector is set to "do not deactivate". Nothing was ever sent. Check the SCIM request log for the tenant.
- The request arrived but named an `externalId` we do not have, usually because the person was invited by hand before SCIM was turned on, so there are two principals.
- Our SCIM token for the tenant expired, and the IdP has been collecting 401 responses.

Immediate containment is always the same: suspend the principal in Backoffice, which also revokes the stamps. Then repair the mapping with `nimctl gatehouse scim link <principal-id> <externalId>`.
