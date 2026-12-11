# Development Handover Guidelines

Additional guidance for software, database, automation, BI and other technical work. These are
optional additions to the general standard (`handover-documentation-standard.md`), not mandatory
sections. Include an area only if it applies and the next session needs it. For non-code platforms
(low-code flows, BI models, spreadsheets, infrastructure), describe the platform's own artefacts
instead of forcing a conventional code-project structure.

## 1. Evidence rule for technical claims
Technical handovers are where unchecked claims do the most harm. For each status claim, record
the evidence:

| Claim | Say |
|---|---|
| Implemented | Which files or objects, and that it was written |
| Built or compiled | The command and result, or "not built" |
| Tested | Which tests ran, with result; or "not tested" |
| Reviewed | By whom or what, and when; or "not reviewed" |
| Deployed or imported | Where, and how confirmed; or "not deployed" |
| Works on the platform | Only if someone ran it there; otherwise "unverified on the platform" |

Never write "done" for work that was only written. Distinguish what the AI verified in the session
from what the user reported.

## 2. Areas to consider

### Project overview and context
- What the system or task is, who it serves, and the goal of the current work.
- Business or technical background that explains the work.
- Requirements and acceptance criteria, labelled as stated by the user or inferred.

### Technology stack and environment
- Languages, frameworks, versions, runtimes, platforms, key libraries, tools, and the operating environment (OS, shell, package managers) when relevant to commands.
- Tools that are present and absent when it affects what the next session can run.
- Environment quirks that cost time (encoding, line endings, shell differences, tool versions).

### Architecture and structure
- High-level architecture, main components, data flow, integration points.
- Directory layout: only the parts that matter and where things live.
- Naming and structure conventions in force.

### Design decisions
- Decisions with rationale and status (user-approved, proposed). Rejected alternatives and why.
- Constraints that shape the design (compatibility, platform limits, policy).

### Coding and development conventions
- Style, naming, structure, error handling, logging, testing approach, documentation rules.
- Project-specific rules the user stated. Reference the project's own convention documents instead of copying them.

### Implementation status
- Completed items, with evidence (section 1).
- In-progress items: what is done, what is left, where work stopped.
- Not started items.
- Known issues, bugs and blockers, with reproduction notes if known.

### Testing and validation
- What tests exist, which ran, results, coverage gaps.
- Validation levels for artefacts that cannot be tested locally (for example generated flows, reports, packages): state the highest level reached and what remains to be done on the target platform.
- Manual checks done and by whom.

### Database and migrations
- Provider and version, schema areas touched, migration tool and the migration state (applied, pending), seed or reference data.
- Whether any change was applied to a live or shared database. State explicitly if none was.
- Data considerations: volumes, sensitive data, backups, rollback plan.
- Do not paste data samples that contain personal or confidential values.

### Platform-specific artefacts (low-code, BI, automation)
- The artefacts involved (flows, solutions, datasets, models, reports, pipelines), their names or identifiers, environment, and where exports or source files are stored.
- Configuration that lives in the platform and is not in files: connections, environment variables, parameters, gateways, permissions. Record names and purposes, never secrets.
- What was observed in real exports versus assumed.
- What has been imported, published or run, and what has not.

### Configuration and environment
- Configuration files and settings that matter, environment variables by name, feature flags, environment differences (local, test, production).
- Secrets: names and where they are stored only. Never values.

### Git and working tree state
- Repository location, remote, branch, latest commit (hash and message), relation to the remote (ahead, behind, equal).
- Uncommitted and untracked changes, by path, and whether they are intentional.
- Which commits belong to this body of work.
- The user's rules for committing and pushing (when to commit, which branch, how to stage). Do not commit or push unless the user asked.
- Capture this by running read-only commands (status, log, branch), not from memory. If the repository is not accessible, say so.
- Other worktrees, stashes or unpushed branches that matter.

### Important files and documentation
- Key files with a one-line purpose each.
- Specifications, design documents, ADRs, tickets, and external references (with links or ids, no secrets).

### Security and operational constraints
- Actions that need approval (changes to shared systems, deletes, deploys, permissions).
- Data handling rules, access limits, compliance constraints stated by the user.
- Destructive operations to avoid.

### Next implementation tasks
- Ordered list with the first action named, dependencies, and what "done" looks like for each.
- Mark which tasks the user has approved and which are only suggestions.

## 3. Verify-state commands
Include a short, copy-ready block of safe, read-only commands that the next session can run to check
the handover against reality (repository status and log, file listing, test or build commands that do
not change state). State the expected result so discrepancies are obvious. Do not include commands
that modify data, push, deploy or delete.

## 4. Instructions for the next session (development)
Tell the next AI to:
1. Read the handover, then inspect the actual project state before changing anything.
2. Compare the real state with the handover; report differences.
3. Respect conventions, approval rules and boundaries stated in the handover.
4. Continue with the first approved pending task; do not start suggested tasks that were not approved.
5. State clearly what it verified and what remains unverified when reporting.

## 5. Common mistakes to avoid
- Listing implemented work as tested or deployed.
- Recording only what changed, not the convention that governs how to change it.
- Omitting the uncommitted state of the working tree.
- Copying code or logs instead of pointing to files and giving the relevant conclusion.
- Including connection strings, keys or tokens.
- Treating a recommended refactor as agreed scope.
- Forgetting environment quirks that caused earlier failures (encoding, shell, missing tools).
- Forcing a code-project template on a non-code platform.
