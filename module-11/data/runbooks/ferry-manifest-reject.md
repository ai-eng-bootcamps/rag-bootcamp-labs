# Ferry: inbound manifest rejected

Every inbound job starts with a manifest pass. Ferry opens the uploaded archive, lists what it contains and validates the structure before a single note is created. A rejection at this stage fails the job within seconds, with `manifest_rejected` and a reason.

Reasons:

- `too_large`: the archive exceeds 2 GB. ENEX files from long-lived accounts often do.
- `malformed_xml`: an ENEX file truncated during download, or one with invalid characters in a title.
- `unsupported_layout`: a zip that is not one of the recognised shapes (ENEX, a Markdown folder, Notion's HTML layout, OneNote section files).
- `nested_archive`: a zip inside a zip.

For `too_large`, the source application can usually write one file per notebook, and each becomes its own job. For `malformed_xml`, `nimctl ferry manifest lint <upload-id>` prints the byte offset of the first error. A fresh download of the file fixes most cases.
