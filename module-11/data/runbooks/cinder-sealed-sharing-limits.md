# Cinder: grants that sealed notebooks cannot have

Sealing restricts what Trellis may grant, because every reader needs a wrapped key and a wrap needs an identity key to wrap to.

Not available on a sealed notebook:

- Link tokens. An anonymous reader has no identity key.
- Grants to principals who have never signed in. The grant stays `pending_key` until they do.
- Guests from a tenant whose policy disables sealed content.
- The commenter level. Sealed notebooks have owner, editor and viewer only.

The clients grey out the unavailable controls. A member who needs a public copy of one note has to move or duplicate it into an unsealed notebook, which decrypts it on their replica and uploads plaintext. It is an explicit, logged action.

Unsealing a whole notebook is possible for the owner and cannot be undone for snapshots already stored unsealed.
