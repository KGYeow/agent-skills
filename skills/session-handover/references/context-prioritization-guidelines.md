# Context Prioritization Guidelines

How to decide what goes into a handover, how to label it, and how to keep it accurate and safe.

## 1. Priority tiers

| Tier | Keep | Examples |
|---|---|---|
| **High** (always) | Anything the next session needs to avoid re-asking, redoing or contradicting earlier work | Original objective; explicit requirements and constraints; confirmed decisions; user corrections; unresolved issues; current progress; next steps; work that must not be repeated; key file locations and references |
| **Medium** (when it helps) | Context that explains or supports the high-tier items | Decision rationale; alternatives considered; research findings; technical or business background; useful examples; previously attempted approaches and why they failed |
| **Low** (usually drop) | Content with no continuing effect | Repetition; off-topic chat; superseded suggestions with no lasting relevance; temporary details that no longer matter; content that sits in a referenced source and need not be copied |

Test for each item: "If the next AI did not know this, would the user have to explain it again, or
would work be repeated or contradicted?" If yes, keep it. If no, drop it or reference it.

## 2. Status labels
Use these terms consistently when the distinction matters. Mark the label in the text when an item
could be misread.

| Label | Meaning | Evidence needed |
|---|---|---|
| **Confirmed fact** | Established information | Source in the conversation, a document, or inspection of the environment |
| **User requirement** | Something the user stated they need | The user's own statement |
| **User-approved decision** | A choice the user made or explicitly accepted | An explicit approval ("yes, do that", "go with B") |
| **Verified work** | Completed work whose result was checked | A check that actually ran or was inspected; say which check |
| **AI recommendation** | A suggestion the assistant made | None; it is not a decision |
| **Accepted recommendation** | A recommendation the user approved | The user's explicit approval; then record it as a decision |
| **Assumption** | Something taken as true without confirmation | State it and, if possible, how to confirm it |
| **Open question / pending decision** | Something unresolved | Who must answer and what depends on it |
| **Unverified** | A claim not checked in this session | Say why it was not checked |

Rules:
- Never promote a recommendation to a decision without explicit approval. Silence or continued conversation is not approval.
- Never write "completed", "tested", "deployed", "reviewed" or "verified" without evidence. If the work was written but not run, say "written, not tested".
- Distinguish "done by the AI in the session" from "reported done by the user" when that matters.
- If you do not know the status, write "status unknown" instead of guessing.

## 3. User preferences and corrections
Preserve these because losing them forces the user to repeat themselves:
- Standing preferences: tone, language, level of detail, format, how they like to approve work, things they dislike.
- Corrections: where the user said the AI was wrong, and what is right. Record the corrected position, and the mistake only if it could recur.
- Boundaries: files or areas not to touch; actions needing approval first; things not to do.
- Working agreements: when to commit, when to ask, how to report.

Record only preferences relevant to the task or likely to recur. Do not infer preferences from a
single remark unless it was stated as a rule.

## 4. Superseded decisions and history
- Recent confirmed decisions override earlier ones.
- List the current decision, not the whole chain. Keep a brief note on the earlier position only when it explains the current one or prevents someone from re-proposing it ("Considered X, rejected because Y").
- Preserve rejected approaches and the reason, so they are not proposed again.
- If two statements conflict and you cannot tell which is current, record both, mark the conflict as an open question, and do not choose silently.
- When updating a handover, move obsolete items to a short "superseded" note or remove them if they have no continuing value.

## 5. Handling uncertainty
- Say what is uncertain, why, and how to resolve it (who to ask, what to check).
- Keep uncertain information separate from confirmed information; do not blend them in one sentence.
- Mark time-sensitive facts with the date they were last known true when the date matters.
- When the conversation contains incompatible claims, report the conflict.
- Do not fill gaps with plausible content. Write "not provided" or "not verified".

## 6. Avoiding duplication
- Summarise important content and point to the source: "Requirements: summarised below; full text in `<path>`, section 3."
- State why the source matters and which parts to read.
- Do not paste long documents, logs or code into the handover. Quote a short extract only when the exact wording matters.
- Do not omit essential context just because it exists elsewhere. The handover must tell the next AI what is there and that it must be read.
- Do not repeat the same fact in several sections; state it once where it belongs and refer to it.

## 7. Privacy and secrets
- Never include passwords, access tokens, API keys, client secrets, private keys, session cookies, connection strings with credentials, or similar.
- Redact values and keep the meaning: `[REDACTED - API key for the reporting service; obtain from the team's secrets store]`.
- Say where an authorised person can get the value. Do not describe how to bypass access controls.
- Avoid personal data (names, contact details, identifiers, health, financial or employment details) unless needed to continue; use roles instead of names where that works.
- Do not copy confidential business content into a new file simply because it appeared in the conversation; reference the source instead.
- Check the finished handover once for secrets and sensitive data before saving or presenting it.
- Do not describe a handover as safe to share publicly unless it was reviewed for that purpose.
- If the user's own text contained a secret, do not repeat it; note that one was provided and should be rotated if it was exposed.
