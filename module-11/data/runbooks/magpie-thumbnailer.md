# Magpie: missing previews (thumbnailer failures)

Previews are rendered by the thumbnailer after the scan lane clears a blob. If rendering fails, the blob itself is intact and downloadable, and the note shows a neutral tile where the preview should be.

Failure reasons in `magpie_thumb_failures`:

- `unsupported_codec`: HEIC and AVIF from recent handsets when the worker image lacks the codec. Fixed in worker image 88; older workers may still be in rotation.
- `dimension_limit`: images above 100 megapixels.
- `timeout`: PDFs with very heavy vector pages.

Re-render one blob with `nimctl magpie thumb requeue <blob-id>`. For a whole principal after a worker fix, use `nimctl magpie thumb backfill --principal <id>`.

Previews for blobs in sealed notebooks are rendered on the replica and never by us. Problems there belong to the client team.
