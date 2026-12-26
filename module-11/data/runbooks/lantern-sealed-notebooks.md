# Lantern: sealed notebooks are absent from server postings

Expected behaviour that gets reported as a defect. Notes in a Cinder-sealed notebook reach our servers as ciphertext, so Lantern has nothing to tokenise and skips them. The OCR lane skips their blobs for the same reason.

Each replica that holds the notebook's key builds postings for it locally, inside the den. Consequences:

- Queries from the native clients cover sealed notebooks, but only on a replica where the notebook has been unlocked at least once.
- The web client keeps no persistent den, so it never covers them.
- API queries never cover them.

Nothing can be changed on the server side. If a native client fails to cover a sealed notebook that is unlocked, its local postings may be damaged: Help > Rebuild search data recreates them without touching the notes.
