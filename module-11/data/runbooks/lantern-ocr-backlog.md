# Lantern: OCR lane backlog

Text inside images and PDF pages reaches the postings through a separate lane: Magpie emits a blob-ready event, an OCR worker extracts the text, and Lantern attaches it to the parent note. The lane is best-effort and has its own queue.

A healthy lane clears a blob in about a minute. During a backlog, blobs wait hours, and until they are processed their parent notes match on typed text only.

Notes for on-call:

- The entitlement check comes first. The OCR lane runs for P1 and T2 only; F0 blobs are never enqueued, and that is not a backlog.
- `nimctl lantern ocr queue` shows depth and the oldest item.
- Workers are GPU-backed and scale slowly. Request capacity early.
- Pages above 40 megapixels and PDFs beyond 300 pages are skipped and flagged `ocr_skipped`.

To retry one item: `nimctl lantern ocr requeue <blob-id>`.
