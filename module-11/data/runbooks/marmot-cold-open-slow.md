# Marmot: slow cold open

Budget: the first paint of the note list within 2 seconds of a cold open. We miss it mainly on spinning disks and low-end Android, for dens above 3 GB.

Where the time goes, from traces:

- Replaying a large WAL (see the WAL bloat runbook).
- Rebuilding the on-device search postings after an unclean exit. Lantern's local index lives next to the den and is discarded if its checksum is off.
- Antivirus on Windows scanning the den file each time it is opened.

What to try:

1. Read `cold_open_ms` and the phase breakdown in the diagnostics bundle.
2. For the WAL phase, force a checkpoint by quitting cleanly.
3. For the postings phase, leave the client open until the rebuild completes once; it is not repeated after a clean exit.
4. For antivirus, the customer's IT can exclude the Nimbus data directory.
