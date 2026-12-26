# Cinder: slow unlock from KDF cost

The passphrase is stretched with Argon2id. The parameters are stored with the wrapped key and were chosen on the replica that sealed the notebook, calibrated to take about half a second on that machine. A notebook sealed on a recent workstation can demand 1 GB of memory and several passes.

Every other replica has to run the same parameters to unlock. A low-end handset may need 30 to 60 seconds, or the OS kills the app for memory use before it finishes, which looks like a crash at the passphrase prompt.

The parameters can be lowered by re-wrapping. On a capable replica with the notebook unlocked: notebook settings, "Adjust unlock cost", choose "compatible". This rewrites the wrapped key with 64 MB of memory and three passes, and the note ciphertext is untouched.

Nothing can be done from the server, since we cannot unwrap the key.
