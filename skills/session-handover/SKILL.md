---
name: session-handover
description: General-purpose session handover and continuity standard - create a handover document and a ready-to-use next-session prompt so work can continue in a new AI conversation without repeating earlier discussion, decisions or analysis, and resume work from an existing handover after verifying its current state. Works for any task type (conversations, learning, research, writing, planning, business analysis, software, database, automation and BI work, long-running projects). Use when the user asks to prepare, create, update or summarise a handover, continue a discussion in a new chat, generate a continuation prompt, preserve project context, or asks to continue, resume or pick up from a previous session or handover document.
---
# Session Handover Standard
A project-independent, assistant-neutral standard for moving work between AI sessions.
It contains no organisation branding, business rules or project-specific facts. Those come
from the task itself and the user.

Primary principle: capture what the next AI needs to know, then give the user a ready-to-use
prompt that tells the next AI exactly how to continue.

## Reference files (load only what the task needs)
| File | Use for |
|---|---|
| `references/handover-documentation-standard.md` | Section menus per scenario (conversation, task/project, development), detail levels, Markdown conventions, file naming and location, updating an existing handover, the next-session prompt structure, the cold-reader check |
| `references/context-prioritization-guidelines.md` | What to keep and drop, status labels (fact, requirement, decision, recommendation, assumption, open question), superseded decisions, user corrections, uncertainty, avoiding duplication, privacy and redaction |
| `references/session-resumption-workflow.md` | Reading a handover, reading supporting material, verifying current state, finding discrepancies, summarising understanding, resuming without repeating work |
| `references/development-handover-guidelines.md` | Extra guidance for software, database, automation and BI work: stack, structure, progress, conventions, configuration, Git state, testing evidence, blockers, security. Load only for technical handovers |

## 1. Core principles
1. **Context, not transcript.** Keep what is needed to continue; drop repetition and chatter.
2. **Facts stay separate from recommendations.** Never turn an AI suggestion into a user decision, or an untested change into "done", without evidence in the conversation or the environment.
3. **Adapt to the scenario.** Pick only the sections that matter. A casual discussion needs no architecture section; a code project needs more than a summary.
4. **Minimise re-explanation.** Preserve instructions, preferences, corrections, rejected options, constraints and work that must not be repeated.
5. **Recent confirmed decisions win,** but keep the reason when history explains a decision.
6. **Portable.** Plain Markdown, no dependence on one assistant's memory, format or tooling.
7. **Do not invent.** If an essential detail is unavailable, record the gap.
8. **No secrets.** Redact credentials and unnecessary personal data (section 7).
9. **Do not ask for what is already available** in the conversation or accessible files. If an essential choice cannot be inferred, ask one focused question.

## 2. Classify the request
| The user wants | Produce |
|---|---|
| A handover or "prepare for the next session" | Handover document and a separate next-session prompt (Workflow A) |
| Only a continuation prompt | The prompt only; do not create a document unless asked |
| Only a summary of the work so far | A summary in the reply; no file, no prompt unless asked |
| To update an existing handover | Update it in place, preserving still-valid content (`handover-documentation-standard.md`) |
| To continue or resume from a handover or earlier session | Workflow B |

## 3. Workflow A: create a handover
1. **Identify the actual task** and its type: conversation, task/project, or development (section 4).
2. **Choose the detail level** (section 5) from task complexity and context volume, unless the user stated one.
3. **Gather the information.** Use the conversation first. Where files, documents or an environment are available and relevant, inspect them rather than relying on memory (for example current file state, repository state, document versions). Skip inspection that is irrelevant to the task.
4. **Sort what you found** using the status labels in `context-prioritization-guidelines.md`: confirmed facts, user requirements, user-approved decisions, verified work, AI recommendations (accepted or not), assumptions, open questions.
5. **Write the handover** with only the sections that apply (`handover-documentation-standard.md`). Summarise and point to sources instead of copying large content, but say which source to read and why.
6. **Check for secrets and unnecessary personal data**; redact.
7. **Cold-reader check** (Standard and Comprehensive levels): predict the questions a reader with no context would ask, check that the handover answers them, and fix the gaps (`handover-documentation-standard.md` section 11). Skip for Quick handovers unless the user asks.
8. **Save or present it.** Save only where a sensible location exists or the user asks. Check for an existing handover first; do not overwrite one without preserving its relevant history.
9. **Generate the next-session prompt** (section 6), specific to this task.
10. **Present the result:** the saved location (or the document), the complete prompt in a separate block, and one or two sentences on how to use them. Never report "handover created" without showing the prompt.
11. **State what was not verified** and any gaps.

