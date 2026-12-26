# Foghorn: reminders firing late

A reminder set on a note is a row in the scheduler with a due time. A poller picks up due rows every 30 seconds and hands them to the push and mail senders. End to end, a reminder should land within a minute of its due time.

It lands late when:

- The poller is behind. `foghorn_scheduler_lag_seconds` above 120 pages. The top of the hour is the busiest moment, because people choose round times.
- Push delivery is deferred by the platform. Both APNs and FCM hold normal-priority pushes for handsets in doze or low-power mode. We send reminders at high priority, but a vendor's battery manager can still delay them.
- Quiet hours hold the reminder until the window ends.

For the first case, scale the pollers: `nimctl foghorn scheduler scale`. Rows are processed in due order, so a backlog drains oldest first.

Reminders are never dropped. The latest one can arrive is at the next app launch.
