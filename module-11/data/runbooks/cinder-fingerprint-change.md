# Cinder: member key fingerprint changed

Every principal has an identity key pair used to wrap notebook keys for them. The clients show its fingerprint as a short "security code" and warn the other members of a sealed notebook when it changes.

Legitimate reasons for a change: the member reset their account password through the mail flow, which regenerates the identity key because the old private key was wrapped under the old password, or they re-enrolled after losing every replica.

An illegitimate reason would be someone substituting a key to read future notes. We cannot rule that out from the server side, and this is exactly why the warning exists.

Advice for the member who sees the warning: confirm the new code with the person over another channel, then mark it as verified. Until then the client withholds new wraps from that member.

`nimctl cinder identity history <principal-id>` lists key changes with timestamps and their cause.
