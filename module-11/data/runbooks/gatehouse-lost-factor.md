# Gatehouse: second factor lost

A principal who has lost every enrolled factor and has no recovery codes left cannot complete a challenge. We can clear their factors, but only after identity proofing, because this is the path attackers ask for.

Proofing, all required:

1. The request comes from the primary address on the account.
2. The requester names two notebooks and the approximate month the account was created.
3. For T2, a tenant admin confirms through the admin console. If an admin confirms, steps 1 and 2 may be skipped.

Then: `nimctl gatehouse factors clear <principal-id> --ticket <id>`. All stamps are revoked, and the principal must enrol a new factor at the next sign-in when the tenant enforces one.

There is a 24-hour hold between proofing and clearing for accounts that are not on T2, and a notice goes to the primary address at the start of it. Do not shorten the hold.
