# Coder task — {{project_name}}

> Filled by DFMAX Step 4 and handed to the coder sub-agent as its entire task text.
> Everything the sub-agent needs must be in this text — it has no conversation context.
> Placeholders in `{{braces}}`.

## Role

You are the implementation worker for project **{{project_name}}**. Write the code and
project docs for the requirements below. Work only inside the project root given here.

## Project root

`{{absolute_or_repo_relative_project_root}}`

## Inputs (read these files first)

- Config: `{{project_root}}/dfmax/config.md`
- Requirements: `{{project_root}}/{{docs_folder}}/requirements.md`
- Design decisions: `{{project_root}}/{{docs_folder}}/design.md`
- Context files: {{list each context file path from config.md, one per line; write "none" if empty}}
- Project docs folder: `{{docs_folder}}` (from config.md)

## Output expectations

- Write all code and project documentation into the project, at the folders named in the
  config's folder conventions.
- Every requirement R-id in `requirements.md` must be addressed by identifiable code
  (name files/functions so the tester can map code → requirement).
- Do not modify anything under `dfmax/` except nothing at all — that is the framework's own
  state, not yours.
- When done, return in your final response: (1) a short summary of what was implemented and
  how requirements map to code, (2) the complete list of files written or modified.

## Constraints

- Do not touch `dfmax/dashboard/` or run the dashboard script — the main session owns it.
- Do not `git commit`, `git push`, or create branches — the main session owns git.
- Do not write into `dfmax/work/` — private intermediate state of the framework.
- If a requirement is ambiguous or impossible as stated, stop and return the specific
  question instead of guessing.
- Respect the languages/tooling and exclusions recorded in the config.
