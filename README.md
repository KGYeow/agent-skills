# Agent Skills

Personal, reusable skills for AI coding assistants. Each skill is a self-contained folder
under `skills/` with a `SKILL.md` file (YAML front-matter with `name` and `description`,
followed by Markdown instructions) and optional `references/` files.

The skills are plain Markdown and are not tied to one tool. They can be used with any
assistant that supports the `SKILL.md` format, or pasted into other tools as instructions.

## Skills

| Skill | Description |
|---|---|
| [power-automate](skills/power-automate/SKILL.md) | Standards for designing, naming, implementing, reviewing, and documenting Microsoft Power Automate cloud flows, including analysis of exported flow definitions, AI-assisted flow definition generation, package and solution preparation, validation levels, and import and test guidance. |
| [power-bi](skills/power-bi/SKILL.md) | Development and analysis standard for Microsoft Power BI: requirements and KPIs, Power Query, semantic modelling, DAX, report design, performance, validation, documentation, deployment, and security. |
| [frontend-development](skills/frontend-development/SKILL.md) | Technical implementation standard for frontend applications: architecture, components, UI library integration, styling, responsive implementation, state, forms, API integration, security, accessibility, performance, testing, debugging, and code review. Complements ui-ux-and-design-systems. |
| [ui-ux-and-design-systems](skills/ui-ux-and-design-systems/SKILL.md) | Design intelligence standard for UI and UX: application- and page-type aware design, component and pattern selection, design systems, tokens, theming, interaction states, responsive and accessible design, enterprise data-heavy interfaces, and usability review. Complements frontend-development. |
| [database-development](skills/database-development/SKILL.md) | Provider-independent database engineering standard: data modelling and normalization, SQL, integrity, transactions and concurrency, indexing and performance, security, migrations, data operations, backup and monitoring, ORM integration, testing, and analysis of existing databases, with coverage of SQL Server, PostgreSQL, MySQL/MariaDB, Oracle, SQLite and NoSQL options. |
| [session-handover](skills/session-handover/SKILL.md) | General session handover and continuity standard: create a handover document plus a ready-to-use next-session prompt, and resume work from a handover after verifying current state. Covers conversations, research, writing, planning, and software, database, automation and BI work, with quick, standard and comprehensive levels. |

## Using a skill

Copy or link a skill folder into the skills directory of your assistant. For Kiro on Windows,
link it into `~/.kiro/skills/` with a junction:

```powershell
New-Item -ItemType Junction -Path "$HOME\.kiro\skills\power-automate" -Target "<repo>\skills\power-automate"
```

## Adding a skill

1. Create `skills/<skill-name>/SKILL.md` (lowercase name, hyphens for spaces).
2. Start the file with front-matter containing `name` and `description`.
3. Put long reference material in `skills/<skill-name>/references/`.
4. Add a row to the table above.
