# Cinder: biometric unlock stops working

Biometric unlock does not replace the passphrase. When it is switched on, the replica stores the key-encryption key in the platform's secure hardware, bound to the current biometric set. The OS invalidates that entry when a fingerprint or face is added or removed, when the screen lock is turned off, and on some Android builds after a major OS update.

After an invalidation the client falls back to the passphrase prompt and switches biometric unlock off. This is the platform working as designed.

To turn it back on, the owner unlocks once with the passphrase and re-enables the option in the notebook's security settings.

Trouble starts when the owner has relied on biometrics for a year and no longer remembers the passphrase. Then it is the lost-passphrase runbook. For that reason the client asks for the passphrase every 30 days even when biometrics are on. Do not offer to turn that prompt off.
