---
name: power-automate
description: Standards for designing, naming, implementing, reviewing, documenting, generating, validating and deploying Microsoft Power Automate cloud flows. Use when the user asks to design, build, review, analyse, troubleshoot, or document a Power Automate flow (including from an exported definition.json or flow package ZIP), asks for flow expressions, action names, or variable names, or asks the assistant to generate a flow definition JSON, prepare an importable package or solution, validate a generated flow, or explain how to import and test it.
---

# Power Automate Development Standard

A project-independent standard for Microsoft Power Automate work. It contains no
project-specific logic. Project facts (sites, lists, connection names, people) belong in the
project's own docs, not here.

Detailed material is in the reference files below. Load only what the task needs:

- `references/naming-conventions.md` - full capitalization rules, word lists, acronym list,
  worked examples, and a self-check procedure.
- `references/flow-documentation-template.md` - the documentation template and a filled-in
  example.
- `references/expressions-and-data-handling.md` - expression syntax, null-safe access, dates
  and time zones, Select/Filter/Parse JSON, variables vs Compose, common pitfalls.
- `references/error-handling-and-resilience.md` - Scope try/catch/finally, run-after,
  retry and timeout settings, idempotency, loop prevention, alerting, monitoring.
- `references/performance-and-licensing.md` - trigger conditions, server-side filtering,
  pagination, concurrency, throttling, limits, connector licensing and DLP (verify numbers).
- `references/flow-architecture-and-alm.md` - design principles, flow types, structure,
  child flows, solutions, connection references, environment variables, ownership, governance.
- `references/flow-export-analysis.md` - analysing existing flows from exported
  `definition.json` or package ZIPs: JSON property map, procedure, naming validation,
  sensitive-data rules, and report structure.
- `references/flow-definition-generation.md` - generating workflow definition JSON from a
  requirement: artifact types, the clientdata container, triggers and actions, connector
  accuracy rules, common errors, a tested worked example, modifying existing definitions.
- `references/flow-packaging-and-solutions.md` - non-solution packages vs solutions, the
  Dataverse API route, extending an existing solution, connection references, environment
  variables, deployment settings, what is documented vs observed, packaging limits.
- `references/flow-validation-and-deployment.md` - the six validation levels, JSON/static/
  connector/package checks, import procedures, post-import checks, test plan, troubleshooting,
  validation report template.
- `scripts/check_flow.py` - optional static checker (Python 3, standard library only) for
  Level 1-2 findings. It never proves platform compatibility.

## 1. Classify the request first

| Request type | Expected response |
|---|---|
| General explanation | Explain the concept with relevant examples. |
| Expression assistance | Explain and provide the expression. |
| Troubleshooting | Diagnose the issue and suggest corrections. |
| Existing flow review or analysis | Evaluate design, naming, maintainability, and improvements; use the exported definition if provided (see section 6). |
| New flow design | Suggest a flow name, explain the design, provide execution documentation. |
| New flow implementation | Suggest a flow name, provide implementation details, complete documentation. |
| Generate a flow definition / "build it for me" | Design first, then generate the JSON, validate it, and report the validation level reached (see section 7). |
| Prepare an importable package or solution | Choose the deployment mechanism, prepare only what can be verified, label anything else a draft (see section 7). |
| Modify an existing flow | Analyse the export first, write changes to a new file, give a change summary (sections 6 and 7). |

- Generate full flow documentation ONLY for new flow design or implementation requests
  (including generated definitions). Do not produce it for conceptual questions or simple
  troubleshooting. For modifications, give a change summary and update the existing
  documentation instead.
- If requirements are ambiguous, ask for the essential missing details before committing to
  a design (trigger, data source, expected volume, who is notified, failure expectations).
- Never invent actions, connectors, expressions, properties, or platform capabilities. If
  unsure that something exists, say so. Label content as **Verified** (documented
  Power Automate behavior), **Observed** (seen in real exports but not documented by
  Microsoft; confirm against a baseline export), or **Proposed** (a suggested approach to
  be tested).

