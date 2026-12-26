# Ferry: duplicates after an inbound job is run twice

Ferry de-duplicates on the source GUID. Every note it creates records the id it had in the source system, and a later job that meets the same GUID in the same destination notebook updates that note and creates nothing new.

Duplicates appear when the guard has nothing to match on:

- The second job targeted a different destination notebook.
- The source format has no stable ids. Markdown folders and plain HTML have none, so Ferry falls back to path plus title, and a renamed folder defeats that.
- The first job's notes were edited afterwards and `--preserve-edits` was set, which makes Ferry create a sibling and leave the edited note alone.

Cleanup: `nimctl ferry job rollback <job-id>` tombstones everything a given job created, provided those notes have not been edited since. It is available for 30 days after the job. Roll back the later job, not the earlier one.
