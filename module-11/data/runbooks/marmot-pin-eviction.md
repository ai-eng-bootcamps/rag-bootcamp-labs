# Marmot: unpinned notebooks evicted from the den

Marmot keeps full note bodies only for pinned notebooks and for anything opened in the last 30 days. Everything else is stored as stubs, title and metadata only, and the body is fetched on demand. When the OS signals storage pressure, Marmot evicts more aggressively and can drop bodies that were opened as recently as yesterday.

So a principal with a nearly full handset can open the app with no connectivity and find stubs where they expected notes. Nothing is lost; the bodies are on the server.

Advice to pass on: pin the notebooks that matter (long-press the notebook, then "Keep on this device"). Pinned bodies are never evicted, and the client warns rather than evicts when pinned content alone exceeds the space available.

To see what a replica holds, run `nimctl marmot den stat <replica-id>` and compare `bodies` with `stubs`.
