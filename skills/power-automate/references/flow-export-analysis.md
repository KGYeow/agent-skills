# Flow Export Analysis

How to analyse an existing Power Automate flow from its exported definition. Use for
analysis, review, troubleshooting, and improvement requests about a flow that already exists.

Structural statements below describe the commonly seen export format. Treat details marked
**(verify)** as likely but dependent on export type and platform version; confirm against the
file in front of you before relying on them.

## 1. Supported inputs and priority

| Input | How to use it |
|---|---|
| `definition.json` | Primary source. Structured, shows the actual logic. Prefer it whenever available. |
| Exported package ZIP | Extract it, locate each flow's `definition.json`, then analyse that. |
| Other metadata JSON (manifests, connection maps) | Supporting evidence for connectors and package contents only. |
| Screenshots or written descriptions | Fallback when no definition exists. State clearly that conclusions are less reliable. |

If several inputs are given, trust `definition.json` over screenshots or descriptions, and
point out any contradictions.

### Typical package layout (legacy flow package export)

```
<Package>.zip
├── manifest.json                      package-level metadata
└── Microsoft.Flow/flows/
    ├── manifest.json                  flow list and metadata
    └── <flow-guid>/
        ├── definition.json            trigger, actions, connection references
        ├── apisMap.json               connector mapping
        └── connectionsMap.json        connection mapping
```

Solution exports store flows differently (workflow JSON files inside the solution package).
Locate the file that contains a `triggers` and `actions` section under a `definition`
object. Observed legacy solution ZIPs keep these under a `Workflows` folder; solutions
unpacked in the YAML source-control format keep cloud flows under `modernflows/`. A solution
flow's JSON is the same container Dataverse stores in the `clientdata` column (`properties`
with `connectionReferences` and `definition`, plus `schemaVersion`). Solutions also carry
connection reference and environment variable definitions; read them as dependencies.
For the documented-versus-observed details of each format see
`flow-packaging-and-solutions.md`.

### Multiple flows or incomplete exports

- If the package contains several flows, list them (display name and folder) and state which
  one you are analysing. Ask which one to analyse only if the request does not make it clear.
- If expected parts are missing (no `definition.json`, truncated JSON, child flows
  referenced but not included), say so first and state how it limits your conclusions.

## 2. Where things live in `definition.json`

In a legacy flow package, the file has top-level `name`, `id`, `type`, and `properties`. The
workflow logic is under `properties.definition`, with `connectionReferences` beside it:

| Need | Look at |
|---|---|
| Flow display name | `properties.displayName` |
| Other flow metadata | `properties.isManaged`, `properties.flowFailureAlertSubscribed`; a `state` field may or may not be present (verify) |
| Trigger | `definition.triggers` (usually one entry) |
| Actions | `definition.actions` (nested for Scope, Condition, Foreach, Switch, Until) |
| Parameters | `definition.parameters` (including connection parameters) |
| Outputs | `definition.outputs` |
| Connections | `properties.connectionReferences` (keys are typically `shared_<connector>`) |

Key properties to read:

