# Quill: spellcheck uses the wrong dictionary

Quill does not ship a spellchecker. It marks blocks with a `lang` attribute and leaves checking to the platform: the OS on macOS, iOS and Android, the browser on the web, Hunspell dictionaries in the Windows and Linux desktop clients.

The `lang` of a new block is copied from the block above it. The first block of a note takes the client's UI locale. A note started under an English UI and then written in German therefore has `lang=en` on every block, and the checker underlines nearly every word.

Fixes:

- Per note: the note menu, "Text language", sets `lang` on all blocks.
- By default: Settings > Editor > "Writing languages". With several selected, Quill detects the language per block.
- On Windows and Linux, the dictionary has to be downloaded once from that same settings page.

Checking happens on the device. No text is sent anywhere for it.
