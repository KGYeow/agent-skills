# Expressions and Data Handling

Power Automate expressions use the Workflow Definition Language. Never invent functions or
properties. If unsure a function exists or how it behaves, say so and label the expression
**Proposed** (to be tested) rather than **Verified**.

## Referencing data
| Need | Expression pattern |
|---|---|
| Trigger body / outputs | `triggerBody()?['Field']`, `triggerOutputs()?['body/Field']` |
| Output of an earlier action | `outputs('Action_Name')?['body/Field']`, `body('Action_Name')?['Field']` |
| Variable | `variables('Variable_Name')` |
| Current item in Apply to each / Filter array / Select | `item()?['Field']` (innermost loop), `items('Apply_to_each_Name')?['Field']` (a specific loop) |
| Item in a loop by index | `iterationIndexes('Do_until_Name')` for Do until |
| Run metadata | `workflow()?['run']?['name']`, `workflow()?['name']`, `workflow()?['tags']?['environmentName']` |
| Parameters (solution/flow parameters) | `parameters('Parameter Name')` |

- **Action names in expressions use underscores** in place of spaces (`Get Items from SharePoint` is `Get_Items_from_SharePoint`). Renaming an action can break expressions and dynamic content; check references first, because a rename does not always update hand-typed expressions.
- Dynamic content tokens are shortcuts for these expressions; the code view of the flow shows the real expression.
- String interpolation inside text: `@{variables('Name')}` embeds a value in a string; a full expression starts with `@` (`@concat(...)`).
- `@@` escapes a literal `@` when needed.

## Null-safe access (the most common bug source)
- Use the `?` operator on every property chain that might be missing: `body('Get_Item')?['Manager']?['Email']`. Without `?`, a missing property fails the action with an "InvalidTemplate" error.
- `coalesce(a, b, c)` returns the first non-null value (null, not empty string); use it for defaults. `if(empty(x), 'default', x)` handles empty strings/arrays.
- `empty()` is true for null, empty string, empty array, empty object. `length()` of a null fails; wrap or use `coalesce`.
- `null` literal exists; compare with `equals(x, null)`.
- SharePoint person, choice and lookup columns return objects/arrays; read the `Value`, `Email`, `Claims` or `Id` sub-property explicitly and handle multi-select arrays.
- Check actual run history output to see the real shape; do not guess property names.

## Frequently used functions (verify exact signatures when writing)
- **Logic/comparison:** `if`, `equals`, `not`, `and`, `or`, `greater`, `less`, `contains`, `empty`, `coalesce`. Comparisons are type-sensitive: `equals('1', 1)` is false.
- **Strings:** `concat`, `substring`, `replace`, `split`, `join`, `trim`, `toLower`, `toUpper`, `startsWith`, `endsWith`, `indexOf`, `lastIndexOf`, `slice`, `nthIndexOf`, `formatNumber`, `uriComponent`, `base64`/`base64ToString`, `guid`.
- **Collections:** `first`, `last`, `take`, `skip`, `length`, `union`, `intersection`, `sort`, `reverse`, `chunk`, `createArray`, `array`, `contains`.
- **Type conversion:** `string`, `int`, `float`, `bool`, `json`, `xml`, `decimal`; conversions fail on invalid input, so validate or guard.
- **Math:** `add`, `sub`, `mul`, `div`, `mod`, `min`, `max`, `range`, `rand`. `div` of integers returns an integer in some cases; convert with `float()` when decimals are needed.
- **Dates:** `utcNow`, `formatDateTime`, `addDays`, `addHours`, `addMinutes`, `startOfDay`, `startOfMonth`, `dateDifference`, `ticks`, `convertTimeZone`, `convertFromUtc`, `convertToUtc`, `getFutureTime`, `getPastTime`, `dayOfWeek`.
- **Maths on dates:** compare dates as ISO 8601 strings only when the format is consistent; otherwise compare `ticks()` values.

