# Kestrel: quarantined lane (poison op)

If a relay fails to apply the same op three times, it quarantines the whole lane so that ops are never applied out of order. Everything the replica produced after the poison op waits behind it.

The op is nearly always one of two kinds: a blob reference above the 200 MB ceiling, or a note body that breaks the Quill schema check (seen after a client bug in 6.3.1).

Find it: `nimctl kestrel lane quarantine list --principal <id>` prints the op id and the rejection reason.

Then either:

- `... quarantine skip <op-id>` to park that single op in the principal's dead-letter set and let the remaining ops flow, or
- for the oversized blob case, ask the owner to remove the file from the note; the replica then emits a corrected op and the lane clears by itself.

Never purge a quarantined lane. That discards work the replica has not delivered yet.
