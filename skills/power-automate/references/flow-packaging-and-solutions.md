# Flow Packaging and Solutions

How Power Automate flows are packaged, what Microsoft documents about each format, and how far
an AI assistant can safely go in preparing one. Read with `flow-definition-generation.md`
(the definition) and `flow-validation-and-deployment.md` (checks, import, testing).

Core rule: **never fabricate package metadata just to produce a ZIP that looks importable.**
If the format cannot be verified, deliver the definition plus exact remaining steps and label any
package a **draft / unverified package**.

Evidence labels: **Verified** (current Microsoft documentation), **Observed** (seen in real
exports, undocumented), **Proposed** (untested suggestion). See `flow-definition-generation.md` section 0.

## 1. Choose the deployment mechanism

| Option | When it fits | Needs a baseline? | Status of an AI-prepared artifact |
|---|---|---|---|
| **A. Definition only + manual build/guided steps** | No baseline; connectors with dynamic schema; one-off flows | No | Definition validated to Level 1-3; developer rebuilds or completes in the designer |
| **B. clientdata + Dataverse API into a solution** | New solution-aware flow, no baseline package, developer can call the API | No (only a verified definition) | Documented route (**Verified**); platform acceptance known only after the API call succeeds |
| **C. Edit an existing solution (unpack, change, pack)** | A solution already exists and is exported | **Yes** | Draft until imported; use `pac solution unpack/pack` |
| **D. Edit an existing non-solution package** | Legacy package must be reused | **Yes** | Draft; discouraged by Microsoft (see section 3) |
| **E. Brand-new solution/package ZIP from scratch** | Avoid | n/a | Not recommended: internal format is largely undocumented |

Preference order (from the task rules): (1) an exported package supplied by the developer is the baseline;
(2) an existing solution is extended, not reinvented; (3) otherwise check whether the target mechanism
documents creation from scratch (option B does, option E does not); (4) if packaging cannot be done reliably,
deliver the definition and the exact steps.

Ask which environment type is the target before choosing: if the tenant or environment enforces
solutions by default, non-solution packages cannot be imported (**Verified**).

## 2. What is documented versus observed

| Topic | Status | Source |
|---|---|---|
| Cloud flows are rows in the Dataverse **workflow** table; `category = 5` (modern flow), `type = 1` (definition), `statecode` 0 Draft / 1 On / 2 Suspended | **Verified** | Work with cloud flows using code |
| `clientdata` is a string-encoded JSON holding the flow definition and its connection references | **Verified** | same |
| Required properties to create a flow: `category`, `name`, `type`, `primaryentity` (`none`), `clientdata`; created flows are Draft | **Verified** | same |
| Code management applies to flows in solutions, not **My flows** | **Verified** | same |
| Non-solution packages: one flow per ZIP; "Create as new" or "Update"; legacy import; incompatible with solution packages; blocked when solutions-by-default is on; owner/co-owner exports, Environment Maker imports | **Verified** | Export and import a non-solution flow |
| Solutions are the supported ALM mechanism; flows, connection references, environment variables travel together | **Verified** | Overview of solution-aware flows; ALM guidance |
| Workflow component type in solutions is `29` | **Verified** | Solution Component table reference |
| SolutionPackager layouts: XML (`Other\Solution.xml`, `Other\Customizations.xml`) and YAML (`solutions/<name>/solution.yml`, cloud flows under `modernflows/`) | **Verified** | SolutionPackager tool |
| Environment variable values are stored in separate JSON files in the exported ZIP | **Verified** | Environment variables |
| Deployment settings file format (`EnvironmentVariables`, `ConnectionReferences`) | **Verified** | Pre-populate connection references and environment variables |
| Inside a **non-solution package ZIP**: file names and manifests | **Observed** (see `flow-export-analysis.md` layout) | none |
| Inside an exported **solution ZIP**: `solution.xml`, `customizations.xml`, `[Content_Types].xml`, `Workflows/<Name>-<GUID>.json` | **Observed** | none |
| Element-level contents of `customizations.xml` for flows, GUID and root-component rules | **Observed** | none |

Do not rely on community-written package structures. When a detail matters, inspect the developer's own export.

## 3. Non-solution flow packages

**Verified behaviour**
- One flow per ZIP; export from **My flows** > flow > **Export** > **Package (.zip)**; import with **Import > Import Package (Legacy)**.
- Import setup offers **Create as new** or **Update**; related resources must be configured before **Import** is enabled.
- Cannot be used with Dataverse solution packages. Cannot be imported when the organisation turns on **Create in Dataverse solutions**.
- Microsoft recommends solutions for ALM; use packages only for simple one-flow moves.

**Generation policy**
- The internal format is not documented. Do **not** create a package from scratch.
- Only with a developer-supplied export: copy it, replace the flow's `definition.json` content with the validated definition, keep every other file and field unchanged, and re-zip so the entry names and structure match the original. Mark it **draft / unverified package** and tell the developer to import it into a development environment first.
- Never overwrite the original ZIP.
- Prefer converting to a solution (option B or C) when the target allows it.

