# Gatehouse: IdP signing certificate rolled over

Each T2 tenant's SAML connection stores the IdP's signing certificate. If the IdP starts signing with a new certificate and we still hold the old one, signature validation fails and every assertion from that tenant is refused with `signature_invalid`.

Tenants whose connection was set up from a metadata URL are refreshed every six hours and normally never notice. Those who pasted the certificate by hand are the ones who break.

Fix paths:

- The tenant admin uploads the new certificate in the admin console, under the SAML connection. Two certificates can be active side by side, so this can be done ahead of a planned rollover.
- If no admin can get in, verify the requester through the tenant's security contact on file, then `nimctl gatehouse tenant add-cert <tenant> <pem-file>`.

Connections warn 30 days before a stored certificate's expiry date. An early rollover gives no warning.
