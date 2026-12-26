# Tollbooth: tax id missing from finalised invoices

An invoice is finalised when its capture settles and is immutable from then on. Tenants in the EU and UK often add their tax registration number later and then need it printed on documents that already exist.

We do not edit a finalised invoice. We issue a credit note against it and a replacement that carries the tax id:

`nimctl tollbooth invoice reissue <invoice-id> --tax-id <value>`

The replacement keeps the original date and amounts. If the number validates against VIES and the tenant is outside our country of establishment, the reverse-charge rule applies: the reissue then drops the tax line and Tollbooth schedules a refund of the tax already captured.

Limits: reissue works for invoices up to 12 months old. Older ones go to finance by ticket. Future invoices pick the tax id up from the tenant's billing profile automatically.
