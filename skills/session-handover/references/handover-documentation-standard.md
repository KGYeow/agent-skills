# Handover Documentation Standard

How to structure, size, name, store and update a handover, and how to build the next-session
prompt. Section lists are menus, not mandatory templates: include a section only if it carries
information the next session needs. Status labels are defined in `context-prioritization-guidelines.md`.

## 1. Choosing the structure

| Scenario | Start from |
|---|---|
| General conversation | Section 2 |
| Task or project (research, writing, planning, analysis, business or personal work) | Section 3 |
| Software, database, automation, BI or other technical work | Section 3 plus section 4 and `development-handover-guidelines.md` |

Rename, merge or drop sections to fit. A research handover may replace "Progress" with "Research
questions, sources and findings". A writing handover may replace it with "Document status by
section". A planning handover may add "Options considered".

## 2. General conversation menu
- Topic and objective
- Background and why the user is asking
- Key questions discussed
- Important explanations and findings (the conclusions, not the full explanations)
- Conclusions reached
- User preferences and requirements (tone, depth, language, constraints)
- Decisions and recommendations (labelled)
- Unresolved questions
- Suggested continuation

Keep it short. Preserve what shaped the conclusions; omit the back-and-forth.

## 3. Task and project menu
- Task or project overview
- Objectives and expected outcomes
- Background and context
- Scope and requirements (in scope, out of scope)
- User preferences and constraints
- Research and findings (with source references)
- Decisions and rationale (including rejected options)
- Current progress
- Completed items (with evidence where claimed)
- Pending items
- Open questions and risks
- Important references and files (location and why each matters)
- Next steps (ordered, with the first action named)
- Instructions for the next session

## 4. Development additions
Add only what applies: technology stack and environment, architecture and structure, design
decisions, conventions, implementation status, known issues, testing and validation status, data and
migration status, configuration, repository state, security constraints. Details and evidence
standards: `development-handover-guidelines.md`.

## 5. Detail levels in practice

| Level | Typical length | Sections |
|---|---|---|
| Quick | Under about one page | Objective, background (2-4 lines), decisions or conclusions, status, next action |
| Standard | One to three pages | Relevant items from the menus above, each short |
| Comprehensive | As long as continuity requires, organised with a short orientation at the top | Most applicable menu items, decision history, rejected approaches, verification evidence, risks |

Choose by task complexity and context volume. When unsure, start at Standard and drop empty
sections. For comprehensive handovers, begin with a short "read this first" block (purpose,
current state in a few lines, what to do first) so the next AI can orient before reading the rest.

## 6. Markdown conventions
- Plain portable Markdown: headings, lists, tables, fenced code blocks. No assistant-specific syntax.
- A title and a short purpose line, then a created or updated date (use the actual date if known; do not guess).
- Headings in a stable order from general to specific; one idea per bullet.
- Tables for status or comparisons; bullets for lists; short paragraphs for rationale.
- Use full paths for files; say what each file is for.
- Mark each important item with its status label when the distinction matters (for example `Decision (user-approved)`, `Recommendation (not yet accepted)`, `Assumption`, `Unverified`).
- Use ASCII punctuation unless the project's own convention differs; keep encoding consistent with the surrounding files.
- Write in the language the user and the task use, unless asked otherwise.

## 7. File naming and storage
- Default name: `SESSION-HANDOVER.md`.
- Several handovers: use a meaningful or dated name, for example `SESSION-HANDOVER-YYYY-MM-DD.md` or `SESSION-HANDOVER-<topic>.md`, so earlier records are not overwritten.
- Location: follow the user's instruction, then the project's existing convention (a `docs/` folder, a notes folder, or beside the relevant documents). If none exists, choose a sensible location and state it. Do not force a folder structure.
- If a project ignores a folder in version control, say that handover files there are not committed.
- No project directory (plain conversation): present the Markdown in the reply, or create one standalone file if the environment supports it and the user wants it.
- Do not create extra folders or supporting documents unless needed.
- Do not commit or publish a handover unless the user asks.

