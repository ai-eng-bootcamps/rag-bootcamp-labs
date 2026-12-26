# Magpie: expired presigned URLs

Clients never fetch a blob through our API servers. They ask for a presigned URL and download straight from object storage. A presign is valid for 15 minutes.

Failures come from URLs that outlive their signature:

- The web client leaves a note open in a tab overnight; the embedded blob URLs are stale by morning and object storage answers 403.
- Third-party tools that scraped a URL out of the page.
- A replica clock more than 15 minutes fast, which makes every presign look expired on arrival.

The current web client refreshes presigns when a tab regains focus. If a ticket describes a 403 on blobs only, ask for a hard reload first, then check the machine's clock.

`nimctl magpie presign test <blob-id> --principal <id>` mints one server-side, to rule out a grant problem. A 403 from that command is a Trellis matter.
