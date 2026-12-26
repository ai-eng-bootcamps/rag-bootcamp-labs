# Marmot: den key missing from the OS keystore

The den is encrypted with a random key kept in the platform keystore (Keychain, Android Keystore, DPAPI). If the key is gone the den is unreadable and Marmot treats the replica as brand new: it asks for credentials again and starts a catch-up.

The key goes missing when:

- a handset is restored from a backup onto different hardware, since keystore items marked device-only do not transfer;
- a Windows profile is migrated or a domain password is force-reset, which invalidates DPAPI secrets;
- an Android user clears credentials in system settings.

This is by design, and no recovery of the old den is possible. What matters is whether it held unsent ops. Look at the last heartbeat of the old replica record: if `unsent_ops` was above 0, that work is lost, and the customer should be told so plainly.

Release the old replica record afterwards so it does not count against the cap.
