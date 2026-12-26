# Magpie: multipart uploads that abort

Blobs above 8 MB are uploaded in parts of 8 MB each. Every part has a 60-second deadline, and the upload as a whole must complete within 24 hours of its first part. An upload that misses either limit is aborted and its parts are reclaimed.

The 60-second part deadline is what bites on slow uplinks: at under about 1 Mbit/s a part cannot finish in time, and the client retries the same part until it gives up. In `magpie_upload_aborts` this shows as reason `part_timeout`.

Options:

- Client 6.6 and later shrink the part size to 1 MB after two timeouts. Get the owner onto a current build.
- For one principal, `nimctl magpie tune <principal-id> part_deadline=180`.

Reason `too_large` is a different matter. The ceiling is 200 MB per blob and is not negotiable; the file has to be split or compressed.
