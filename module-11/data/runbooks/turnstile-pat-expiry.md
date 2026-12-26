# Turnstile: PAT stops authenticating

A PAT is rejected with `401 invalid_token` for one of these reasons, and the response body does not say which:

- It reached its expiry. PATs are minted with a lifetime of at most 365 days, and the mail reminder goes out 14 days ahead.
- The principal changed or reset their password. That revokes every PAT they own, by design.
- The principal was suspended, or SCIM-deactivated.
- A tenant admin revoked it from the admin console.

`nimctl turnstile pat show <pat-prefix>` gives the state and the cause. The first eight characters of the PAT are enough and are safe to ask for.

A dead PAT cannot be revived. The owner mints a new one and updates the caller.

For integrations that should outlive any single employee, T2 tenants ought to use a service principal: its PATs are not tied to a person's password or employment.
