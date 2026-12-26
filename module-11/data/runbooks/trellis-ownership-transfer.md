# Trellis: transferring the owner grant

The owner grant on a notebook can be handed to any principal who already holds an editor grant on it. The current owner starts the transfer in the notebook's member list, and the recipient has seven days to accept. Until then nothing changes.

On acceptance:

- The previous owner becomes an editor.
- The blob quota charged for the notebook moves to the new owner. If that would put them over quota, acceptance is refused with `recipient_over_quota`.
- Link tokens survive. Sealed notebooks cannot be transferred at all, because the Cinder key hierarchy is rooted in the owner.

Across tenants, a transfer is blocked unless both tenants allow external sharing with each other.

If the current owner is unreachable but not deleted, a tenant admin can force the transfer from the admin console. We do not force transfers for personal accounts.
