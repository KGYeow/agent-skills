# Interaction Design and Component States

## Component states
Define each state for interactive components. Missing states are a common source of defects.

| State | Design expectations |
|---|---|
| Default | Clear affordance: looks interactive if it is. |
| Hover | Subtle feedback on pointer devices; never the only way to reveal functionality. |
| Focus | Clearly visible, high contrast, never removed without replacement; distinct from hover. |
| Active / pressed | Immediate tactile response. |
| Selected | Distinct from hover and focus; not colour-only (check mark, weight, border). |
| Disabled | Visually muted but legible; consider whether to explain why (helper text); prefer allowing the action and explaining the problem when disabling would confuse. |
| Loading | Prevents duplicate action; keeps layout stable; indicates progress. |
| Expanded / collapsed | Indicated by icon rotation and label/state; remembered when helpful. |
| Success / error / warning | Colour plus icon plus text; positioned at the source. |
| Read-only | Looks different from disabled: content readable and copyable; use text presentation where editing is not expected. |
| Empty / partial / stale | See exceptional states below. |

Also consider: invalid, required, dirty (unsaved), indeterminate (checkbox), visited (links), dragging, drop-target.

## Interaction modes
- **Click / tap:** large enough targets; generous spacing between destructive and common actions.
- **Keyboard:** every action reachable and operable; logical order; shortcuts documented and non-conflicting; Esc closes transient layers; Enter submits.
- **Touch:** no hover dependence; targets about 44px (24px WCAG 2.2 AA minimum); gestures need visible alternatives.
- **Drag-and-drop:** always provide a non-drag alternative (move buttons, menu); show drop targets and results.
- **Hover:** for enhancement (previews, tooltips); content must be reachable by focus and tap.
- **Focus behaviour:** move focus purposefully (dialog open/close, validation failure, deleted item); do not steal it.
- **Transitions and animation:** purposeful (show relationships, give feedback, indicate state change); short (roughly 100-300ms for UI); ease-out for entering, ease-in for leaving; no animation that blocks task flow or distracts. Honour `prefers-reduced-motion` by removing or reducing motion; never rely on animation alone to convey information. Avoid flashing content.
- **Progressive disclosure:** present common options first, advanced on demand; do not hide primary actions or information needed for comparison.
- **Contextual feedback:** respond where the user's attention is (inline confirmation near the control, row highlight after change).
- **Preserve user work:** do not discard input on error, navigation within a flow, or session timeout where avoidable. Warn on unsaved changes.

## Confirmation and destructive actions
Choose the lightest protection that fits the severity and reversibility:
1. **Undo** (best for frequent, reversible actions): perform, then offer "Undo" for several seconds.
2. **Confirmation dialog:** for irreversible, high-impact, or bulk actions. Title and body state exactly what will happen and to how many items; the confirm button names the action ("Delete 12 invoices"), not "OK"; cancel is the safe default.
3. **Typed confirmation** (type the name): for catastrophic, rare actions (delete project, purge data).
4. **Soft-delete / archive / recycle bin:** when recovery is feasible.
Separate destructive controls from common ones; style distinctly (e.g. danger variant) without making them the most prominent action. Do not over-confirm routine tasks; confirmation fatigue defeats safety.

## Exceptional states
Design the whole experience, not only the populated happy path.

| Situation | Recommended pattern |
|---|---|
| **Initial load, predictable layout** | Skeletons matching final layout; no layout shift |
| **Initial load, small/unknown area, short wait** | Small inline spinner; delay display ~200-300ms to avoid flicker |
| **Refresh / refetch** | Keep existing content, subtle indicator, announce completion if relevant |
| **Long-running operation** | Determinate progress or steps, ability to leave and return, background job status, completion notification, cancel if supported |
| **First-use empty** | Explain value, primary call to action ("Create your first X"), help link |
| **Empty because filtered / no search results** | Say what was searched/filtered; offer clear filters, spelling hints, related suggestions |
| **Empty because of permissions** | Explain that access is restricted and how to request it |
| **Cleared / nothing to do** | Positive confirmation ("No pending approvals") |
| **Validation error** | Inline at field, with summary for long forms; explain the fix; keep entered data |
| **API / server failure** | Plain explanation, retry action, preserve work, reference ID for support; do not expose stack traces |
| **Network offline / timeout** | Say connectivity is the issue; auto-retry where safe; queue if supported |
| **Permission denied (403)** | Clear message, who to contact or how to request; do not reveal sensitive existence |
| **Not found (404)** | Helpful navigation back or search |
| **Expired session** | Explain, preserve unsaved work if possible, return user to where they were after re-auth |
| **Partial data / degraded** | Show what is available; mark missing parts with local error and retry rather than failing the whole page |
| **Stale data** | Show last updated time and refresh control |
| **Concurrent edit conflict** | Explain who/what changed; offer review/merge/overwrite choices |
| **Success** | Match prominence to importance: inline for minor, toast for confirmations, dedicated screen for completed multi-step processes with next steps |
| **Warning** | Persistent, specific, actionable; distinct from errors |

### Feedback pattern selection
- Do not use spinners, skeletons, alerts or modals indiscriminately.
- Errors needing action stay visible (inline/banner); transient confirmations may be toasts.
- Use modals for errors only when the user must acknowledge before continuing.
- Announce dynamic feedback to assistive technology (implementation detail for `frontend-development`).

### Writing messages
Wider guidance on interface text (terminology, button wording, capitalisation, empty-state copy) is in `ux-writing-and-terminology.md`.
- Say what happened, why (if useful), and what to do next, in plain language.
- Avoid blame ("You entered an invalid...") and codes without explanation; include codes only as secondary reference.
- Be consistent in tone, terminology and button labels (Save, Cancel, Delete, not a mix of synonyms).
- Be concise; put the key information first.
