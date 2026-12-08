# NOTICE — vendored modification

This folder is vendored from https://github.com/DietrichGebert/ponytail
(`skills/ponytail`, MIT © 2026 DietrichGebert — see `LICENSE`).

**Modification vs upstream:** the SKILL.md frontmatter gained one line,
`disable-model-invocation: true`. Upstream ponytail advertises itself for "any
coding task", which would make the host agent apply it to every prompt. DFMAX
requires optional enhancers to run **only when explicitly requested** (DFMAX
asks "Optimize code? (ponytail / no)" at the end of its coding step), so the
auto-invocation is disabled here. Everything else is verbatim upstream.

To update the vendored copy: fetch the upstream `skills/ponytail/SKILL.md`,
replace this file's copy verbatim, and re-add the single frontmatter line.
