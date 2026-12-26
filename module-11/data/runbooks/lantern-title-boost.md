# Lantern: exact-title matches ranked too low

Ranking is BM25 over the body plus a boost for title matches and a recency factor. Since the 2025-09 scoring change the recency factor can outweigh the title boost, so a note edited this morning that mentions a phrase once in passing can outrank an older note whose title is exactly that phrase.

This is a tuning matter, not an incident.

- The boost can be overridden per tenant: `nimctl lantern tenant set-boost <tenant> title=4.0` (the default is 2.5).
- An exact-title match can be forced from the query side by putting the phrase in quotes with the `title:` operator. Support can pass that on as a workaround.
- Record the tenant and the example query in the ranking feedback sheet. The team reviews it monthly and has already raised the default once.

Never set a boost above 8; titles then swamp every other signal.
