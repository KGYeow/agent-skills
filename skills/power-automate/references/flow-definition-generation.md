# Flow Definition Generation

How to turn a requirement into a Power Automate workflow definition (JSON) without inventing
anything the platform will reject. Read this when asked to create, implement or modify a flow
as JSON. Packaging is in `flow-packaging-and-solutions.md`; checking and deployment are in
`flow-validation-and-deployment.md`. Design rules stay in `SKILL.md`, `flow-architecture-and-alm.md`,
`error-handling-and-resilience.md` and `naming-conventions.md`.

## 0. Evidence labels (use them in every generated artifact and report)

| Label | Meaning |
|---|---|
| **Verified** | Stated in current Microsoft documentation (sources in section 14). |
| **Observed** | Seen in real exported flows or packages but not documented by Microsoft. Confirm against a baseline export before relying on it. |
| **Proposed** | A reasoned suggestion that has not been checked against documentation or an export. |

Never present Observed or Proposed content as Verified. If a property, operation or parameter
fits none of these, do not write it.

## 1. Know which artifact you are producing

These are different things. Do not call one by another's name or assume they are interchangeable.

| # | Artifact | What it contains | Can it be imported by itself? |
|---|---|---|---|
| 1 | **Workflow definition JSON** | `$schema`, `contentVersion`, `parameters`, `triggers`, `actions`, `outputs` | No. It is only the logic. |
| 2 | **Connection references block** | Map of connector key -> connection or connection reference to use | No. Part of artifact 3. |
| 3 | **clientdata JSON** | `{ "properties": { "connectionReferences": {...}, "definition": {...} }, "schemaVersion": "1.0.0.0" }` | Not through the portal. It is the value of the `clientdata` column of a Dataverse `workflow` row, so it is used through the Dataverse API (**Verified**). |
| 4 | **Connector action configuration** | `inputs.host` (`apiId`, `connectionName`, `operationId`) and `inputs.parameters` inside one action | No. Specific to each operation. |
| 5 | **Environment-specific configuration** | Environment variable values, connection bindings, site URLs, list identifiers, endpoints, owners | No. Supplied per environment at or after import. |
| 6 | **Non-solution flow package (.zip)** | Legacy package of one flow | Yes, through the legacy import only. See `flow-packaging-and-solutions.md`. |
| 7 | **Solution package (.zip)** | Solution metadata plus flows, connection references, environment variables | Yes, through solution import. See `flow-packaging-and-solutions.md`. |

Rule: a hand-written `definition.json` is artifact 1. Say so. Do not call it "importable".

## 2. Generation procedure

1. **Settle the design first** (SKILL.md sections 1, 3, 4): trigger, data sources, connectors, logic, error handling, volume, licensing. Ask only questions whose answers change the design (for example: which trigger, which list or table, what counts as failure, who is notified).
2. **Pick the simplest constructs** that meet the requirement (section 3). Prefer Select/Filter array over loops; prefer one connector action over several.
3. **Find a baseline** (section 8). An exported flow using the same connector and operation is the best source of truth.
4. **Name everything** using `naming-conventions.md`: display names in Spaced Title Case; JSON keys derived from them (section 5); variables in Title_Case_With_Underscores.
5. **Write the JSON** in the clientdata container (section 4). Complete JSON only; never pseudo-JSON, ellipses or "..." placeholders presented as real.
6. **Keep configuration out of logic** (section 10): connection references, environment variables, parameters.
7. **Validate** (`flow-validation-and-deployment.md`), then record what level was reached.
8. **List every Observed, Proposed or unverifiable item** next to the artifact, with the action that owns it.

If a required connector operation cannot be verified (section 8), do not guess. Produce the verified parts, mark the unresolved action, and tell the developer to add that single action in the designer, export the flow, and give you the export so you can continue from a real baseline.

## 3. Requirement -> construct