## 4. Solution-aware flows

### What a solution contains for a flow
- The **flow** (a workflow component).
- **Connection references** the flow uses (solution components bound to a connection at import).
- **Environment variable definitions** (and optionally current values) the flow reads.
- Dependencies: child flows, Dataverse tables, custom connectors, canvas apps, anything the flow calls.
All required components should be in the solution (Microsoft's export guidance says the same).

### Option B: create the flow through the Dataverse API (Verified route)

Use when there is no baseline package and the definition has been validated.

1. Prepare `clientdata.json` (the container in `flow-definition-generation.md` section 4). It is stored as a **string**, so the API body carries it as an escaped JSON string.
2. Create the row (placeholders in angle brackets; never put tokens in files):
```http
POST <Organization URI>/api/data/v9.2/workflows
Content-Type: application/json

{
  "category": 5,
  "name": "<Flow display name>",
  "type": 1,
  "description": "<Short description>",
  "primaryentity": "none",
  "clientdata": "<escaped clientdata JSON string>"
}
```
   A `204 No Content` response returns the new `workflowid` in the `OData-EntityId` header.
3. Add it to the solution so it can be exported and promoted: call `AddSolutionComponent` with `ComponentType` `29` (Workflow), the new `workflowid` as `ComponentId`, and the solution's unique name. Confirm the exact parameters in the action reference. (Creating the row with a solution context header may also work; verify before relying on it.)
4. Bind connections: for each entry in `connectionReferences`, make sure a connection reference exists and has a connection that the activating user owns or can use.
5. Turn the flow on: `PATCH .../workflows(<workflowid>)` with `{ "statecode": 1 }`. New API-created flows are Draft until you do.
6. If activation fails, read the error. Typical causes: unbound connection reference, unshared connection, definition rejected by the platform. Fix the definition and update the row (`PATCH` with new `clientdata`).

Authentication: use the developer's normal route (Power Platform CLI auth, Azure CLI token for the organisation URL, Postman, or an SDK client). Do not ask for or store passwords or tokens; provide the request as a template and let the developer run it. You may offer a script template, but running anything against a real environment requires the developer's explicit approval.

Notes
- This route changes a live environment. Prefer a development environment, and use a new solution and a clear name.
- Treat success of the API call as **Level 5 (platform accepted)** only after reading it back and confirming the flow opens and turns on; runtime behaviour is still **Level 6**.
- Updating a flow replaces its `clientdata`; to modify an existing flow, retrieve it first (the existing definition is the baseline), change it, and `PATCH` with `If-Match`.
- Deleting a flow is irreversible from the API; never script deletes without approval.

### Option C: extend an existing solution package

Use when the developer provides a solution ZIP (or an unpacked solution folder).

1. Work on a **copy**. Unpack with the Power Platform CLI (`pac solution unpack --zipfile <file>.zip --folder <dir>`). Check `pac solution unpack --help` for current options (for example package type for managed vs unmanaged).
2. Identify the format: `solutions/<name>/solution.yml` means YAML source-control format with cloud flows under `modernflows/` (**Verified**); `Other\Solution.xml` plus `Other\Customizations.xml` means the legacy XML format, where flow JSON files are observed under `Workflows\` (**Observed**).
3. **Modify an existing flow:** edit the flow's definition file; keep names, GUIDs, ids and metadata; change only the definition (and connection references used).
4. **Add a new flow:** this needs, at minimum, a new flow definition file, a matching component entry (workflow row metadata), and a root component registration in the solution manifest, all with consistent new GUIDs. The element-level rules are not documented. Copy the pattern from an existing flow in the same solution; if the solution has no flow to copy, do not invent entries. Use option B or A instead.
5. Update the solution `Version` if the developer wants an upgrade path; keep the publisher unchanged.
6. Pack with `pac solution pack --zipfile <new>.zip --folder <dir>` (match managed/unmanaged to the original). Do not hand-zip: Windows PowerShell 5.1 `Compress-Archive` can write path separators that importers reject (**Observed** hazard); `pac solution pack` writes a correct archive.
7. Run `pac solution check` (Solution Checker) when available, then import into a development environment (`pac solution import --path <zip>`, or the portal).
8. Name the output to show it is new (for example `<SolutionName>_<yyyyMMdd>_draft.zip`). Never overwrite the source. Label it **draft / unverified package** until import succeeds.

### Option E: a solution ZIP from scratch
Do not. Without a baseline you would be guessing `solution.xml`, `customizations.xml`, content types and component records. If the developer wants a solution container, they create an empty solution in the portal (publisher, version), then use option B to put flows into it.

## 5. Connection references

- A **connection reference** is a solution component pointing at a connection for one connector. Solution flows bind to connection references, not directly to connections (**Verified**).
- On import, a connection is supplied for each reference so flows can be turned on automatically. The importing user needs access to those connections; connections may need to be shared (**Verified**).
- Give each reference a clear, unique display name (connector + purpose). Avoid reusing one reference across unrelated flows if they need different identities.
- In `clientdata`, entries are keyed by the connector (`shared_<name>`). Bind to a specific reference with `connection.connectionReferenceLogicalName` only when you know the logical name exists. Otherwise leave `connection: {}` as in Microsoft's example and bind on import.
- Never include connection ids, credentials or tokens in generated files. Deployment settings files carry connection ids per environment; keep them out of shared repositories if the policy requires.
- For automated deployment, use a deployment settings file (**Verified** format):
```json
{
  "EnvironmentVariables": [
    { "SchemaName": "<publisher prefix>_<VariableName>", "Value": "<value for this environment>" }
  ],
  "ConnectionReferences": [
    { "LogicalName": "<connection reference logical name>", "ConnectionId": "<connection id in the target environment>",
      "ConnectorId": "/providers/Microsoft.PowerApps/apis/shared_<connector>" }
  ]
}
```
  Generate a starting file with `pac solution create-settings --solution-zip <zip> --settings-file <file>`. Keep one file per environment.

## 6. Environment variables

- Data types: Decimal number, Text, JSON, Two options, Data source, Secret (**Verified**).
- A **definition** (name, type, default value) travels with the solution. A **current value** is environment-specific. The current value wins over the default.
- **Exports include current values** in separate JSON files in the ZIP (**Verified**). Remove or blank values before sharing a package outside the environment, and never store secrets as plain text values.
- **Secret** variables are backed by Azure Key Vault and need extra setup (**Verified**); use them for keys and client secrets. Do not put secrets in Text variables.
- SharePoint site and list identifiers should be environment variables, with matching list metadata across environments (**Verified** guidance: SharePoint internal identifiers can differ between copies).
- Generated flows should read values through variables; the access form in definitions is **Observed** (see `flow-definition-generation.md` section 10). Provide the list of variables to create, each with name, type, purpose, and an example non-secret value.

## 7. Dependencies and import prerequisites

Check and list for the developer (all **Verified** unless marked):
- The target environment has Dataverse and a supported version for solution-aware flows.
- Required connectors are allowed by the environment's **DLP policy** and licensed for the running users.
- Referenced resources exist: SharePoint sites/lists/columns, Dataverse tables, mailboxes, Teams/Channels, child flows, custom connectors, APIs.
- The publisher exists or is included; solution version rules for upgrades (a managed upgrade needs a higher version) - **Proposed**: confirm with ALM guidance for the specific scenario.
- After import, components are owned by the importing user; flows are turned off then on again during import; flows turn on automatically only if every connection reference gets a usable connection; updates to an existing flow do not change its on/off state.
- Managed vs unmanaged: unmanaged for development, managed for test/production (`flow-architecture-and-alm.md`).

## 8. Environment-specific configuration: keep it separate

Reusable logic (the definition) must not contain environment-specific data.

| Reusable (in the definition) | Environment-specific (outside it) |
|---|---|
| Triggers, actions, expressions, structure | Environment id / URL, tenant |
| Connector and operation choices | Connections and connection reference bindings |
| Names and documentation | SharePoint site URLs, list ids, Dataverse environment references |
| Error handling pattern | API endpoints, mailbox/group addresses, thresholds |
| Variable names | Environment variable current values, secrets, owner/sharing |

Recommended project layout for generated work (illustrative, not a Power Automate requirement):
```
generated-flows/<Flow Name>/
  documentation/   Flow-Overview.md, Import-and-Configuration.md
  definitions/     clientdata.json  (and/or definition.json)
  config/          deployment-settings.<env>.example.json   (placeholders only)
  packages/        <draft package, only when it could be produced>
  validation/      Validation-Report.md
```
Use descriptive names and a new folder per flow; do not overwrite existing project files. Commit
example settings with placeholders and git-ignore real ones.

## 9. Package preparation limitations (state them every time)

- No package was imported unless the developer says so. Any generated package is **draft / unverified** until import and activation succeed.
- Package structure is validated only against the supplied baseline or the documented layouts above.
- Dynamic connector schemas, child flows, approvals and custom connectors may need designer completion and a re-export.
- Environment-specific values cannot be known by the assistant.
- Licensing, DLP and permissions are verified only by the target tenant.

## 10. Sources

- [Work with cloud flows using code](https://learn.microsoft.com/en-us/power-automate/manage-flows-with-code)
- [Export and import a non-solution flow](https://learn.microsoft.com/en-us/power-automate/export-import-flow-non-solution)
- [Overview of solution-aware flows](https://learn.microsoft.com/en-us/power-automate/overview-solution-flows), [Export a solution](https://learn.microsoft.com/en-us/power-automate/export-flow-solution), [Import a solution](https://learn.microsoft.com/en-us/power-automate/import-flow-solution)
- [Use a connection reference in a solution](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference)
- [Use environment variables in solutions](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables)
- [SolutionPackager tool](https://learn.microsoft.com/en-us/power-platform/alm/solution-packager-tool) and [Power Platform CLI solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)
- [Pre-populate connection references and environment variables (deployment settings file)](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools)
- [Solution Component table reference](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/reference/entities/solutioncomponent) and [AddSolutionComponent action](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/reference/addsolutioncomponent)
