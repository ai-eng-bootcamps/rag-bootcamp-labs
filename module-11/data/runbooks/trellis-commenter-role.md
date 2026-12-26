# Trellis: commenter role disabled by tenant policy

Grant levels are owner, editor, commenter and viewer. Commenter is the only level a tenant can switch off: the T2 policy `allow_commenter=false` collapses it into viewer. Existing commenter grants are not deleted. They are evaluated as viewer for as long as the policy is off.

The effect in the clients is that the margin where annotations are entered disappears for those principals, with no explanation, and tickets arrive that describe it as a regression.

`nimctl trellis tenant policy show <tenant>` settles it.

The policy is the tenant's to change, in the admin console under the collaboration settings. We do not flip it for them. Some tenants set it on purpose for records-management reasons, and their compliance team will want to know who asked.

Annotations written before the policy change remain visible to everyone who holds a grant.
