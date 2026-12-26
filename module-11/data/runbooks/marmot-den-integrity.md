# Marmot: den fails its integrity check

Marmot runs a quick integrity check on the den at every cold open. A failure means pages were torn, almost always by a power cut or a force-kill during a write. The client then refuses to mount the den and falls back to an empty shell, or on builds before 6.2 it exits right after the splash screen.

Recovery is to rehydrate:

1. Confirm in the replica record that `unsent_ops` is 0. If it is not, stop and go to step 3.
2. Have the owner choose Help > Rebuild local data. Marmot moves the damaged den aside and Kestrel runs a fresh catch-up.
3. With unsent ops present, collect the den through the diagnostics upload first. The storage team can usually salvage the op journal, which lives in a separate file.

A den that fails twice on one machine points at the disk, not at us.
