# Cinder: lost passphrase on a sealed notebook

Cinder never sees a passphrase. The replica stretches it into a key-encryption key, uses that to unwrap the notebook key, and only wrapped keys and ciphertext are stored with us. There is no escrow, no recovery key held by Nimbus and no back door for staff.

So when the passphrase is gone, nothing we do recovers the notebook. Do not escalate these, and do not suggest that engineering might have a way.

Two things are worth checking with the owner:

- A replica where the notebook is currently unlocked. While it stays unlocked, the notes can be copied into an unsealed notebook. Tell them not to quit the client.
- The recovery sheet. At sealing, the client offered a printable sheet with a 24-word phrase. If they kept it, "Unlock with recovery phrase" lets them set a new passphrase.

Any other outcome is a permanent loss.