| Requirement | Construct |
|---|---|
| User presses a button | Trigger `type: Request`, `kind: Button` (**Verified**) |
| Called by URL / another system | Trigger `type: Request`, `kind: Http` (**Observed**; the HTTP request trigger is premium and must be secured) |
| Runs on a schedule | Trigger `type: Recurrence` (frequency, interval, time zone; **Verified** in the definition language reference) |
| Reacts to an item/file/email/row event | Connector trigger (**Observed** shapes; copy from a baseline, do not invent) |
| Do something to each item | `Foreach`; use `Select` or `Query` (Filter array) instead when only reshaping or filtering |
| If/else, several discrete values | `If`; `Switch` |
| Repeat until ready | `Until` with both `limit.count` and `limit.timeout` |
| Group steps / error handling | `Scope` + `runAfter` statuses (try / catch) |
| Stop and mark the run failed | `Terminate` with `runStatus: Failed` (not allowed inside `Foreach` or `Until`; **Verified**) |
| Hold a constant or intermediate value | `Compose` |
| Hold a changing value | `InitializeVariable` (top level only) + `SetVariable` / `IncrementVariable` / `AppendTo...Variable` |
| Read JSON text | `ParseJson` with a tolerant schema |
| Return a result to the caller | `Response` (request-triggered flows) |
| Call a service without a connector | `Http` action (premium) |

## 4. Verified skeleton (Microsoft's documented example)

This is the structure Microsoft documents for creating a cloud flow through the Dataverse API.
Everything shown is **Verified**.

```json
{
  "properties": {
    "connectionReferences": {
      "shared_commondataserviceforapps": {
        "runtimeSource": "embedded",
        "connection": {},
        "api": { "name": "shared_commondataserviceforapps" }
      }
    },
    "definition": {
      "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
      "contentVersion": "1.0.0.0",
      "parameters": {
        "$connections": { "defaultValue": {}, "type": "Object" },
        "$authentication": { "defaultValue": {}, "type": "SecureObject" }
      },
      "triggers": {
        "manual": {
          "metadata": {},
          "type": "Request",
          "kind": "Button",
          "inputs": { "schema": { "type": "object", "properties": {}, "required": [] } }
        }
      },
      "actions": {
        "List_rows": {
          "runAfter": {},
          "metadata": {},
          "type": "OpenApiConnection",
          "inputs": {
            "host": {
              "apiId": "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps",
              "connectionName": "shared_commondataserviceforapps",
              "operationId": "ListRecords"
            },
            "parameters": { "entityName": "accounts", "$select": "name", "$top": 1 },
            "authentication": "@parameters('$authentication')"
          }
        }
      }
    }
  },
  "schemaVersion": "1.0.0.0"
}
```

Reading it:
- `connectionReferences` keys match the connector key used in each action's `host.connectionName`.
- `parameters.$connections` and `$authentication` are standard boilerplate; connector actions pass `"authentication": "@parameters('$authentication')"`.
- `runAfter: {}` marks the first action after the trigger.
- Flows created through the API start in the **Draft (Off)** state and must be turned on after connections are bound.
- A second documented variant of a connection reference binds to a solution connection reference by logical name: `"connection": { "connectionReferenceLogicalName": "<logical name of an existing connection reference>" }`. Use only a logical name that exists in the target solution or environment; never invent one.

## 5. Keys, names and identifiers

- **Action keys** in JSON use underscores where the designer shows spaces: display name `Get Items from SharePoint` -> key `Get_Items_from_SharePoint` (**Observed**). Expressions refer to the key (`body('Get_Items_from_SharePoint')`). A key containing spaces, or an expression using the spaced name, is a defect.
- Keys must be unique across the whole flow, including nested actions (`scripts/check_flow.py` checks this; see `flow-validation-and-deployment.md`).
- Avoid special characters in names. The designer may alter them in the key (**Observed**), which breaks references.
- Keep one term per concept; names describe purpose (`Get Open Incidents`, never `Action 2`).
- Variable names follow `Title_Case_With_Underscores`; the name appears verbatim in `variables('Name')`.
- `metadata.operationMetadataId` (a GUID) appears in designer-made flows (**Observed**) and is omitted in Microsoft's documented sample. If you add them, make each unique; if not, `"metadata": {}` is sufficient.
- Short action `description` text can explain intent; it appears in the designer as a comment.

