# State, Data Flow and Forms

## Choose the simplest state home
Ask in order; stop at the first that fits:
1. **Derive it.** If it can be computed from other state/props, compute it (memoise only if measured expensive). Never store derived values separately; they drift.
2. **Local component state.** UI-only concerns (open/closed, hover, input draft).
3. **Lift state** to the nearest common parent when siblings need it.
4. **URL state** (path, query string, hash) for anything shareable, bookmarkable or back-button-relevant: filters, sort, page, selected tab, search term, selected id. Parse and validate on read.
5. **Server state** (data owned by the backend): use a server-state/caching tool (TanStack Query, SWR, RTK Query, Apollo, Angular signals/resources with services, framework loaders) rather than copying responses into a global store.
6. **Shared client state** via the framework's built-in mechanism (context/provider, DI service, signals, stores, composables) for cross-cutting concerns: current user, theme, feature flags, UI shell state.
7. **Dedicated state library** (Redux Toolkit, Zustand, Pinia, NgRx, MobX, Jotai...) only when there is complex client-side state with many writers, time-travel/debug needs, or the project already uses one. Follow the project's choice.

Avoid global state for things that are local or server-owned. Keep global stores small and normalised.

## Data flow
- One-directional: data flows down, events flow up. Avoid two-way bindings across component boundaries except the framework's idiomatic form bindings.
- Do not mutate state directly where the framework expects immutability (React, Redux); use the idiomatic update.
- Keep state minimal and as close as possible to where it is used.
- Model state explicitly: prefer discriminated unions / status enums (`idle | loading | success | error`) over multiple booleans that can contradict.

## Asynchronous operations
- Every async view has **loading, empty, error and success** states. Provide retry for recoverable errors.
- Prefer skeletons/placeholders that preserve layout over spinners that shift it; keep previous data visible while refetching when sensible.
- **Race conditions:** cancel superseded requests (`AbortController`, switch-map, query-key change) or ignore stale responses; guard against setting state after unmount; debounce typeahead input (~200-400ms) and cancel prior calls.
- **Sequencing:** avoid request waterfalls; start independent requests in parallel; prefetch likely next data.
- **Optimistic updates:** apply the expected change immediately, roll back on failure, and reconcile with server response. Use only when failure is rare and rollback UX is clear; always show an error if rollback occurs.
- **Synchronisation:** invalidate/refetch related queries after mutations; use polling, focus refetch, or websockets/SSE only where freshness requirements justify them. Handle multi-tab changes if relevant.
- **Caching:** set sensible stale times; key caches by all inputs; never cache user-specific data across user switches (clear on logout).
- **Persistence:** `localStorage`/`sessionStorage`/IndexedDB for non-sensitive preferences or drafts; version the stored schema, handle parse failures and unavailability (private mode, quota). Do not store secrets or tokens there (see `security.md`).

## Forms

### Structure and components
- Use `<form>` with real `<label>` associations, `name`, and a submit button; support Enter to submit.
- Group related fields with `<fieldset>`/`<legend>` (radios, checkbox groups, addresses).
- Choose correct input `type`, `inputmode`, `autocomplete`, `min/max/step`, `maxlength` for better mobile keyboards and autofill.
- Use the project's form library (React Hook Form, Formik, Angular Reactive Forms, VeeValidate, Blazor EditForm...) and schema validation (Zod, Yup, Valibot, class validators) rather than hand-rolling, unless the form is trivial and native constraint validation suffices.
- Mark required fields consistently (visually plus `required`/`aria-required`); mark optional ones only if most are required, per project convention.

### Validation
- **Client validation is for fast feedback, never for security or integrity.** The backend must validate everything again.
- Share rules/schemas with the backend where the stack permits; otherwise keep messages aligned.
- Timing: validate on blur or submit first; once a field is invalid, revalidate on change. Avoid showing errors while the user is still typing the first time.
- Map **server validation errors** (field-level and form-level) back onto fields; show unmapped errors in a summary.
- Messages: specific, actionable, adjacent to the field, tied with `aria-describedby`; `aria-invalid="true"` when invalid. Error summary at top for long forms with links to fields; move focus to the summary or first invalid field on failed submit.
- Announce errors to assistive tech (live region or focus move).

### Submission
- Disable/ignore repeat submissions while pending (set a submitting flag; also handle double Enter). Prefer `aria-disabled` or keeping the button focusable with a pending label over silent disabling when focus loss matters.
- Show pending state, success feedback, and failure with the data preserved; never clear the form on error.
- Use idempotency keys when the API supports them for create operations.
- Warn about unsaved changes when leaving dirty forms (route guard plus `beforeunload`).
- Handle network failure and timeouts distinctly from validation errors.

### Specific cases
- **Dynamic/conditional fields:** drive visibility from form state; remove hidden fields from validation and submission; keep values or clear them deliberately (decide and be consistent). Do not shift focus unexpectedly.
- **Multi-step forms:** keep state in one place (form-level store or URL for step); validate per step; allow back navigation without data loss; show progress; make steps resumable if long; final review step before submit.
- **File uploads:** validate type/size client-side for UX, re-validated server-side; show progress and cancel; support keyboard and a native `<input type="file">` (drag-drop is an enhancement); previews with object URLs revoked afterwards; chunked/resumable for large files; never trust the file name or MIME type.
- **Date and time:** prefer native `<input type="date|time|datetime-local">` unless requirements (ranges, locale control, disabled dates) need a library; store and transmit ISO 8601, preferably UTC for instants; format for display with `Intl.DateTimeFormat`; be explicit about time zones; avoid `Date` parsing of non-ISO strings.
- **Numbers/currency:** use `Intl.NumberFormat`; do not use floating point for money in logic (use integer minor units or decimal library, matching backend).
- **Autosave/drafts:** debounce, show saved state, handle conflicts.
- **Search/filters:** reflect in URL; debounce; preserve on back navigation.
