# Foghorn: stale push tokens

Mobile alerts are delivered through APNs and FCM to a token that the handset registers with us. Tokens change without notice: after an OS restore, after an app reinstall, and periodically on Android. A send to a dead token is answered `Unregistered`, and Foghorn deletes it.

The replica should register a fresh token at its next launch. It does not when the person has denied the OS permission, when the app has not been opened since the restore, or on de-Googled Android builds that have no FCM at all.

`nimctl foghorn push tokens <principal-id>` lists tokens per replica with the result of the last send.

Zero tokens for a replica: have the owner open the app and check the OS permission.
A token is present and sends succeed: the OS is hiding them, through a focus mode or a per-app summary. Nothing more can be done from our side.