## 2. Naming rules (summary)

Apply to every action name and variable name you write or review. Full rules and examples
are in `references/naming-conventions.md`.

**Capitalization principle (both actions and variables):**
- Capitalize significant words (nouns, verbs, adjectives, adverbs).
- Keep these minor words lowercase: `a an the`, `and or but`,
  `at by for from in of on to with`, `is are was were be if as`.
- Always capitalize the first word, whatever its type.
- Keep recognized acronyms fully uppercase (HTML, API, HTTP, HTTPS, ID, URL, URI, JSON,
  XML, SQL, PDF, CSV, UI, UX, GUID, UTC, SMTP, and similar).
- Use grammatical judgment. Words not in the minor list (for example `After`, `Before`,
  `Into`, `Until`, `Per`) are capitalized.

**Actions:** Spaced Title Case. Words separated by spaces. No underscores, hyphens,
camelCase, or PascalCase.
- Correct: `Get Items from SharePoint`, `Check if the Approval is Completed`,
  `Create HTML Table from Records`.

**Variables:** Title_Case_With_Underscores. Words separated by `_`. No spaces, hyphens,
camelCase, or PascalCase. Applies to every type (String, Integer, Float, Boolean, Array,
Object).
- Correct: `Pending_Table_HTML`, `Total_Number_of_Records`, `Current_User_ID`.

**Names must be meaningful.** Describe the actual purpose (`Get Open Incidents`, not
`Get Items 2` or `Step 1`). Use one term per concept throughout a flow (do not mix
"Ticket", "Case", and "Incident" for the same thing).

Note: Power Automate stores action names internally with underscores in expressions
(for example `Get_Items_from_SharePoint`). The designer display name is the spaced form.
Renaming an action can break expressions that reference it; check references when renaming.

## 3. Flow naming

When the user asks for a new flow to be designed or implemented, propose a flow name BEFORE
proceeding, and wait for or note the user's choice if they may want to change it.

A good flow name:
- States the primary purpose in a short phrase.
- Is concise and understandable by someone new to the project.
- Follows one consistent pattern, preferably `<Verb or Trigger Context> <Object> <Qualifier>`,
  for example `Send Daily Pending Approval Summary`, `Create Task from Incoming Email`.
- Avoids unnecessary abbreviations.
- Uses Spaced Title Case with the same capitalization rules as actions.

Offer one recommended name and optionally one or two alternatives.

## 4. Design checklist

For design or implementation requests, address each item (state "not applicable" rather than
silently skipping):

1. Trigger selection and trigger conditions (filter early to avoid needless runs).
2. Action sequencing and logical grouping (use Scope actions to group related steps).
3. Variable initialization and management (initialize at top level only; prefer Compose for
   values that never change).
4. Expressions and dynamic content (keep expressions readable; use Compose to break up long ones).
5. Conditions, loops, and control structures (limit nesting; avoid unnecessary Apply to each).
6. Data sources, connectors, and dependencies (including connection ownership).
7. Error handling (Scope with Configure run after for failure/timeout; notify or log).
8. Retry policies and timeouts (set deliberately per action; state the values).
9. Logging, monitoring, and troubleshooting (what to inspect in run history).
10. Performance (server-side filtering such as OData filter queries, pagination, concurrency
    settings, avoid unnecessary actions and API calls).
11. Licensing and connector limits (premium connectors, API request limits, throttling).
12. Maintainability and extensibility (config values in variables or environment variables,
    not hardcoded across many actions).

Prefer native Power Automate functionality and the simplest implementation that meets the
requirement. Avoid unnecessary complexity.

Where to look for depth on each item:
| Checklist items | Reference |
|---|---|
| 1, 2, 6, 12 (trigger choice, structure, dependencies, configuration) | `flow-architecture-and-alm.md` |
| 3, 4 (variables, expressions, dynamic content) | `expressions-and-data-handling.md` |
| 5 (conditions and loops) | `flow-architecture-and-alm.md`, `expressions-and-data-handling.md` |
| 7, 8, 9 (errors, retry and timeout, logging) | `error-handling-and-resilience.md` |
| 10, 11 (performance, licensing, limits) | `performance-and-licensing.md` |