## 8. Updating an existing handover
1. Read the existing document fully.
2. Verify the items that may have changed (see `session-resumption-workflow.md`).
3. Keep still-valid content. Update changed status. Move completed items to a completed list. Remove or mark superseded items and keep a one-line reason when the history explains a current decision.
4. Add new decisions, findings, corrections and next steps.
5. Preserve rejected approaches and constraints that still apply.
6. Update the date and, for long-running work, a brief change note ("what changed since the last handover").
7. If unsure whether content is still valid, mark it `Unverified` rather than deleting it or presenting it as current.
8. Do not replace the file wholesale unless the user asks or the old content is clearly obsolete. Offer a dated copy when the old version has historical value.

## 9. Next-session prompt
A separate block, outside the handover file. It tells the next AI what to read, what matters, and
what to do first. It is concise; the document carries the detail.

Components (adapt, omit what does not apply):
1. Continuation context (one sentence).
2. Handover reference: path or attachment, plus other documents to read, and the instruction to read them before acting.
3. Objective.
4. Instructions to carry forward: requirements, preferences, constraints, decisions, rejected approaches.
5. Current status: done, not done, blocked.
6. Initial actions, scenario-specific.
7. Continuation rules.
8. Expected outcome.

Scenario-specific initial actions:

| Scenario | Initial actions |
|---|---|
| Conversation | Read the handover, restate the topic and conclusions in a few lines, continue with the open question |
| Research | Read the handover and sources; check whether findings are still current; continue with the next question; keep evidence and opinion separate |
| Writing or documentation | Read the handover and current draft; follow the stated conventions; continue with the next unwritten section; do not rewrite finished sections without cause |
| Planning or business | Review decisions and open options; confirm assumptions that affect the plan; continue with the next decision |
| Development | Read the handover; inspect the actual project state; compare with the handover; report differences; then continue with the next task without redoing completed work |

Skeleton (adapt wording and length; fill with real content, never leave placeholders):

````text
I am continuing an existing task in a new session.

Read first: <path to handover> (and <other documents, with why>).

Objective: <one or two sentences>.

Carry forward:
- <requirement, preference, constraint or decision that matters>
- <rejected approach and why, if relevant>

Status: <done>; <not done>; <blocked by>.

Start by: <scenario-appropriate first actions>.

Rules: do not repeat completed work; do not override confirmed decisions; treat the AI
recommendations in the handover as not accepted unless marked accepted; verify anything marked
unverified or likely outdated; do not invent missing information; ask before changes that need my
approval.

Expected outcome: <what this session should produce>.
````

Make the prompt specific. A prompt that could be pasted into any task unchanged is too generic.
Provide the prompt in the user's language. Use real paths. If the handover is attached rather than
saved, say "the attached handover".

## 10. Presenting the result
Show, in this order:
1. Where the handover was saved, or the handover content if no file was created.
2. The complete next-session prompt in its own code block.
3. One or two sentences: start a new session, paste the prompt, make sure the handover and listed documents are accessible to it.
4. Gaps, unverified items and redactions, briefly.

## 11. Cold-reader check
A handover is written by someone who knows everything about the task and read by someone who knows
nothing. The check finds what only the author can fill in.

1. **Predict 5-10 questions** a capable reader with no context would need answered before acting,
   for example: What is the goal? What is finished and how do I know? What must I not change? What was
   decided and what is only a suggestion? Where are the files? What do I do first? What is blocked?
2. **Answer each question from the handover alone,** ignoring everything you know from the session.
   Mark each as answered, partly answered or missing.
3. **Look for ambiguity, contradictions and hidden assumptions:** terms used before they are
   defined, "the file" or "the issue" without saying which, decisions stated in two different ways,
   status words ("done", "working") without evidence.
4. **Fix the gaps in the handover,** not in the reply, and keep the fix short.

Ways to run it:
- **Without a separate agent (works in any assistant):** do steps 1-3 yourself, deliberately reading
  only the handover text; or ask the user to paste the handover and the questions into a new chat and
  report what the new session could not answer.
- **With an isolated agent or fresh session available:** give it only the handover and the
  questions, then compare its answers with the truth. A fresh context gives a more honest result than
  self-review.

Record nothing about the check in the handover itself unless a gap could not be fixed; then list it
under open questions.
