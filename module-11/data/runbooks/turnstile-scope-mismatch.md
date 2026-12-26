# Turnstile: 403 from a PAT with insufficient scope

PATs carry scopes: `notes:read`, `notes:write`, `notebooks:admin` and `webhooks:manage`. The PAT creation dialog has only `notes:read` ticked by default. A call outside the PAT's scopes is refused with `403 insufficient_scope`, and the `WWW-Authenticate` header names the scope that was required.

Callers frequently mistake this for a grant problem, since `GET` requests succeed and `POST`, `PATCH` and `DELETE` do not.

Tell the two apart by the error code. `insufficient_scope` comes from Turnstile and concerns the PAT. `no_grant` comes from Trellis and concerns the principal's rights on that particular notebook.

Scopes cannot be added to an existing PAT. A new one has to be minted with the right boxes ticked.

T2 tenants can cap the scopes their members are allowed to mint. If a box is greyed out in the dialog, that tenant policy is the reason.