## 6. Triggers

| Trigger | Shape | Status |
|---|---|---|
| Manual button | `"type": "Request", "kind": "Button", "inputs": { "schema": {...} }` | **Verified** |
| Recurrence | `"type": "Recurrence", "recurrence": { "frequency": "Day", "interval": 1, "timeZone": "..." }` plus optional `startTime`, `schedule` | **Verified** (definition language reference); confirm designer-specific extras against an export |
| HTTP request | `"type": "Request", "kind": "Http", "inputs": { "schema": {...}, "method": "..." }` | **Observed** |
| Connector polling or notification trigger | `"type": "OpenApiConnection"` (polling) or `"OpenApiConnectionNotification"` / `"OpenApiConnectionWebhook"` (instant) with `inputs.host`, `inputs.parameters`, often `recurrence` | **Observed**; copy from a baseline |
| Trigger conditions, concurrency, Split On | `runtimeConfiguration` / `conditions` / `splitOn` placement varies | **Observed**; copy from a baseline export of a flow that uses the setting |

Trigger design rules from `performance-and-licensing.md` still apply: filter early, prefer instant triggers where latency matters, and prevent a flow from retriggering itself.

## 7. Built-in and control actions

These shapes come from the workflow definition language reference (**Verified**) and match what
Power Automate exports use for built-in actions. Power Automate-specific extras (settings, metadata)
are **Observed**.

```json
"Initialize_Total_Count": { "runAfter": {}, "type": "InitializeVariable",
  "inputs": { "variables": [ { "name": "Total_Count", "type": "integer", "value": 0 } ] } },
"Increment_Total_Count": { "runAfter": {}, "type": "IncrementVariable",
  "inputs": { "name": "Total_Count", "value": 1 } },
"Build_Summary": { "runAfter": {}, "type": "Compose", "inputs": "@concat('Count: ', variables('Total_Count'))" },
"Check_if_Count_is_High": { "runAfter": {}, "type": "If",
  "expression": { "greater": [ "@variables('Total_Count')", 10 ] },
  "actions": { }, "else": { "actions": { } } },
"Route_by_Status": { "runAfter": {}, "type": "Switch", "expression": "@variables('Status_Text')",
  "cases": { "Case_Approved": { "case": "Approved", "actions": { } } },
  "default": { "actions": { } } },
"Process_Each_Item": { "runAfter": {}, "type": "Foreach", "foreach": "@outputs('Get_Item_List')",
  "runtimeConfiguration": { "concurrency": { "repetitions": 1 } }, "actions": { } },
"Wait_Until_Ready": { "runAfter": {}, "type": "Until", "expression": "@equals(variables('Is_Ready'), true)",
  "limit": { "count": 20, "timeout": "PT1H" }, "actions": { } },
"Try_Process_Request": { "runAfter": {}, "type": "Scope", "actions": { } },
"Stop_with_Failure_Status": { "runAfter": {}, "type": "Terminate",
  "inputs": { "runStatus": "Failed", "runError": { "code": "ProcessFailed", "message": "Processing failed." } } }
```

(Fragments only; each needs valid `runAfter` and real content before use. The worked example in section 11 is a complete flow.)

Rules:
- `InitializeVariable` is top level only. `variables[].type` is lowercase: `string`, `integer`, `float`, `boolean`, `array`, `object`.
- `Terminate` cannot be placed inside `Foreach` or `Until` (**Verified**). Handle per-item failures by recording and continuing, then terminate after the loop.
- `Until` must define a limit; set both `count` and `timeout`.
- `If.expression` is an expression object (`and`, `or`, `not`, `equals`, `greater`, `less`, `contains`...) with arguments that may be `@...` expressions.
- Loop bodies reference the current item with `items('<Loop Key>')`; the loop key must exist.
- In a `Foreach`, do not write variables while concurrency is above 1.
- Use `runtimeConfiguration.concurrency.repetitions` for loop concurrency (**Observed** placement; matches `flow-export-analysis.md`).