## Dates, times and time zones
- `utcNow()` is UTC. Convert for display with `convertTimeZone(utcNow(), 'UTC', 'Eastern Standard Time', 'yyyy-MM-dd HH:mm')` using Windows time zone names. Do **not** assume the flow runs in the user's time zone.
- Store and compare instants in UTC; convert only for presentation.
- Format strings are case-sensitive (`MM` months vs `mm` minutes; `HH` 24-hour vs `hh` 12-hour).
- SharePoint date-only fields can arrive as midnight UTC and shift a day when converted; handle explicitly.
- `startOfDay`/`addDays` operate on the string timestamp given; supply the time zone first when "today" must be local.
- Check Recurrence trigger time zone settings separately from expression conversions.

## Control of data volume and shape
- **Select** (map) reshapes an array (choose and rename fields); **Filter array** keeps items matching a condition; **Join** and **Create CSV/HTML table** format output; **Compose** holds an intermediate value; **Parse JSON** gives typed dynamic content from JSON.
- Prefer **Select / Filter array / Join** over looping with **Append to array variable** inside **Apply to each**: they run as a single action and are far faster.
- **Parse JSON:** generate the schema from a representative sample payload, then loosen it (allow `null` types, make optional fields non-required) to avoid failures on real data. Alternatively skip Parse JSON and use `body(...)?['a']?['b']` for simple cases.
- **Arrays of objects:** use `Select` with `item()?['Field']` mapping; use `union()` to combine arrays and remove duplicates of primitive values; for object de-duplication, group in a Select over distinct keys.
- **Lookup instead of nested loops:** build a dictionary-like lookup with a Select keyed by ID, then use `first(filter...)` or index into an object, rather than a loop inside a loop.
- **Large payloads:** each action output has size limits (including 100 MB message limits and stricter limits on some connectors); do not carry large arrays through many actions; filter at the source.
- **Compose vs variables:** use **Compose** for values that never change after creation (cheaper, can be referenced anywhere, no initialization constraints). Use variables only when the value must change during the run.

## Variables
- **Initialize variable** only at the top level of the flow (not inside a condition, scope or loop); set later with **Set variable**, **Increment variable**, **Append to string/array variable**.
- Types: String, Integer, Float, Boolean, Array, Object. Integers are 64-bit; `Float` has precision limits.
- **Loops and variables:** with concurrency enabled in Apply to each, **Set variable** and **Append** are not safe (race conditions); either keep concurrency at 1, use Select/Filter, or accumulate with Compose results after the loop.
- Avoid unnecessary variables; every Initialize/Set is an action counted for performance and the 500-action limit per flow.
- Variable names follow the naming convention in `naming-conventions.md`.

## Expression readability and maintenance
- Break a long expression into several Compose actions with meaningful names, so each step is visible in run history.
- Add a comment on complex steps (action Settings > Add a comment... or a short Compose description) explaining intent.
- Avoid deeply nested `if` chains; use `Switch` for many discrete cases.
- Keep magic values in variables, parameters or environment variables (see `flow-architecture-and-alm.md`), not repeated in many expressions.
- Test expressions with a small sample run and inspect the Compose output before wiring them into logic.

## Common pitfalls
| Pitfall | Fix |
|---|---|
| Missing `?` leading to InvalidTemplate | Add null-safe access; use `coalesce` |
| Comparing different types (`'5'` vs `5`) | Convert with `int()` / `string()` |
| `Apply to each` automatically inserted around a single item | Use `first()` or index `[0]` where only one item is expected, and handle empty arrays |
| Quotes in strings | Use single quotes; escape a single quote by doubling it (`'it''s'`) |
| Dates shifted by a day | Convert time zones deliberately |
| SharePoint `Get items` returns only part of the list | Enable pagination and set the threshold; or filter server-side (see `performance-and-licensing.md`) |
| `Filter array` condition on a column with nulls | Use `coalesce` or `?[ ]` |
| HTML/CSV built from user data | Encode/escape to avoid breaking format or injection |
| Large `Apply to each` setting variables | Use Select / Filter array or lower concurrency to 1 |
| `triggerBody()` shape differs by trigger | Inspect trigger output in run history |
| Referring to an action that might not have run | Use `?` and/or `actions('Name')?['status']` to check |
| Hard-coded environment values | Use environment variables / parameters |

## Reviewing or writing an expression: checklist
Correct function and arguments for the data type? Null-safe? Time zone explicit? Readable (split with Compose if long)? Handles empty arrays and missing properties? Names match action names with underscores? Labelled **Verified** or **Proposed**?
