# Cinder: enrolling a new replica for sealed notebooks

A new replica holds no notebook keys. It can obtain them in one of two ways:

1. Passphrase. Enter the notebook's passphrase on the new replica, which unwraps the key locally.
2. Approval. If the principal turned on "approve new devices", an already-enrolled replica must confirm a six-digit code, after which it wraps the key for the newcomer.

Tickets come from the second mode, when no enrolled replica is left: the old laptop was wiped, the handset was traded in. The approval request then waits indefinitely.

Way out: on the pending replica, choose "Use passphrase instead". This is always available, although the client hides it under "More options". With the passphrase also lost, see the lost-passphrase runbook.

Enrolled replicas are listed by `nimctl cinder replica list <principal-id>`. Revoking one there removes its wraps and does not help a pending one.
