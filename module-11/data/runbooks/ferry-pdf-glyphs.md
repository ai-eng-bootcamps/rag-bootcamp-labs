# Ferry: missing glyphs in PDF output

PDF rendering happens on our workers with a fixed font set, never on the replica. A character that none of the installed fonts covers is drawn as an empty box.

Coverage today: Latin, Greek, Cyrillic, Arabic, Hebrew, Devanagari, Thai, and CJK through the Noto families. Colour emoji have been covered since worker image 61. Not covered: several historic scripts, some rarer Indic scripts, and any private-use codepoints that came from an icon font.

A second cause: the note asks for a font by name, a style carried in by "paste and keep source", and the fallback chain is skipped for that block.

Check which worker image handled the job: `nimctl ferry job show <job-id>`. If it is older than 61, re-run.

For scripts we do not cover, the workaround is the client's Print > Save as PDF, which draws with the fonts installed on that machine.