### `runAfter`

- Map of predecessor key -> list of statuses from `Succeeded`, `Failed`, `Skipped`, `TimedOut`. `{}` means "first in this container".
- `runAfter` is local: it may only name actions in the **same container** (same scope, same branch, same loop body). To use a value from elsewhere, read it with an expression (`outputs('Key')`), not `runAfter`.
- Parallel branches share a predecessor. A join lists several predecessors.
- The graph must have no cycles.
- Catch scopes use `[ "Failed", "TimedOut" ]` on the try scope (see `error-handling-and-resilience.md`).

## 8. Connector actions: the accuracy rule

**Display names are not operation identifiers.** Examples from Microsoft's SharePoint connector reference (**Verified**):

| Display name | Operation ID |
|---|---|
| Get items | `GetItems` |
| Get item | `GetItem` |
| Get lists | `GetTables` |
| Get list views | `GetTableViews` |

The same applies to parameters: the reference lists each parameter's display name and its **Key** (for example `Site Address` -> `dataset`, `List Name` -> `table`, `Filter Query` -> `$filter`, `Order By` -> `$orderby`, `Top Count` -> `$top`).

### How to obtain a connector action, in order of preference

1. **A baseline export** that already contains the same connector and operation: copy its `host`, `parameters` structure and `runtimeConfiguration`; change only values. (Best.)
2. **The connector's reference page** on Microsoft Learn (`learn.microsoft.com/connectors/<connector>/`): take the **Operation ID**, each parameter **Key**, which are required and their types. Treat the result as reference-checked, not export-verified.
3. **Neither available, or the operation has dynamic schema** (SharePoint columns on Create/Update item, Teams adaptive cards, Dataverse columns, Outlook message objects, Approvals, child flows, AI actions): **do not invent**. State the limitation and use the hybrid route above.

### Connector action shape

```json
"Get_Open_Requests": {
  "runAfter": {},
  "type": "OpenApiConnection",
  "inputs": {
    "host": {
      "apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
      "connectionName": "shared_sharepointonline",
      "operationId": "GetItems"
    },
    "parameters": {
      "dataset": "<SharePoint site address: environment variable or connection setting>",
      "table": "<list name or id: environment variable>",
      "$filter": "Status eq 'Open'",
      "$top": 100
    },
    "authentication": "@parameters('$authentication')"
  }
}
```

This is an action fragment, not a complete definition. Replace each `<...>` placeholder with an
environment-variable reference or a real value before use; never leave placeholders in a delivered file.

Evidence for each part:

| Part | Status |
|---|---|
| `type: OpenApiConnection`, `host.apiId/connectionName/operationId`, `parameters`, `authentication` shape | **Verified** (Microsoft's Dataverse example) |
| `operationId: GetItems`; parameter keys `dataset`, `table`, `$filter`, `$top` | **Verified** (SharePoint connector reference) |
| `apiId` ending `shared_sharepointonline` | **Verified** as a connector ID in Microsoft's deployment-settings example; the `/providers/Microsoft.PowerApps/apis/shared_<name>` pattern is **Observed** for other connectors, so check each connector's key in an export or the connector page |
| Output shape: "dynamic" per the reference | Confirm the property names from a test run (`body('Get_Open_Requests')?['value']` is the usual list path, **Observed**) |
| Pagination / secure data settings in `runtimeConfiguration` | **Observed**; copy from a baseline |

Mark any connector action whose operation is not export-verified: "Reference-checked only; confirm after import."

`ApiConnection` with `$connections['...']['connectionId']` is the older Azure Logic Apps style. Modern Power Automate flows use `OpenApiConnection`. Do not mix them in one flow.

## 9. Expressions in JSON

- An expression is a JSON string starting with `@`. Embedded values use `@{...}` inside text. A literal leading `@` is written `@@`.
- JSON strings use double quotes, expression strings use single quotes: `"@concat('Count: ', variables('Total_Count'))"`. A single quote inside an expression string is doubled (`'it''s'`). Escape double quotes and backslashes in the JSON itself.
- Use only functions that exist. If unsure, check `expressions-and-data-handling.md` and Microsoft's expression function reference, and label the expression **Proposed**.
- Be null-safe (`?[...]`, `coalesce`), explicit about time zones, and prefer a Compose per intermediate value so run history shows each step.
- Every action key, loop key and variable name used inside an expression must exist exactly as written.
- Do not put literal secrets, tokens or passwords in expressions or parameters.

## 10. Configuration belongs outside the logic

| Setting | Where it goes |
|---|---|
| Connections | Connection references (solution) or the connection chosen at import; never credentials in JSON |
| Site URLs, list names/ids, mailbox addresses, endpoints, thresholds | Environment variables (or flow parameters for non-solution flows). Reference them from parameters instead of repeating literals |
| Secrets (keys, client secrets) | Secret-type environment variable backed by Azure Key Vault, or the connector's own auth; never in the definition |
| Notification recipients | A group address in an environment variable |
| Owner, sharing, state | Set after import; not part of the logic |

In solution-aware flows, environment variables used by a definition appear as entries under `definition.parameters` and are read with `@parameters('<Display Name> (<schema name>)')` (**Observed**; the exact form comes from an export). Do not fabricate the schema name; take it from the solution or ask the developer which variable to use.

## 11. Worked example (built-in actions only)

A complete, structurally valid definition with try/catch, a loop and a condition. It uses no
connectors, so every operation shape here is a built-in type. Level reached: **static
workflow validation with `scripts/check_flow.py`** (passes). Not imported or run on the platform.

```json
{
  "properties": {
    "connectionReferences": {},
    "definition": {
      "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
      "contentVersion": "1.0.0.0",
      "parameters": {
        "$connections": { "defaultValue": {}, "type": "Object" },
        "$authentication": { "defaultValue": {}, "type": "SecureObject" }
      },
      "triggers": {
        "manual": {
          "type": "Request",
          "kind": "Button",
          "inputs": { "schema": { "type": "object", "properties": {}, "required": [] } }
        }
      },
      "actions": {
        "Initialize_Positive_Count": {
          "runAfter": {},
          "type": "InitializeVariable",
          "inputs": { "variables": [ { "name": "Positive_Count", "type": "integer", "value": 0 } ] }
        },
        "Try_Count_Positive_Numbers": {
          "runAfter": { "Initialize_Positive_Count": [ "Succeeded" ] },
          "type": "Scope",
          "actions": {
            "Build_Number_List": {
              "runAfter": {},
              "type": "Compose",
              "inputs": "@createArray(4, -1, 7, 0)"
            },
            "Process_Each_Number": {
              "runAfter": { "Build_Number_List": [ "Succeeded" ] },
              "type": "Foreach",
              "foreach": "@outputs('Build_Number_List')",
              "runtimeConfiguration": { "concurrency": { "repetitions": 1 } },
              "actions": {
                "Check_if_Number_is_Positive": {
                  "runAfter": {},
                  "type": "If",
                  "expression": { "greater": [ "@items('Process_Each_Number')", 0 ] },
                  "actions": {
                    "Increment_Positive_Count": {
                      "runAfter": {},
                      "type": "IncrementVariable",
                      "inputs": { "name": "Positive_Count", "value": 1 }
                    }
                  },
                  "else": { "actions": {} }
                }
              }
            }
          }
        },
        "Catch_Count_Positive_Numbers": {
          "runAfter": { "Try_Count_Positive_Numbers": [ "Failed", "TimedOut" ] },
          "type": "Scope",
          "actions": {
            "Stop_with_Failure_Status": {
              "runAfter": {},
              "type": "Terminate",
              "inputs": { "runStatus": "Failed", "runError": { "code": "CountFailed", "message": "Counting positive numbers failed." } }
            }
          }
        },
        "Summarize_Positive_Count": {
          "runAfter": { "Try_Count_Positive_Numbers": [ "Succeeded" ] },
          "type": "Compose",
          "inputs": "@concat('Positive numbers: ', variables('Positive_Count'))"
        }
      }
    }
  },
  "schemaVersion": "1.0.0.0"
}
```

Why it is built this way: the variable is initialised once at the top; the loop runs sequentially because it writes a variable; failure handling uses a catch scope outside the loop (Terminate is legal there); the catch scope ends the run as Failed so the failure stays visible in run history.

## 12. Common definition errors

| Error | Effect | Fix |
|---|---|---|
| Invalid JSON (trailing comma, unquoted key, BOM, smart quotes) | File cannot be parsed | Validate syntax; write UTF-8 without BOM |
| Action key with spaces, or expression using the spaced name | Reference fails | Use underscore keys everywhere |
| `runAfter` names an action that is missing or in another container | Definition rejected or flow never runs that step | Fix the name; only sibling actions |
| `runAfter` cycle | Definition rejected | Re-order |
| Display name used as `operationId`, or parameter display name used as key | Action fails at save or run | Use Operation ID and parameter Key from the connector reference or a baseline |
| Mixing `ApiConnection` and `OpenApiConnection` | Unpredictable failures | Use `OpenApiConnection` |
| Connector `apiId` / `connectionName` not matching a `connectionReferences` key | Connection cannot be bound | Make them consistent |
| `InitializeVariable` in a scope, condition or loop | Rejected by the designer | Move to top level |
| `SetVariable` before initialisation, or undefined variable | Runtime failure | Initialise first |
| `Terminate` inside `Foreach` / `Until` | Not allowed | Record per-item results; terminate after the loop |
| `Until` without a limit | Possible endless wait | Set `count` and `timeout` |
| Expression quoting errors | InvalidTemplate at save or run | Single quotes in expressions; escape JSON |
| Properties accessed without `?` | Runtime failure when missing | Null-safe access |
| Hard-coded site URLs, list GUIDs, e-mail addresses, tenant IDs | Breaks promotion between environments | Environment variables / parameters |
| Secrets or tokens in the file | Security incident | Remove; rotate; use secret variables |
| Invented properties or operations | Rejected import or silent misbehaviour | Use only Verified / Observed-from-baseline content |

## 13. Modifying an existing definition

Applies when asked to change a flow from an export (also read `flow-export-analysis.md`).
1. Treat the export as read-only. Write the modified definition to a **new file** with a descriptive name; never overwrite the source.
2. Reconstruct current behaviour first (sequence, data flow, error handling) and state it.
3. Change only what was requested. Keep existing keys, names, GUIDs and metadata unless the change requires otherwise. Do not reformat or "tidy" unrelated parts.
4. Renaming an action changes its key; update every expression that refers to it, and every `runAfter` entry.
5. Produce a **change summary**: added / changed / removed actions, impact on `runAfter`, expressions, variables, connections, and risks (renamed keys, altered triggers re-firing, behaviour for in-flight runs).
6. Compare old and new (for example a text diff of the two JSON files) and confirm nothing unintended changed.
7. Validate (`flow-validation-and-deployment.md`); report the level reached.

## 14. Sources

- [Work with cloud flows using code](https://learn.microsoft.com/en-us/power-automate/manage-flows-with-code) - `workflow` table, `clientdata`, create/update via API.
- [Workflow definition language reference](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-workflow-definition-language) and [Workflow actions and triggers reference](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-workflow-actions-triggers) - triggers, actions, `runAfter`, control structures (Azure Logic Apps documentation; Power Automate cloud flows use the same definition language).
- [SharePoint connector reference](https://learn.microsoft.com/en-us/connectors/sharepointonline/) and the connector index at `learn.microsoft.com/connectors/` - Operation IDs and parameter keys.
- [Connection references](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference) and [environment variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables).
