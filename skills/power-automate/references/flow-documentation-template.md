# Flow Documentation Template

Use for new flow design or implementation requests. Replace the bracketed text. Omit nothing;
write "Not applicable" where a section does not apply. Names must match the flow exactly.

Label uncertain content as **Proposed** (to be tested) versus **Verified** (documented
platform behavior or confirmed in the built flow).

---

## 1. Flow Overview

| Item | Detail |
|---|---|
| Suggested flow name | [Spaced Title Case name] |
| Purpose and objectives | [What the flow achieves and why] |
| Business scenario | [Who needs it, what situation it handles] |
| Trigger type | [Automated / Instant / Scheduled, plus the specific trigger] |
| Trigger conditions | [Filters, trigger conditions, recurrence settings] |
| Connectors | [List, noting premium vs standard] |
| Execution overview | [3-5 sentence summary of the path from trigger to outcome] |

## 2. Flow Execution Steps

Document in actual execution order. Group related actions under a heading (for example a
Scope).

### Group: [Group name]

| Step | Action name | Action type | Purpose | Important configuration | Expressions / dynamic content | Expected output |
|---|---|---|---|---|---|---|
| 1 | [Name] | [Type] | [Why] | [Key settings] | [Expressions] | [Result] |

## 3. Variables and Data

| Variable name | Data type | Initial value | Purpose and usage |
|---|---|---|---|
| [Name_Like_This] | [String / Integer / Float / Boolean / Array / Object] | [Value] | [Where set and used] |

Important expressions and transformations:

- [Expression, what it does, why it is written this way]

Dependencies: [lists, tables, mailboxes, files, environment variables, child flows]

## 4. Error Handling and Operational Considerations

| Topic | Detail |
|---|---|
| Failure and exception handling | [Scopes, Configure run after, who is notified] |
| Retry policy | [Per action: policy type, count, interval] |
| Timeouts | [Action and flow timeouts, long-running waits] |
| Logging and monitoring | [Run history, custom log, alerts] |
| Troubleshooting guidance | [Common failures and where to look] |
| External dependencies and limitations | [Throttling, licensing, API limits, ownership of connections] |
| Deployment and maintenance | [Solution packaging, environments, owners, change process] |

## 5. Generated Artifact, Import and Test Notes
Include only when the assistant generated a definition or package. Otherwise write "Not applicable".

| Topic | Detail |
|---|---|
| Artifacts | [File names and type: definition JSON, clientdata JSON, draft package, deployment settings example] |
| Validation level reached | [1 JSON / 2 static / 3 connector / 4 package / 5 platform / 6 runtime; and what was not performed] |
| Connector verification | [Per connector action: export-verified, reference-checked, or unverified, with the reason] |
| Unverified items | [Observed or Proposed content, dynamic schemas, environment-specific values] |
| Required connections | [Connector, purpose, connection or connection reference, expected owner, licensing/DLP to confirm] |
| Environment variables | [Name, type, purpose, example non-secret value; secrets via Key Vault] |
| Dependencies | [Lists, tables, mailboxes, child flows, APIs that must exist] |
| Import mechanism and steps | [Solution import / Dataverse API / legacy package, with the steps and the target environment] |
| Post-import configuration | [Bind connections, set variables, owners and sharing, turn on] |
| Test plan | [Normal, boundary and failure cases, expected results, how to verify] |
| Known limitations | [Anything that needs designer completion, a re-export, or administrator input] |

---

# Worked Example

Illustrative only. Not tied to any real project.

## 1. Flow Overview

| Item | Detail |
|---|---|
| Suggested flow name | Send Daily Overdue Task Summary |
| Purpose and objectives | Email each manager a list of their team's overdue tasks every morning. |
| Business scenario | Managers need a daily view of overdue work without opening the task list. |
| Trigger type | Scheduled cloud flow |
| Trigger conditions | Recurrence, every 1 day at 07:00, weekdays handled by a condition. |
| Connectors | SharePoint (standard), Office 365 Outlook (standard) |
| Execution overview | The flow runs each morning, retrieves overdue open tasks, builds an HTML table, and emails it if any rows exist. |

## 2. Flow Execution Steps

### Group: Prepare Data

| Step | Action name | Action type | Purpose | Important configuration | Expressions / dynamic content | Expected output |
|---|---|---|---|---|---|---|
| 1 | Every Morning at 7 AM | Recurrence trigger | Start the flow daily | Interval 1, frequency Day, time zone set explicitly | None | Flow run starts |
| 2 | Initialize Overdue Count | Initialize variable | Hold the row count | Integer, 0 | None | Variable ready |
| 3 | Get Overdue Tasks from SharePoint | SharePoint - Get items | Retrieve overdue open tasks | Filter Query: `Status ne 'Done' and DueDate lt '@{utcNow('yyyy-MM-dd')}'`; Top Count set | `utcNow()` | Array of tasks |
| 4 | Set Overdue Count | Set variable | Store row count | Value from expression | `length(body('Get_Overdue_Tasks_from_SharePoint')?['value'])` | Integer |

### Group: Notify

| Step | Action name | Action type | Purpose | Important configuration | Expressions / dynamic content | Expected output |
|---|---|---|---|---|---|---|
| 5 | Check if Any Tasks are Overdue | Condition | Avoid empty emails | `Overdue_Count` is greater than 0 | `variables('Overdue_Count')` | Branch |
| 6 | Build Overdue Tasks HTML Table | Create HTML table | Format rows | Custom columns: Title, Due Date, Owner | Item properties | HTML string |
| 7 | Send Summary Email to the Manager | Office 365 Outlook - Send an email (V2) | Deliver summary | Body includes table output | `body('Build_Overdue_Tasks_HTML_Table')` | Email sent |

Note: the Filter Query syntax and the property names above are Proposed and must be checked
against the real list's internal column names before use.

## 3. Variables and Data

| Variable name | Data type | Initial value | Purpose and usage |
|---|---|---|---|
| Overdue_Count | Integer | 0 | Set in step 4, tested in step 5. |

Dependencies: a SharePoint list with a status column and a due date column; a mailbox the
connection account can send from.

## 4. Error Handling and Operational Considerations

| Topic | Detail |
|---|---|
| Failure and exception handling | Steps 3-7 sit in a Scope; a second Scope with Configure run after (has failed, has timed out) emails the flow owner. |
| Retry policy | Default exponential retry on SharePoint and Outlook actions; reviewed if throttling appears. |
| Timeouts | Not expected to be long running; default action timeouts apply. |
| Logging and monitoring | Run history; failure notification from the error Scope. |
| Troubleshooting guidance | Empty email: check the filter query and column internal names. No run: check that the flow is turned on and the connection is valid. |
| External dependencies and limitations | Connection owned by a named account; if the account is disabled the flow fails. SharePoint list view threshold applies to large lists. |
| Deployment and maintenance | Package in a solution; use connection references; keep this document updated whenever the flow changes. |

## 5. Generated Artifact, Import and Test Notes
Not applicable. This example is a design with documentation; no definition or package was generated.