| Topic | JSON property | Notes |
|---|---|---|
| Action type | `type` | For example `Scope`, `If`, `Foreach`, `Until`, `Switch`, `Compose`, `InitializeVariable`, `SetVariable`, `IncrementVariable`, `AppendToArrayVariable`, `AppendToStringVariable`, `ParseJson`, `Select`, `Query`, `Table`, `Http`, `Response`, `Terminate`, `Workflow`, `OpenApiConnection`. |
| Connector call | `inputs.host.apiId`, `inputs.host.operationId`, `inputs.host.connectionName`, `inputs.parameters` | `OpenApiConnection` is the modern connector action type. |
| Execution order | `runAfter` | Map of predecessor action name to a list of statuses: `Succeeded`, `Failed`, `Skipped`, `TimedOut`. Empty `{}` means it follows the trigger or starts a branch. |
| Retry | `inputs.retryPolicy` | `type` (none, fixed, exponential), `count`, `interval`. If absent, the platform default applies (verify default for the connector). |
| Timeout and limits | `limit.timeout`, `limit.count` | `limit` on `Until`; ISO 8601 durations such as `PT1H`. |
| Concurrency | `runtimeConfiguration.concurrency.repetitions` | On loops and some triggers. |
| Trigger conditions | `runtimeConfiguration.conditions` or `conditions` (verify) | Expressions that must be true for a run to start. |
| Recurrence | `recurrence.frequency`, `interval`, `schedule`, `timeZone` | Scheduled triggers. |
| Loop source | `foreach` (expression) | The array being iterated. |
| Branches | `actions` / `else.actions` (If), `cases` / `default` (Switch) | |
| Variables | `inputs.variables[].name/type/value` | For `InitializeVariable`. |
| Description | `description` | Optional author notes on an action. |

### Reading expressions

- Expressions begin with `@` (for example `@body('Get_Items')?['value']`) or are embedded as
  `@{...}` inside strings.
- References to actions use the internal key with underscores:
  `outputs('Action_Name')`, `body('Action_Name')`, `actions('Action_Name')`.
- Trace each reference to the action or variable it names; flag references to names that do
  not exist (broken after a rename) as findings.
- Common patterns to explain in plain language: `?[...]` null-safe access, `coalesce()`
  fallbacks, `items('Apply_to_each')` loop item, `triggerOutputs()`, `variables('Name')`,
  `length()`, `formatDateTime()`, `addHours()`, `convertTimeZone()`.

## 3. Analysis procedure

1. **Confirm scope.** Identify the flow, the input type, and any missing parts.
2. **Reconstruct structure.** Build the execution order from the trigger, using `runAfter`
   for sequencing and nesting for branches, loops, and scopes. Note parallel branches (two
   actions with the same predecessor).
3. **Explain the purpose.** State what the flow does in business terms, then how components
   interact. Do not just restate the JSON.
4. **Trace data.** Follow each variable from initialization through every modification to its
   final use. Follow action outputs to the places they are consumed.
5. **Identify business logic.** Conditions, thresholds, lookups, calculations, and
   notifications that implement the rules.
6. **Assess quality.** Look for redundant or dead actions, unnecessary variables or loops,
   deep nesting, duplicated logic, hardcoded values, missing error handling, missing
   pagination, client-side filtering that could be server-side, unbounded `Until` loops,
   and risky `runAfter` settings.
7. **Check naming.** Apply section 4.
8. **Report.** Use section 6, scaled to the request.

### Separate four things in every report

| Category | Meaning |
|---|---|
| Existing behavior | What the exported flow does today, as evidenced by the definition. |
| Problems or limitations | Defects, risks, or maintainability concerns found. |
| Recommended improvements | Suggested changes and why. |
| Proposed implementation changes | Concrete edits to make, clearly marked as not yet applied. |

Never present a recommendation as if it were already implemented. Never state a runtime
behavior as certain when it can only be inferred from the definition (for example actual
failure rates, throttling, or data volume). Label such points as inference.

## 4. Naming convention validation

Check every action and variable against `naming-conventions.md`.

- **Actions:** the export stores action keys with underscores in place of spaces. Derive the
  designer display name by replacing `_` with a space, then check Spaced Title Case, lowercase
  minor words, preserved acronyms, and a capitalized first word. (verify) Special characters
  in a display name may be altered in the key, so the key may not reproduce the display name
  exactly; say so when relevant.
- **Variables:** names are stored as written in `inputs.variables[].name`; check
  Title_Case_With_Underscores directly.
- Report each violation as existing name -> recommended name:

