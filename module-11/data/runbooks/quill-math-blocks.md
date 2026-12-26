# Quill: math blocks shown as source

A math block stores LaTeX source and is typeset by a renderer loaded on demand. If the renderer fails to load, the block falls back to showing its source between dollar signs.

Why it fails:

- Mobile clients older than 6.4 do not include the renderer at all.
- The web client fetches it as a separate chunk from the CDN. Strict corporate proxies and some content blockers stop the request. The console shows `quill-math chunk failed`.
- Low-memory handsets unload the renderer under pressure. Blocks revert to source until the note is reopened.

Check the client build first. For proxies, the tenant's IT has to allow the CDN host named in the network requirements page.

Macros outside the supported set render as red source text inside an otherwise typeset block. That is a different issue, and the macro list is in the editor documentation.
