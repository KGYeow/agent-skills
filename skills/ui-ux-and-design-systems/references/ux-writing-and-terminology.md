# UX Writing and Terminology

Load this file when writing or reviewing interface text: labels, buttons, headings, helper text,
messages, empty states, confirmations, notifications and terminology. Words are part of the design:
they tell users where they are, what things are and what will happen. Project style guides and
brand voice always win; this file supplies defaults and checks.

Labels follow `SKILL.md` section 2: Requirement, Convention, Context-dependent, Preference.
Error and status message structure is in `interaction-and-states.md` ("Writing messages"); this file
does not repeat it.

## 1. Voice and tone
- **Voice** is constant across the product (for example: plain, precise, helpful). **Tone** adapts to
  the moment: neutral for routine tasks, calm and direct for errors, brief for success. (Convention)
- Business and operational tools favour plain, specific, neutral language; avoid jokes, marketing
  phrases and exclamation marks in task flows. (Context-dependent)
- Write from the user's point of view and in their domain vocabulary, not the system's: "Approve
  request", not "Update workflow status"; "Notifications", not "Webhook configuration". (Convention)
- Errors do not apologise at length or blame the user; they state what happened and how to fix it.

## 2. Terminology
- **One name per concept, one concept per name.** Do not call the same thing "order", "request" and
  "ticket" on different screens, and do not reuse one word for two things. (Convention)
- Keep a short **glossary** for the product (term, meaning, words not to use) when the domain has
  more than a handful of specialised terms or several people write interface text. (Context-dependent)
- Use the users' established business terms, even when they differ from database or code names;
  record the mapping in the glossary for developers.
- Spell out abbreviations on first use or in a tooltip unless every user knows them; never invent
  new abbreviations to save space. (Convention)
- Keep the same terms in navigation, page titles, headings, buttons, messages, exports and help.

## 3. Capitalisation and punctuation
- **Sentence case** for headings, page titles, labels, buttons, menu items, tabs and column headers;
  capitalise only the first word and proper nouns. (Convention; follow the project if it already
  uses title case consistently)
- Avoid all caps for words and labels; it is harder to read and reads as shouting. (Convention)
- No full stop at the end of labels, buttons, headings or single-phrase helper text; use full stops
  in sentences and multi-sentence messages. (Convention)
- Use numerals for numbers in interfaces ("3 items"), and a consistent format for dates, times,
  numbers and currency (section 7).

## 4. Buttons and actions
- **Verb first, specific object when helpful:** "Save changes", "Create invoice", "Export to Excel".
  Avoid "OK", "Submit", "Yes" and "Confirm" when a specific verb fits. (Convention)
- **Keep the verb through the flow:** a button "Publish" leads to a confirmation "Publish report?"
  and a result "Report published". (Convention)
- Destructive actions name what is destroyed and how many: "Delete 3 invoices". The safe choice is
  "Cancel" (or "Keep" when that is clearer). (Requirement for irreversible actions)
- Use one word for each common action across the product (for example Save, Cancel, Delete, Edit,
  Close), and do not mix synonyms such as Remove and Delete for the same effect. (Convention)
- Links describe the destination ("View invoice history"), never "Click here" or "More". (Requirement
  for accessible link purpose)

## 5. Labels, placeholders and helper text
- Every input has a visible, short label naming the information ("Delivery date"), not an
  instruction ("Please enter the delivery date"). (Requirement)
- Placeholders are not labels and do not carry required information; use them only for an example
  format, or not at all. (Requirement)
- Helper text below the field explains format, constraints or why the information is needed; keep
  it to one short sentence. (Convention)
- Mark required or optional fields consistently; when most fields are required, mark the optional
  ones instead. (Convention)
- Units go in the label or as a suffix ("Weight (kg)"), not only in helper text.

## 6. Headings, empty states, confirmations and notifications
- **Page titles and headings** say what the page or section is for, in the user's words; the page
  title matches the navigation item that leads to it. (Convention)
- **Empty states:** say what will appear here and how to start ("No invoices yet. Create an invoice
  to start tracking payments."); for filtered results, say what was searched and how to widen it.
  See the empty-state patterns in `interaction-and-states.md`.
- **Confirmation dialogs:** the title is the question with the specific action ("Delete 3
  invoices?"); the body states the consequence ("This cannot be undone."); buttons repeat the verb.
- **Success messages:** short past tense of the action ("Changes saved"); no extra praise.
- **Notifications:** lead with what changed and what to do, then details; one notification per
  event; avoid alarming language for routine events.

## 7. Numbers, dates and units
- Use the user's locale for date, time, number and currency formats; avoid ambiguous numeric dates
  (03/04/2026) when users span locales, and show the time zone when it matters. (Requirement where
  misreading has consequences)
- Relative times ("5 minutes ago") suit recent activity; show the exact timestamp on focus or hover
  and in audit contexts. (Convention)
- Keep the same precision and unit for the same measure everywhere; state units once (column header,
  axis) rather than on every value. (Convention)

## 8. Length, truncation and localisation readiness
- Front-load the important words; users scan the first two or three words of labels and messages.
- Write so text can grow: translated text is often noticeably longer than English, so do not size
  buttons and columns to exact English strings. (Convention)
- Never build sentences by concatenating fragments or putting variable values mid-word; word order
  differs between languages. Use complete strings with placeholders. (Convention; implementation in
  `frontend-development`)
- Do not put text in images. Handle plurals properly ("1 item", "2 items") rather than "item(s)".
- When truncation is unavoidable, make the full text available (see `visual-craft.md`).

## 9. Inclusive and accessible language
- Plain language: common words, short sentences, active voice; explain domain terms the first time
  for occasional users. (Convention)
- Do not rely on colour, position or shape words alone ("click the green button", "the box on the
  right"); name the control. (Requirement)
- Use neutral, respectful terms for people; avoid idioms that do not translate.
- Accessible names for icon-only controls use the same verb as the visible equivalent elsewhere.

## 10. Review checklist for interface text
- Each concept has one name, used everywhere; the glossary (if any) is followed.
- Headings, labels, buttons and menu items use one capitalisation style.
- Buttons start with a specific verb; the verb is kept in the confirmation and result.
- Labels are visible and short; placeholders carry no essential information.
- Errors say what happened and how to fix it; empty states say how to start.
- Dates, numbers and units are formatted consistently for the user's locale.
- Text survives longer translations and long real values.
