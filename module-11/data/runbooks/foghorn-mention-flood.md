# Foghorn: mention floods

An @-mention in a note produces a push and a mail to the person named. One op can carry many mentions, for instance a pasted attendee list or a template that names a whole group. Before the limiter existed, an edit loop in an integration once produced 40,000 mails in ten minutes.

Limits now in force:

- At most 20 mention alerts per recipient per author per hour. The excess is folded into one summary.
- `@all` in a notebook with more than 50 members asks the author to confirm.
- An author who triggers more than 500 alerts in an hour is muted for the rest of it: mentions still link, but nothing is sent.

To stop a flood in progress: `nimctl foghorn mute author <principal-id> --for 1h`.

To clear what is still queued: `nimctl foghorn queue purge --author <principal-id> --category mention`.

Recipients can turn mention mail off per notebook.
