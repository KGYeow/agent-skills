# Flow Validation and Deployment

How to check a generated or modified flow, report honestly how far it has been checked, and guide
the developer through import, configuration, testing and activation. Read with
`flow-definition-generation.md` and `flow-packaging-and-solutions.md`.

## 1. Validation levels and what you may claim

Report the **highest level actually achieved** and say which levels were not reached. A higher level
never follows automatically from a lower one: valid JSON does not prove Power Automate will accept
or run the flow.

| Level | Name | Evidence required | What you may say | What you may not say |
|---|---|---|---|---|
| 1 | JSON validation | A parser accepted the file; no duplicate keys; UTF-8 without BOM | "The JSON is syntactically valid." | "The flow is valid." |
| 2 | Static workflow validation | Structure and cross-references inspected (section 3) | "Triggers, `runAfter`, variables and action references are consistent." | "The expressions are correct." |
| 3 | Connector validation | Each connector operation checked against a baseline export or the connector reference (section 4) | "Operation IDs and parameter keys match the reference / the export." | "The connector call will succeed." |
| 4 | Package validation | Package structure compared with a baseline export or documented layout (section 5) | "The package has the same structure as the baseline." | "The package is import-ready." |
| 5 | Platform validation | Power Automate accepted the import / API call, the flow opens, connections bound, flow turned on | "The platform accepted the flow." | "The flow works." |
| 6 | Runtime validation | The flow ran with test data and results were checked | "The tested scenarios behaved as expected." | "It handles every case." |

Rules
- Only a person or an authorised tool acting on the real environment can reach levels 5 and 6. The assistant must not claim them unless the developer reports the outcome.
- State unverified items explicitly (Observed or Proposed content, dynamic connector schemas, environment-specific settings).
- "Draft", "unverified" and "reference-checked" are acceptable honest labels. "Import-ready", "working" and "production-ready" are not, unless the corresponding evidence exists.

## 2. Level 1: JSON validation

Use tools already on the machine; do not install anything for this.

| Tool | Command |
|---|---|
| Python 3 | `python -c "import json,sys; json.load(open(sys.argv[1],encoding='utf-8-sig'))" file.json` |
| Node.js | `node -e "JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'))" file.json` |
| PowerShell | `[void](ConvertFrom-Json (Get-Content file.json -Raw))` |
| jq | `jq empty file.json` |

Check also
- Correct types (numbers not quoted, booleans not strings, arrays vs objects).
- No trailing commas, comments, smart quotes, or unescaped quotes inside expression strings.
- **No duplicate keys** in one object (many parsers silently keep the last one). `scripts/check_flow.py` detects this.
- **UTF-8 without a byte-order mark.** Windows PowerShell 5.1 `Set-Content -Encoding UTF8` and `Out-File` add a BOM, which strict parsers and some importers reject. Write files with a BOM-free writer (for example `[IO.File]::WriteAllText($path, $text, (New-Object Text.UTF8Encoding $false))`).
- Pretty-print with consistent indentation so diffs are reviewable.

## 3. Level 2: static workflow validation

### Automated aid
`scripts/check_flow.py` (Python 3, standard library only). Usage:
```
python scripts/check_flow.py <path-to-clientdata-or-definition.json>
```
Exit code 0 = no findings, 1 = findings or invalid JSON, 2 = usage or file error. It checks:
duplicate JSON keys and a leading BOM; a trigger exists; action keys unique across nesting;
`runAfter` present, naming only sibling actions, with valid statuses and no cycles;
expression references (`outputs/body/actions/result/items`) to unknown actions;
`variables('X')` for undeclared variables; `InitializeVariable` only at top level;
`Terminate` not inside `Foreach`/`Until`; `Until` has a limit.
It does **not** check: expression syntax or functions, connector operations, parameter values, trigger
details, dynamic content paths, licensing, limits, or anything about packages. It cannot prove platform
compatibility and must never be reported as doing so. If Python is unavailable, perform the same checks
by reading the file.

### Manual checklist
Trigger
- A trigger exists and matches the requirement; trigger conditions filter early; no self-retriggering (`error-handling-and-resilience.md`).

Structure
- Every action key is unique, uses underscores, and follows `naming-conventions.md`; the display name derived from it is correct.
- Every `runAfter` target is a sibling in the same container; statuses valid; no cycles; first action in each container has `{}`.
- Branches (`If` / `Switch`) have all outcomes handled; `Switch` has a `default`.
- Loop bodies reference their own loop item correctly; loops are not nested without need.
- Scopes group related work; a catch scope exists with `Failed` / `TimedOut` run-after where required; a failed run is visibly failed (Terminate Failed) when the failure must not be silent.
- `Terminate` is not inside a loop; `Until` has `count` and `timeout`.

