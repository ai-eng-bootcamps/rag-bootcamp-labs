# Quill: paste sanitizer strips formatting

Pasted HTML is run through a sanitizer that maps it onto Quill's block schema. Anything with no counterpart in the schema is dropped: inline colours and fonts, merged table cells, text boxes, tracked changes, footnotes. Nested tables are flattened.

That is deliberate, since the schema is what keeps notes portable between clients. But the result can look like data loss to someone pasting from a word processor or a spreadsheet.

What survives: headings, bold, italic, links, lists, simple tables, code and images.

Options to pass on:

- "Paste and keep source" (Ctrl+Shift+Alt+V on desktop) embeds the original fragment as a read-only block. It renders faithfully and cannot be edited.
- For spreadsheets, pasting as an image or attaching the file is often what people want.

If a construct that should survive is being dropped, capture the clipboard HTML with the playground's paste inspector and open a bug.
