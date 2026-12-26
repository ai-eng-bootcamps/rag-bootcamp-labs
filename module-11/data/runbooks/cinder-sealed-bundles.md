# Cinder: sealed notebooks are missing from server-built bundles

Ferry's account bundle job runs on our servers and reads primary storage. For sealed notebooks it finds only ciphertext, so it leaves them out and adds a line to the bundle's `SKIPPED.txt`. People seldom read that file.

Sealed content can only be written out by a replica that holds the key:

- Desktop client: File > Export, with the notebook unlocked. The result is plaintext files on the local disk, and the client warns about that.
- Mobile clients do not offer it.
- The API returns ciphertext for sealed notes and nothing more.

For a data-subject request that must include sealed content, the bundle we produce is complete as far as we are able to make it. The cover letter template has a paragraph explaining that the remaining data is under the requester's sole control. Use it as written.
