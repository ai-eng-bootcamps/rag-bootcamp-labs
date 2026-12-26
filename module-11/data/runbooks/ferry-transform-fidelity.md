# Ferry: transform fidelity on inbound content

The transform step maps source markup onto Quill's block schema. Whatever has no equivalent block is degraded, not dropped:

| Source construct | Result |
|---|---|
| Merged table cells | Cells split, content kept in the first one |
| Nested tables | Inner table flattened to text rows |
| Checkbox lists inside table cells | Plain text with `[ ]` markers |
| Coloured or highlighted text | Plain text |
| Encrypted text regions (Evernote) | Placeholder block; content is not readable by us |
| Ink and handwriting | Rendered as an image |

These are limits of the schema, not defects in the job. Before promising a fix, check whether the construct appears in this table.

For tenants migrating at scale, the migration team can supply a custom transform profile under a services engagement. Ask the account manager.

A real defect is content that vanishes with no placeholder left behind. Collect the source file and the job id.