## 4. Scenario recognition
| Scenario | Typical content | Do not include |
|---|---|---|
| **General conversation** (discussion, learning, brainstorming) | Topic, objective, key questions, explanations and conclusions worth keeping, user preferences, unresolved questions, suggested continuation | Implementation or repository detail |
| **Task or project** (research, writing, planning, analysis, personal or business work) | Overview, objectives, scope and requirements, constraints, findings, decisions with rationale, progress, pending items, risks, references, next steps | Technical sections that do not apply |
| **Development** (software, database, automation, BI, technical investigation) | The task/project content plus stack, structure, conventions, status, configuration, Git state, testing evidence, blockers, security | Sections with nothing to say |

A task can mix scenarios; combine the relevant parts. Do not assume a task is technical because it
was discussed with a technical assistant. Use `development-handover-guidelines.md` only for
technical work.

## 5. Detail levels
| Level | Use for | Capture |
|---|---|---|
| **Quick** | Short conversations, simple tasks, little context | Objective, essential background, key conclusions or decisions, current status, next action |
| **Standard** | Ongoing discussions, research, documentation, medium tasks | Add requirements, constraints, rationale, progress, open questions, references |
| **Comprehensive** | Complex, long-running or multi-session work | Add full background, history of decisions and rejected approaches, detailed state, environment, risks, verification evidence |

Default to the smallest level that prevents context loss. Do not make every handover comprehensive.
The user can request a level explicitly.

## 6. Mandatory next-session prompt
Every created handover comes with a separate, ready-to-copy prompt, presented in its own code
block outside the document. It is specific to the task, written in the user's conversation language
unless told otherwise, and concise: it points to the handover rather than duplicating it.

It normally contains:
- **Continuation context:** this is an existing task being continued in a new session.
- **Handover reference:** path or attachment, plus any supporting documents that must be read, and an instruction to read them before acting.
- **Objective:** what the user is trying to achieve.
- **Carried-forward instructions:** requirements, preferences, constraints, decisions, and rejected approaches that matter.
- **Current status:** done, not done, blocked.
- **Initial actions:** matched to the scenario (continue the discussion; review documents; verify research; inspect files; check implementation status; identify the next pending task). A conversation prompt says to continue the discussion; a development prompt says to inspect the project and verify the state before changing anything.
- **Continuation rules:** do not repeat completed work; do not override confirmed decisions; do not treat recommendations as accepted; verify uncertain or outdated information; respect existing files and structures; do not invent missing information; ask before significant changes that need approval.
- **Expected outcome:** what the next session should produce or how it should proceed.

Structure and a worked skeleton: `handover-documentation-standard.md`.
If the user asks only for the prompt, give only the prompt.

## 7. Factuality and privacy rules
- Label content by status (`context-prioritization-guidelines.md`). Claim "completed", "tested", "deployed", "reviewed" or "verified" only when evidence exists; otherwise say what is unverified.
- Never include passwords, tokens, API keys, client secrets, private keys, connection strings with credentials or similar. Write a placeholder such as `[REDACTED - obtain from the secrets store]` and say where the user should get it by an authorised method.
- Include personal or business details only when needed to continue. Do not copy confidential material into a new document just because it appeared in the conversation.
- Do not call a handover safe to share publicly unless it was actually reviewed for that.

## 8. Workflow B: resume from a handover
1. Locate and read the handover in full (or use the supplied context if none exists).
2. Read the supporting documents it names that are relevant to the next step.
3. Extract objective, current state, decisions, constraints, preferences, pending work, open questions, blockers.
4. Verify the current state where it matters (environment, files, latest information) and compare with the handover; note discrepancies and outdated items.
5. Tell the user, briefly, what you understood, what you verified, any discrepancies, and what you will do first.
6. Continue from the right point without repeating completed work. Ask only for essential missing information.

Details and how much verification to do per scenario: `session-resumption-workflow.md`. A handover is
a claim about the past, not proof of the present; the current state wins.

## 9. Quick checklist
- Detail level and sections fit the task; nothing irrelevant added.
- Decisions, recommendations, assumptions and open questions are labelled and not mixed.
- Corrections, rejected approaches and superseded decisions are preserved.
- Completion claims are backed by evidence; gaps are stated.
- No secrets or unnecessary personal data.
- For Standard and Comprehensive handovers, the cold-reader check found no unanswered essential question.
- Sources are referenced with the reason to read them.
- The next-session prompt is present, separate, task-specific and tells the next AI what to read, verify and do first.
