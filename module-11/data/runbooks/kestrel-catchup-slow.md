# Kestrel: slow first catch-up on a new replica

A fresh replica has an empty den, so Kestrel streams the full oplog-derived state for the principal before the lane goes live. For most principals that takes under two minutes. It degrades badly above roughly 40,000 notes, or when the principal carries a lot of large blobs, because catch-up is serial per notebook and Magpie fetches are throttled to four at a time.

Expected numbers: about 300 notes per second for text, far less once blob fetches dominate.

Things that help, in order:

- Check `catchup_phase` in the replica record. If it reads `blobs`, the text is already there and usable.
- Raise the principal's blob concurrency to 12 with `nimctl kestrel catchup tune`.
- If the phase has not changed for 30 minutes, restart catch-up; it resumes from the last finished notebook.
