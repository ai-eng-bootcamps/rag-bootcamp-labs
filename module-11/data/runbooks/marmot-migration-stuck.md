# Marmot: schema migration does not finish

Each client release may carry den migrations. They run at the first open after an update, behind a blocking progress screen. Most take seconds. Migration 41, shipped in 6.4, rewrites every note row and has been reported to sit at the same percentage for an hour on dens above 5 GB.

It is usually still working. The progress figure counts tables, not rows, so it stays flat during the long one.

Guidance:

- Keep the client in the foreground and on power. Mobile OSes suspend it otherwise, and the migration restarts from its last savepoint.
- Do not reinstall. Reinstalling discards the den together with any unsent ops.
- If the diagnostics bundle shows `migration_error`, the den needs a rehydrate. Check for unsent ops first, as in the integrity runbook.

Migration 41 has been resumable in smaller steps since 6.4.2. Push the update where you can.