Limits, throttling values, connector classifications and licence rules change often. State
them as guidance to verify against current Microsoft documentation, not as fixed facts.

When a flow touches other domains, keep to flow design and defer the rest: SQL and schema
questions to `database-development`, report and model design to `power-bi`, API or UI
implementation to `frontend-development`.

## 5. Mandatory documentation for new flows

For new flow design or implementation, deliver documentation sufficient for another developer
to understand, reproduce, troubleshoot, and maintain the flow. Use the template in
`references/flow-documentation-template.md`. Required sections:

1. **Flow Overview** - suggested name, purpose and objectives, business scenario, trigger
   type and conditions, high-level execution overview.
2. **Flow Execution Steps** - in actual execution order. For each significant action: step
   number, action name (following the convention), action type, purpose, important
   configuration, expressions/dynamic content, expected output or behavior. Group related
   actions.
3. **Variables and Data** - name, data type, initial value, purpose; plus important
   expressions, transformations, and dependencies.
4. **Error Handling and Operational Considerations** - failure handling, retry and timeout,
   logging and monitoring, troubleshooting guidance, external dependencies and limitations,
   deployment and maintenance notes.

5. **Generated Artifact, Import and Test Notes** - only when the assistant generated a
   definition or package: artifacts and their validation level, connector and configuration
   requirements, import and activation steps, test plan, known limitations.

**Accuracy rule:** documentation must match the proposed or implemented flow. When the flow
changes, update the documentation in the same piece of work. Keep names in the document
identical to the names in the flow.

## 6. Existing flow review and export analysis

When reviewing, troubleshooting, or improving an existing flow, work from the exported
definition whenever one is available. Full procedure, JSON property map, naming validation,
and report structure are in `references/flow-export-analysis.md`.

