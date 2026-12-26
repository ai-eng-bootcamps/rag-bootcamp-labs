# Magpie: dedupe reference count errors

Magpie stores identical bytes once per tenant. Every note that embeds the blob holds a reference, and the bytes are purged only when the count reaches zero.

Bug class: a count that is too low. The known source was note duplication in clients before 6.1, which copied the embed without taking a reference. When one of the two notes was later purged, the count hit zero and the bytes went with it, leaving the surviving note with a dangling embed.

Detection: `blob_not_found` on a presign request for a note that is itself alive.

Recovery depends on timing. Object storage keeps purged bytes in a versioned bucket for 14 days:

`nimctl magpie blob undelete <blob-id>`

After 14 days the bytes are unrecoverable from our side; the only source is a replica that still has them in its den.

To audit a tenant, run `nimctl magpie refcount verify --tenant <tenant>`.
