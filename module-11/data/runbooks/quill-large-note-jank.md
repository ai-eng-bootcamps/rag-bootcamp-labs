# Quill: input latency on very large notes

Quill renders a note as a list of blocks and virtualises anything far outside the viewport. Latency stays flat up to roughly 5,000 blocks. Beyond that, two things degrade: each op triggers a layout pass over the block index, and the undo stack holds a reference to every block it has touched.

In practice it shows on notes used as running logs: a single note appended to daily for years.

Measure before guessing. The performance overlay (Ctrl+Alt+P) shows the block count and `op_apply_ms`. Anything above 16 ms is felt as lag.

Mitigations:

- Split the note. The editor offers "Split at heading" for this.
- Collapse old sections. Collapsed blocks are skipped by layout.
- On desktop, `quill.render_worker=on` moves layout off the main thread. It is experimental.

Embedded previews are rarely the cause, since they are lazy-loaded.
