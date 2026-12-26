# Quill: caret jumps during remote edits

When remote ops arrive for the note being edited, Quill must map the local selection through them, so that the caret stays at the same logical place. If the mapping fails, the selection is reset to the start of the note or to the start of the current block.

Known triggers:

- A remote op that replaces a whole block, such as a snapshot restore or a "paste and keep source" block being swapped in.
- A remote change of block type, paragraph to list item, on the very block that holds the caret. Fixed in 6.5.
- Browser extensions that rewrite the DOM. Grammar checkers are the usual suspects.

To separate our bug from an extension, have the person try a private window with extensions off.

If it reproduces there, capture a session trace with `?quill_trace=selection` appended to the URL and attach it to a bug.
