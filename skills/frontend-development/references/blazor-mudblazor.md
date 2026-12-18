# Stack Notes: Blazor and MudBlazor

Load this file only when the project uses Blazor (with or without MudBlazor). The general rules in
`SKILL.md` and the other references still apply; this file adds what is specific to this stack.
APIs change between .NET and MudBlazor versions: check the project's target framework and package
versions first, and confirm details against the documentation for those versions.

Labels: Convention, Context-dependent, Optional (`SKILL.md` section 2).

## 1. Identify the hosting and render model first
Most Blazor defects come from code written for a different render model. Check `Program.cs`,
`App.razor`, `Routes.razor` and `@rendermode` directives before changing anything.

| Model (.NET 8 and later Blazor Web App) | Runs where | Consequences |
|---|---|---|
| Static server rendering (no render mode) | Server, HTML only | No event handlers or two-way binding; forms post back (`FormName`, `[SupplyParameterFromForm]`); interactive components render but do not respond |
| Interactive Server | Server, UI over a persistent connection (circuit) | Every event is a round trip; state lives in server memory per user; connection loss needs a reconnect experience |
| Interactive WebAssembly | Browser | Code and assemblies are downloaded and public; call the backend through HTTP APIs; first-load size matters |
| Interactive Auto | Server first, then WebAssembly | Code must work in both places; data access must go through an abstraction that works in the browser |

Older projects may use the separate Blazor Server or hosted WebAssembly templates; the same
concerns apply. Know whether render mode is set globally or per page or component. (Convention)

## 2. Prerendering
- Interactive components are prerendered by default, so initialisation can run twice (prerender,
  then interactive). Avoid duplicate data loads with persisted component state (the mechanism differs
  by .NET version) or by disabling prerendering where justified. (Convention)
- JavaScript interop is not available during prerendering; call it from `OnAfterRenderAsync` when
  `firstRender` is true. (Convention)
- Prerendered controls are visible before they are interactive; clicks in that window are lost.
  Tests and slow connections expose this (section 9).

## 3. Components, parameters and lifecycle
- Do not assign to a `[Parameter]` property inside the component; the parent overwrites it on the
  next render. Copy it to a private field, or raise an `EventCallback` so the parent changes it. (Convention)
- Two-way binding: expose `Value` plus `ValueChanged` (`EventCallback<T>`) so callers can use
  `@bind-Value`. Mark required parameters with `[EditorRequired]`. (Convention)
- Use `OnInitializedAsync` for one-time loading, `OnParametersSetAsync` when work depends on
  parameters, `OnAfterRenderAsync` for DOM or JavaScript work. (Convention)
- Calling `StateHasChanged` from outside the UI flow (timers, events from services, background
  callbacks) must go through `InvokeAsync(StateHasChanged)`. (Convention)
- Implement `IDisposable` or `IAsyncDisposable` to unsubscribe events, stop timers and cancel
  pending work with a `CancellationTokenSource`; leaks persist for the life of a server circuit. (Convention)
- Use `@key` on items rendered in loops whose order or membership changes. (Convention)
- Cascading values are for genuinely ambient data (theme, authentication state, form context), not a
  substitute for passing parameters. (Context-dependent)

## 4. Data access and state
- **Interactive Server:** a scoped service lives as long as the circuit, so a scoped `DbContext` is
  shared across many operations and can hit concurrent-use errors. Prefer `IDbContextFactory` and
  short-lived contexts per operation. (Convention)
- **WebAssembly and Auto:** no direct database access from the browser; call APIs, and never put
  secrets or connection strings in client projects. (Convention)
- Keep server state per user in scoped services; avoid static mutable state, which is shared by all
  users on the server. (Convention)
- Server state is lost on reconnect failure or app restart; persist anything users cannot afford to
  lose (drafts, wizard progress). (Context-dependent)