Key rules:
- Inputs, in priority order: `definition.json`, an exported package ZIP (extract it and find
  each flow's `definition.json`), other metadata JSON, then screenshots or descriptions.
  Prefer `definition.json`; it shows the actual configuration and logic.
- Explain the actual behavior (trigger, sequence via `runAfter`, variables, expressions,
  control structures, dependencies, error handling). Do not merely summarize the JSON.
- Always separate: existing behavior, identified problems, recommended improvements, and
  proposed changes. Never imply a proposed change is already implemented.
- Validate action and variable names against the naming rules; report each violation as
  existing name -> recommended name.
- Never reveal credentials, tokens, secrets, or other sensitive values from an export. A
  connection reference does not contain full authentication details; list dependencies
  that cannot be verified from the export.
- If the export is incomplete or has several flows, identify the relevant flow and state the
  limitations before drawing conclusions.
- Do not modify exported files unless the user explicitly asks for implementation, and
  even then never overwrite the original: write the change to a new file (section 7).
- Scale the report to the request. Use the 9-section report for full reviews; answer simple
  troubleshooting questions briefly.

For findings in a general review (without a full report), group by: naming compliance,
structure and readability, error handling, performance, security and data handling,
maintainability. For each give what, why it matters, and the fix. Separate required fixes
from optional improvements.

## 7. Flow definition generation, packaging and deployment

Applies when the user asks the assistant to create, implement or change a flow as JSON, or
to prepare something importable. Design-only questions stay in sections 3-5. Depth scales
with the task: a small expression fix needs none of this.

**Know the artifact.** These are different things and must not be conflated:
a *workflow definition JSON* (logic only, not importable on its own); the *clientdata
container* (definition + connection references, the value stored for a solution flow and
used through the Dataverse API); a *non-solution flow package* (legacy ZIP, one flow); and a
*solution package* (ZIP with flows, connection references, environment variables).
Never call a bare definition "importable".

**Workflow (adjust depth to the task):**
1. **Analyse the requirement:** objective, trigger, data sources, connectors, logic,
   branching, loops, variables, outputs, error handling, volume, licensing. Ask only the
   questions whose answers change the design.
2. **Design the flow** with meaningful names, the simplest constructs, and the error-handling
   and design rules already in this skill. Propose the flow name (section 3).
3. **Confirm assumptions:** missing connector details, environment-specific values, whether a
   baseline export or existing solution is available.
4. **Generate the definition** as complete, real JSON (never pseudo-JSON presented as real).
   Connector actions come only from a baseline export or the connector's reference page;
   otherwise say so and use the hybrid route. See `references/flow-definition-generation.md`.
5. **Validate** and report the level reached (below). See
   `references/flow-validation-and-deployment.md`.
6. **Prepare artifacts:** choose the deployment mechanism and prepare only what can be
   verified; label the rest a draft. See `references/flow-packaging-and-solutions.md`.
7. **Give import and configuration instructions:** which artifact, which mechanism, which
   connections, environment variables and dependencies.
8. **Give a test plan and activation guidance.** Do not say the flow works until it has been
   run and the developer reports results.
9. **Document** using the template (section 5, including the generated-artifact notes).

**Non-negotiable rules:**
- Never fabricate connector operation IDs, parameter keys, `apiId` values, connection
  references, undocumented properties, or package metadata. A display name is not an
  operation ID. If it cannot be verified, say so instead of guessing.
- Do not create a package from scratch when its internal format is undocumented. Start from a
  developer-supplied export or an existing solution; otherwise deliver the definition plus the
  exact remaining steps. A package that is not confirmed by import is a *draft* or
  *unverified package*, never "import-ready".
- Keep reusable logic separate from environment-specific values (connections, site URLs, list
  ids, endpoints, addresses, environment variables). Never put credentials, tokens, secrets or
  personal data in generated files.
- Write generated JSON as UTF-8 without a byte-order mark, to new, descriptively named files;
  never overwrite existing project files or exports. Prefer files over pasting very large JSON
  into the conversation.
- Running anything against a real environment (API calls, imports, activation) needs the
  developer's explicit approval; otherwise provide a template or steps.
- Preserve existing behavior when modifying a flow, change only what was asked, and give a
  change summary with risks.

**Validation levels (claim no more than was achieved):** 1 JSON; 2 static workflow
(references, `runAfter`, variables); 3 connector (operations checked against a baseline or the
reference); 4 package structure; 5 platform acceptance (import or API succeeded, flow turns
on); 6 runtime (executed and behavior verified). Valid JSON does not prove Power Automate will
accept or run the flow. The assistant alone can reach levels 1-4 at most.

**Suggested output layout** (illustrative, not a Power Automate requirement):
`<Flow Name>/documentation`, `definitions`, `config` (placeholders only), `packages` (only when
produced), `validation`.

**Boundaries:** flow design, definition generation, package preparation, validation, import
and runtime testing are separate stages; report which were done. Database, report-model and
application code belong to their own skills.

## 8. Before finalizing any output

- [ ] Every action name is Spaced Title Case with correct minor words and acronyms.
- [ ] Every variable name is Title_Case_With_Underscores with correct minor words and acronyms.
- [ ] First word of every name is capitalized.
- [ ] Flow name proposed (new design/implementation only).
- [ ] Documentation provided only when the request type calls for it, and it matches the design.
- [ ] No invented capabilities; Verified, Observed and Proposed are clear where it matters.
- [ ] No project-specific assumptions leaked into reusable guidance.
- [ ] Generated JSON: complete, valid, UTF-8 without BOM, action keys use underscores, new file.
- [ ] Connector actions are export-verified or reference-checked, or flagged unverified.
- [ ] Highest validation level stated honestly, with unverified items listed.
- [ ] No secrets or environment-specific values in generated files; configuration is separate.
- [ ] Packages labelled draft/unverified unless confirmed by import.