Variables and expressions
- Every variable is initialised once at top level, before use, with the correct type; names follow the convention; no writes inside parallel loops.
- Every `@` expression is syntactically plausible: balanced parentheses, single-quoted strings, escaped apostrophes, known functions, null-safe property access (`?`), explicit time zones.
- Names inside expressions match action keys and variable names exactly.
- Compose is used for constants; long expressions are split.

Configuration and security
- No hard-coded site URLs, list ids, mailboxes, tenant ids, endpoints, thresholds: they come from environment variables or parameters.
- No credentials, tokens, keys, SAS URLs or personal data anywhere in the file. Sensitive actions use secure inputs/outputs where appropriate.

Naming
- Report violations as existing -> recommended, with counts, as in `flow-export-analysis.md` section 4.

## 4. Level 3: connector validation

For **every** connector action and trigger, record in the validation report:

| Item | How to verify |
|---|---|
| Connector key and `apiId` | Consistent with a baseline export or the connector's Microsoft Learn page; same key in `connectionReferences` and `connectionName` |
| Operation ID | Exact "Operation ID" on the connector reference page (not the display name), or copied from a baseline |
| Parameters | Each key exists on the reference page; required ones present; types match (string, integer, array...) |
| Dynamic parameters / outputs | Cannot be verified statically (column fields, adaptive cards, message objects). Mark as unverified |
| Connection | A connection reference exists or will be created; auth type and owner known |
| Licensing and DLP | Premium vs standard, allowed by DLP (`performance-and-licensing.md`); marked "to verify with the tenant" |
| Limits and throttling | Relevant API limits noted (`performance-and-licensing.md`) |

Outcome per action: **Export-verified** (matches a baseline), **Reference-checked** (matches the
connector page), or **Unverified** (explain why). Never upgrade an Unverified action by wording.

## 5. Level 4: package validation

Only when a package was produced (`flow-packaging-and-solutions.md`).
- Compare the file list and directory structure with the baseline (a listing of both archives side by side).
- Confirm that only intended files differ; diff the changed files; confirm no secrets or environment values were added (environment variable current values, connection ids).
- Confirm archive entry names use forward slashes and that required root files are present.
- Confirm managed/unmanaged type, solution version and publisher are as intended.
- For solutions, run `pac solution check` where available and review its findings as extra evidence. It is not the same as import acceptance.
- If there is no baseline and the format is only Observed, the maximum honest claim is "structure resembles the documented / observed layout; unverified".

## 6. Reliability and performance review (before delivery)

Review with the existing references and record findings:
- **Retries and timeouts:** deliberate per action; no automatic retries for non-idempotent actions (`error-handling-and-resilience.md`).
- **Loops:** no unbounded `Until`; `Foreach` input size bounded; no per-item API calls where bulk or Select/Filter works; concurrency safe.
- **Data retrieval:** server-side filters, selected columns, bounded pagination, no unnecessary API calls (`performance-and-licensing.md`).
- **Duplicates and idempotency:** unique-key checks, processed flags, trigger conditions, trigger concurrency.
- **Error handling:** try/catch scopes, notification target, logging with a run link and correlation id, secure inputs/outputs.
- **Volume:** estimate runs per day and API requests per run against entitlements and connector limits; flag if near limits.

## 7. Import and configuration procedure

Pick the mechanism that matches the artifact. Say which one and why.

