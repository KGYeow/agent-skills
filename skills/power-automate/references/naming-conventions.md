# Naming and Capitalization Conventions

Applies to action names and variable names in Power Automate flows.

## 1. Capitalization rules

**A. Significant words** - capitalize the first letter of nouns, verbs, adjectives, adverbs.

**B. Minor words** - keep lowercase unless they are the first word:

| Group | Words |
|---|---|
| Articles | a, an, the |
| Conjunctions | and, or, but |
| Prepositions | at, by, for, from, in, of, on, to, with |
| Auxiliary / linking | is, are, was, were, be, if, as |

The list is closed. A word that is not on it (After, Before, Into, Until, Over, Per, Under,
Not, Than, Between) is treated as significant and capitalized. Apply grammatical judgment:
for example, in `Wait Until Approval is Completed`, `Until` is capitalized and `is` is not.

**C. Acronyms and technical abbreviations** - keep conventional uppercase:

HTML, API, HTTP, HTTPS, ID, URL, URI, JSON, XML, SQL, PDF, CSV, UI, UX, GUID, UTC, SMTP,
plus similar established ones (FTP, SFTP, REST, SOAP, CPU, KPI, OData is written `OData`).

Use the established technical spelling consistently. Mixed-case technical names keep their
official form: `SharePoint`, `OneDrive`, `OData`, `Power BI`, `JavaScript`.

**D. First word** - always capitalized, even if it is a minor word (`Is_Approval_Completed`,
`Every Morning After Refresh`).

## 2. Action names: Spaced Title Case

- Words separated by single spaces.
- No underscores, hyphens, camelCase, or PascalCase.
- Begin with a verb where the action does something (`Get`, `Create`, `Update`, `Send`,
  `Check`, `Parse`, `Filter`, `Compose`). Triggers may describe the event
  (`When an Item is Created`).

| Correct | Incorrect |
|---|---|
| Get Items from SharePoint | Get Items From SharePoint |
| Send Email to the Project Owner | Send Email To The Project Owner |
| Check if the Approval is Completed | Check If The Approval Is Completed |
| Create HTML Table from Records | Create Html Table From Records |
| Send HTTP Request to the API | Send Http Request To The Api |
| Get Current User ID | Get Current User Id |
| Every Morning After Refresh | Every morning after refresh |
| Parse JSON Response | parse_json_response |
| Handle Errors in Main Process | Scope: handleErrors |

Purpose over genericness:

| Good | Poor |
|---|---|
| Get Overdue Tasks from Planner | Get Tasks 2 |
| Check if the Manager Approved | Condition |
| Build Pending Items HTML Table | Compose 3 |

Do not leave default names such as `Condition`, `Compose`, `Apply to each`, `Switch`, or
`Initialize variable` unless the default already states the purpose.

### Suggested patterns by action category (optional guidance)

| Category | Pattern | Example |
|---|---|---|
| Retrieval | Get <Object> from <Source> | Get Open Requests from SharePoint |
| Creation | Create <Object> in <Destination> | Create Task in Planner |
| Update | Update <Object> in <Destination> | Update Status in Dataverse |
| Decision | Check if <Condition> | Check if the Item is Overdue |
| Loop | For Each <Object> | For Each Pending Request |
| Initialization | Initialize <Variable concept> | Initialize Pending Count |
| Transformation | Build / Convert / Format <Object> | Build Summary HTML Table |
| Error handling | Scope names: Try, Catch, Finally style | Handle Errors in Main Process |

## 3. Variable names: Title_Case_With_Underscores

- Words separated by `_`.
- No spaces, hyphens, camelCase, or PascalCase.
- Descriptive of purpose.
- Applies to every variable type: String, Integer, Float, Boolean, Array, Object.
- Use an `Is_`, `Has_`, or `Can_` prefix for Boolean variables.

| Correct | Incorrect |
|---|---|
| Pending_Table_HTML | Pending_Table_Html |
| Current_User_Email | current_user_email |
| Total_Number_of_Records | Total_Number_Of_Records |
| Is_Approval_Completed | Is_Approval_completed |
| Data_Retrieved_from_SharePoint | Data_Retrieved_From_SharePoint |
| API_Response_Data | Api_Response_Data |
| Current_User_ID | Current_User_Id |
| HTTP_Request_Header | Http_Request_Header |
| Notification_Message | notificationMessage |

Extra examples by type:

| Type | Example |
|---|---|
| String | Customer_Display_Name |
| Integer | Retry_Count |
| Float | Total_Amount_in_USD |
| Boolean | Has_Attachments |
| Array | Overdue_Task_List |
| Object | Request_Payload_JSON |

## 4. Edge cases

- Name starting with a minor word: the first word is capitalized, later minor words are
  lowercase. Example: `Is_Valid_Request`, `If_Approved_Send_Notice` is better reworded as
  `Send_Notice_if_Approved`.
- Acronym adjacent to a minor word: `Send API Request to the Gateway`, `Total_Count_of_URLs`.
- Plural acronyms: lowercase the `s` - `Total_Count_of_IDs` (not `IDS`), `Fetched URLs`.
- Numbers and units: `Wait 5 Minutes` is acceptable in action names; prefer putting
  magnitudes in settings rather than names so names stay valid when values change.
- Hyphenated source terms: write as separate words (`Sign-in` becomes `Sign In`).
- Platform names with fixed casing keep it (`SharePoint`, `OneDrive`, `Dataverse`, `Teams`).
- Expressions reference actions with underscores for spaces (for example
  `outputs('Get_Items_from_SharePoint')`). The name in the expression must match the action
  name with spaces replaced by `_`. Renaming an action requires updating these references.
  Verify in the designer; the designer usually updates simple references automatically but
  not always inside every expression.

## 5. Self-check procedure

For each name:
1. Is the first word capitalized?
2. Are all words on the minor list lowercase (except the first)?
3. Is every other word capitalized?
4. Is every recognized acronym fully uppercase?
5. Does the separator match the type (space for actions, underscore for variables)?
6. Does the name state a specific purpose, using the same term as the rest of the flow?
