# Ferry: data-subject access bundles

A request by a person for a copy of the personal data we hold on them is handled by privacy, not by support, and has a statutory deadline of one month. Support's part is to recognise the request, tag the ticket `dsar` and not answer the substance.

The bundle is broader than an ordinary account bundle. Besides notes and blobs it includes profile fields, the replica list, the auth log, Tollbooth invoices, Foghorn send history and any support tickets.

Privacy triggers it with `nimctl ferry dsar start <principal-id> --matter <ref>`, after verifying the requester's identity.

Points that trip people up:

- A member of a T2 tenant: the tenant is the controller for the workspace content. We refer the person to their employer and supply only the data we control.
- Sealed notebooks are left out. See the Cinder runbook on bundles.
- The link is valid for 30 days and each download is logged.
