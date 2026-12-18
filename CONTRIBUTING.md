# Contributing

Rules for adding and changing skills in this repository.

## Skill files
- Each skill is `skills/<name>/SKILL.md`, with optional `references/`, `scripts/` and `evals/`.
- Frontmatter has only `name` (same as the folder) and `description`. The description says when to
  use the skill and, if another skill overlaps, when not to.
- Keep `SKILL.md` under 500 lines. Put detail in `references/` and say when to load each file.
- Write project-independent, tool-neutral guidance. No company or client details.
- UTF-8 without BOM, ASCII prose.
- Label advice with the skill's existing strength labels. Never claim something was tested when it
  was not.

## Principle and tool skills
- Principle skills (`ui-ux-and-design-systems`, `database-development`, `session-handover`) stay
  framework- and tool-independent.
- Tool skills (`power-bi`, `power-automate`) name their tool.
- `frontend-development` stays framework-neutral, with stack details in `references/<stack>.md`.

## Where new knowledge goes
- Only for one project: that project's own rules, not this repo.
- Needed on most uses: `SKILL.md`.
- Needed for some tasks: a reference file.
- A separate recurring job that no skill covers: a new skill. Add a row to `README.md`.

Add something only if the agent gets it wrong without it. Each topic has one owning skill; other
skills point to it.

## Testing a change
Run 2-3 realistic tasks in a fresh session with the old and new version, and keep the change only if
results improve. For a new skill or a changed description, also check a few requests that should and
should not trigger it.

## External sources
Borrow ideas, not text, unless the licence allows reuse (for example MIT or Apache 2.0). Read
external scripts before running them. Add the source repository, its licence and the skills it
informed to `SOURCES.md`.

## Installing locally
Link skills into each tool's skills folder with junctions, then `git pull` updates every tool:
```powershell
New-Item -ItemType Junction -Path "$HOME\.kiro\skills\<name>"   -Target "<repo>\skills\<name>"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\<name>" -Target "<repo>\skills\<name>"
```
Edit skills only in this repository. Remove a junction with `cmd /c rmdir "<path>"`, not
`Remove-Item -Recurse`, which can delete the repository files.
