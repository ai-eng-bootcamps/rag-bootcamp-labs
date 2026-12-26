# Ferry: outbound bundle job exceeds its deadline

An account bundle is produced by a single worker that walks every notebook, renders the notes and streams the blobs into a zip. The job deadline is 60 minutes. A job that exceeds it is killed and marked `failed_deadline`. The mail with the download link is sent only on success, so from the requester's side nothing ever arrives.

Tenants with more than about 80 GB of blobs cannot finish inside the deadline.

Options:

- Per-notebook bundles, which the client offers from each notebook's menu.
- Chunked mode: `nimctl ferry bundle start <principal-id> --chunked` splits the work into 10 GB parts. Each part is its own job with its own link, and the links stay valid for seven days.
- Text only: `--no-blobs` completes in minutes for almost any account.

Do not raise the deadline for one job. Workers are recycled hourly and the job would be killed regardless.
