# Gatehouse: change of primary address stuck in pending

Changing the primary address is a two-sided confirmation. Gatehouse mails a link to the new address and a notice with a cancel link to the old one. The change is applied when the new-address link is opened, and it stays `pending` for up to 72 hours.

Stuck cases:

- The new address already belongs to another principal, often a forgotten F0 account. The link then fails with `address_in_use`. That account has to be deleted or merged first.
- The confirmation never arrived. Check Foghorn's suppression list for the new address.
- A T2 tenant with SSO enforced: the address is owned by the IdP and cannot be changed here at all. It has to change in the IdP, and SCIM carries it over.

`nimctl gatehouse address-change show <principal-id>` prints the pending record. Never apply a change by hand without the confirmation.
