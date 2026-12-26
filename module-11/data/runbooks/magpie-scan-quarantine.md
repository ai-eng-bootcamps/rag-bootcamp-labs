# Magpie: blob quarantined by the scan lane

Every uploaded blob passes through a malware scan lane before it can be served. A blob with a positive verdict is quarantined: its bytes are kept, but presign requests are refused with `blob_quarantined` and clients render a placeholder tile in the note.

False positives cluster around password-protected archives, macro-enabled office files and installers.

Procedure:

1. `nimctl magpie scan show <blob-id>` gives the engine and the signature that fired.
2. If two of the three engines disagree with the verdict, release the blob: `nimctl magpie scan release <blob-id> --ticket <id>`.
3. If the verdict stands, do not release, whatever the customer says about the file.

Releases are logged and reviewed weekly. A tenant on T2 can have its own allow rule for a file type; security has to approve it.

Sealed notebooks are never scanned, because the lane cannot read their blobs.