### A. Solution import (preferred)
1. Target a **development** environment first; confirm DLP allows the connectors and the user has the right role.
2. Portal: **Solutions > Import solution** and select the ZIP, or `pac solution import --path <zip>` (CLI authentication is the developer's). For managed deployments to test/production, use the managed package.
3. On the import screen, bind each **connection reference** to a connection owned by (or shared with) the importing user, and enter **environment variable** values. For automation, supply a deployment settings file (`flow-packaging-and-solutions.md` section 5).
4. After import: open the flow; fix any flow checker warnings; confirm connection references are bound; confirm the flow is **On** (import tries to restore the previous state and turns flows on if every connection reference has a connection).
5. Set owners/co-owners and sharing; confirm run-only users where applicable.

### B. Dataverse API creation
Follow `flow-packaging-and-solutions.md` option B. Then confirm in the portal that the flow appears in the solution, opens without errors, and has bound connections before turning it on.

### C. Legacy non-solution package
Portal: **My flows > Import > Import Package (Legacy)** > upload > for the flow choose **Create as new** or **Update** > configure each related resource > **Import**. Not available if the organisation enforces solutions by default.

### D. Definition only
There is no supported upload of a bare `definition.json`. Either use option B, or rebuild the flow in the designer using the generated design and definition as a specification, then export it to obtain a verified baseline.

## 8. Post-import checks

- All connection references bound; no "connection not configured" warnings.
- Environment variables have values (and secrets resolve).
- Referenced resources exist and match expectations (site, list, columns, tables, mailboxes, child flows).
- Trigger is configured correctly (list/folder/schedule, time zone, conditions, concurrency).
- Flow checker shows no blocking errors; ownership and sharing correct.
- Flow state: do not turn it on in production until tests pass in development.
- Capture an export of the imported flow and compare to the generated definition; differences show how the platform normalised it and make a verified baseline for later changes.

## 9. Test plan template

Provide this for every generated flow, scaled to its risk.

| Category | Cases to include |
|---|---|
| Normal path | Typical trigger, expected data, expected outputs and side effects |
| Boundary | Empty inputs, null/missing fields, one item vs many, maximum expected volume, long text, special characters, dates around midnight/time-zone changes |
| Data variety | Unexpected choices/status values, duplicates, items already processed |
| Failure | Connector error (disabled connection, wrong id), 404 item removed, throttling (429), timeout, approval never answered, invalid JSON |
| Error handling | Catch scope runs; run ends as Failed when intended; alert delivered to the right place; no secrets in alerts |
| Idempotency | Same trigger twice; resubmit; concurrent runs |
| Permissions | Run as the intended user/service account; run-only users; missing access |
| Performance | Realistic data volume; run duration; API request count; concurrency |
| Rollback | Turning the flow off; reverting to the previous solution version; cleaning up test data |

For each case record: preconditions, steps, expected result, how to verify (run history, destination data), pass/fail.
Use test data and non-production targets. Do not claim the flow works until these have been run and results reported (Level 6).

## 10. Troubleshooting import and activation

| Symptom | Likely cause | Action |
|---|---|---|
| Import blocked for a non-solution package | Solutions-by-default is on, or package/solution mismatch | Use a solution import / option B |
| Flow imports but stays off | A connection reference has no connection, or the importer cannot use it | Bind connections, share connections, turn on |
| "Connection not configured" / invalid connection | Connection missing, expired or owned by someone else | Create or re-authenticate; share |
| Missing dependency | A table, child flow, custom connector or app is not in the target | Add to the solution or import dependencies first |
| `InvalidTemplate` / expression error on save or run | Wrong function, quoting, or unknown action/variable name | Fix expression; check keys; null-safe access |
| Action fails with "operation not found" / bad request | Display name used as operation id, wrong parameter key, or dynamic schema not satisfied | Re-check against the connector page or a baseline export |
| Environment variable empty or wrong | Value not set for this environment; secret not resolving | Set current value; verify Key Vault access |
| DLP or licence error | Connector blocked or premium without licence | Involve the administrator |
| API creation succeeds but activation fails | Definition or connection issues surfaced at activation | Read the error; fix definition; update row; retry |
| Flow runs but behaves differently from design | Observed/Proposed content was wrong, dynamic paths differ | Inspect run history; compare with export; correct and re-validate |

## 11. Deployment, maintenance and troubleshooting after go-live

- Promote through environments with solutions; use deployment settings per environment; require approval for production (`flow-architecture-and-alm.md`).
- Record version, change summary, owners and rollback in the flow documentation.
- Keep the last known-good managed solution to re-import for rollback.
- Monitor failures and throttling after release (`error-handling-and-resilience.md`).
- Any later change starts from an export of the deployed flow (the verified baseline), not from the original generated file.

## 12. Validation report template

Save as `validation/Validation-Report.md`.

```markdown
# Validation Report: <Flow name>

| Item | Detail |
|---|---|
| Artifact(s) | <file names> |
| Target mechanism | <solution import / Dataverse API / legacy package / definition only> |
| Highest level reached | <1-6> |

| Level | Reached? | Evidence / method | Gaps |
|---|---|---|---|
| 1 JSON | Yes/No | <tool> | |
| 2 Static workflow | Yes/No | <script and/or manual checklist> | |
| 3 Connector | Partial | <export-verified / reference-checked / unverified per action> | <actions> |
| 4 Package | Yes/No/N-A | <baseline compared> | |
| 5 Platform | No | Not performed | Needs import by developer |
| 6 Runtime | No | Not performed | Needs test run |

## Findings
| Severity | Item | Evidence | Status |
|---|---|---|---|

## Unverified items
- <Observed / Proposed / dynamic-schema / environment-specific items, with owning action>

## Assumptions
## Next steps
```

## 13. Sources

- [Work with cloud flows using code](https://learn.microsoft.com/en-us/power-automate/manage-flows-with-code)
- [Import a solution](https://learn.microsoft.com/en-us/power-automate/import-flow-solution) and [Export and import a non-solution flow](https://learn.microsoft.com/en-us/power-automate/export-import-flow-non-solution)
- [Connection references](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference), [environment variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) and [deployment settings files](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools)
- [Power Platform CLI solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)