| Type | Existing name | Recommended name | Reason |
|---|---|---|---|
| Action | Get_Items_From_SharePoint | Get Items from SharePoint | `from` is a minor word |
| Action | Compose_3 | Build Summary HTML Table | Generic, non-descriptive name |
| Variable | pendingTableHtml | Pending_Table_HTML | camelCase; acronym `HTML` |
| Variable | Total_Number_Of_Records | Total_Number_of_Records | `of` is a minor word |

- Check the same concept uses the same term across the flow.
- If a rename is recommended, warn that expressions referencing the old action key must be
  updated.
- Report counts (for example "34 of 41 actions comply") so the scale is clear, and list
  every violation only if the list is reasonably short; otherwise list representative
  examples and offer the full list.

## 5. Sensitive and incomplete information

Exports may contain or point to sensitive or environment-specific data.

- **Never reproduce** credentials, tokens, API keys, secrets, connection strings, SAS URLs,
  passwords, or authorization headers found in the export. Refer to them by location
  ("the `Authorization` header of action X") and flag them as a security finding.
- Hardcoded email addresses, personal names, tenant or site URLs, GUIDs, and chat or channel
  IDs: describe by role ("a Teams chat ID", "a SharePoint site URL") instead of reproducing
  them, unless the user needs the exact value for the task. Avoid copying real personal data
  into reports.
- A connection reference names a connection and connector. It does not contain complete
  authentication details, and it does not prove the connection is valid, shared, or owned by
  a particular account.
- List dependencies that cannot be verified from the export alone: connection health and
  ownership, SharePoint list or column existence, Dataverse tables, AI Builder models,
  environment variables, child flows not included, tenant policies, licensing, and actual
  run history.
- Ask for extra information (run history, screenshots of failures, list schema) only when
  the analysis cannot be completed without it.

## 6. Output report

Use this structure for a full analysis. Scale depth to the request: a simple troubleshooting
question gets a short, focused answer, not the whole report. Omit sections that add nothing
and say so briefly rather than padding.

1. **Flow Overview** - name, purpose, trigger, scope of analysis, limitations of the input.
2. **Flow Architecture and Execution Sequence** - ordered description or diagram showing
   branches, loops, scopes, and parallel paths.
3. **Trigger and Action Breakdown** - trigger settings; table of actions (name, type,
   purpose, key configuration).
4. **Variables and Data Processing** - each variable (name, type, initial value, where
   changed, where used) and key data transformations.
5. **Expressions and Dependencies** - important expressions explained in plain language;
   connectors, connection references, external resources; unverifiable dependencies.
6. **Error Handling and Reliability** - scopes, `runAfter` failure paths, retry, timeout,
   concurrency, notification of failures, gaps.
7. **Naming Convention Compliance** - counts and violation table (existing -> recommended).
8. **Findings and Potential Issues** - each with severity (High / Medium / Low), evidence
   (action or variable name), impact, and whether it is confirmed or inferred.
9. **Recommended Improvements** - prioritized, each marked as a recommendation or proposed
   change, none applied.

### Do not modify the export

Treat the exported files as read-only. Do not edit `definition.json` or any export file
unless the user explicitly asks for implementation or modification. When asked for changes,
prefer describing the edit steps for the Power Automate designer, or provide a modified copy
and state clearly that it has not been imported or tested. Prefer testing changes in a copy
of the flow. Never overwrite the original export or package.

### Comparing and modifying an export

When the user asks to change an exported flow, or to compare it with a proposed version:
1. Finish the analysis above first, and state the current behavior.
2. Preserve existing behavior and metadata unless a change was requested; avoid restructuring.
3. Write the result to a new file; follow `flow-definition-generation.md` section 13 for the
   procedure (change summary, renamed-key impact, risks).
4. Compare old and new (a text diff of the two JSON files is enough) and report added,
   changed and removed actions, `runAfter` changes, expressions, variables and connections.
5. Validate with `flow-validation-and-deployment.md` and state the level reached. The export
   is also the best baseline for connector structure when generating new actions.