## 5. Forms and validation
- Use `EditForm` (or the library's form component) with one validation approach consistently
  (data annotations or a validation library); show messages next to fields and keep entered values on
  failure. (Convention)
- Prevent double submission by disabling the submit action only while the request runs; show
  progress. (Convention)
- Validate again on the server; client validation is for usability only. (Convention)

## 6. Security and authorisation
- `AuthorizeView` and `[Authorize]` control what the UI shows; enforce permissions again in the
  backend or API, because hidden UI is not protection. (Convention)
- In WebAssembly, everything in the client assemblies can be read by users. (Convention)
- Avoid `MarkupString` with user-provided content unless it is sanitised. (Convention)

## 7. JavaScript interop
- Prefer JavaScript modules imported through `IJSRuntime` and keep the returned module reference;
  dispose it, and tolerate a disconnected circuit during disposal in Interactive Server. (Convention)
- Keep interop minimal: use it for browser APIs the framework does not expose, not for UI that a
  component can render. (Convention)

## 8. MudBlazor
- **Version first.** Major versions renamed parameters and changed required setup; read the
  migration notes for the installed version before applying examples from the internet. (Convention)
- **Providers in an interactive layout:** the theme, popover, dialog and snackbar providers must be
  rendered where interactivity is enabled; menus, selects, dialogs and snackbars that do not open are
  usually a provider or render-mode problem. (Convention)
- **Theming through `MudTheme`:** map the design's semantic roles to palette entries for light and
  dark, typography and layout properties; use `Color`, `Variant`, `Typo` and spacing classes rather
  than hard-coded colours. Avoid overriding internal `mud-*` classes with deep selectors; they change
  between versions. (Convention)
- **Variants by intent:** map design intents consistently, for example primary action to a filled
  primary button, secondary to outlined, tertiary to text, destructive to the error colour; do not
  choose variants screen by screen. (Convention)
- **Data components:** prefer server-side paging, sorting and filtering (the server-data callbacks)
  for large datasets; virtualise long client-side lists. Choose between the table and data-grid
  components from the features needed (editing, grouping, column options), and use one consistently. (Context-dependent)
- **Dialogs and snackbars** through their services; return results from dialogs rather than sharing
  mutable state. (Convention)
- **Inputs:** use the debounce option on search and filter fields in Interactive Server to avoid a
  round trip per keystroke. (Convention)
- **Accessibility:** give every input a visible label, and give icon-only buttons an accessible name
  (pass `aria-label` through attributes when no parameter exists); check focus order and contrast of
  the customised theme. (Convention)

## 9. Testing
- **Component tests with bUnit:** register MudBlazor services in the test context, set JavaScript
  interop to loose mode or set up the calls the components make, and render the popover provider when
  testing components that open popovers. (Convention)
- **End-to-end with Playwright for .NET** (or the project's tool), following the browser workflow in
  `testing-and-quality.md`. Blazor-specific points:
  - Wait until the page is interactive before clicking (for example an element or attribute that only
    appears after interactive rendering starts); prerendered controls can be visible but inert.
  - Do not wait for "network idle": Interactive Server keeps a persistent connection open. Wait for a
    specific element, text, URL or response instead.
  - Test reconnection behaviour if users work on unreliable networks.
- Unit-test services and validation logic with the project's .NET test framework (xUnit, NUnit, MSTest).

## 10. Common failures
| Symptom | Likely cause |
|---|---|
| Button does nothing | Static rendering (no interactive render mode), or clicked before interactivity started |
| Data loads twice | Prerendering without persisted state |
| JavaScript interop error on first load | Interop called during prerendering instead of after first render |
| Popover, menu or dialog never opens | Provider missing or outside the interactive part of the layout |
| UI does not update after a background event | `StateHasChanged` not called through `InvokeAsync` |
| Concurrent operation error from the data layer | Shared scoped `DbContext` in a long-lived circuit |
| Parent value resets a child's edits | Child assigned to its own `[Parameter]` |
| Styles stop working after upgrade | Deep overrides of internal library classes |
