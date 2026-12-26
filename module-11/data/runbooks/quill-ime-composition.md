# Quill: IME composition and dropped or doubled characters

Text entry for Korean, Japanese and Chinese goes through an input method that composes characters before committing them. Quill has to hold off turning keystrokes into ops until the composition ends. When it emits ops mid-composition, the result is doubled jamo, a dropped final consonant, or a candidate window that closes by itself.

Regressions arrive with browser updates. Chromium changed composition event ordering twice in 2025.

Triage:

- Get the platform, the client build and the IME name. Microsoft IME, Google Japanese Input and the macOS built-ins behave differently.
- Reproduce in the editor playground, `/_quill/playground`, which logs composition events.
- The flag `quill.compose_guard=strict` buffers all input until `compositionend`. It makes composition feel slightly less responsive, and it can be set per principal as a stopgap.

File findings under the `ime` label.
