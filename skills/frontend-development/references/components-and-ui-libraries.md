# Components and UI Library Integration

## Component design
- **Single responsibility:** one clear purpose describable in a sentence. Split when a component mixes data fetching, layout, and detailed presentation, or exceeds what you can hold in your head.
- **Contract first:** inputs (props/parameters/inputs), outputs (events/callbacks/outputs), slots/children. Keep it small, typed, and documented where non-obvious. Avoid boolean-flag explosions; prefer a `variant` or composition.
- **Composition over configuration:** accept children/slots for flexible regions instead of dozens of props. Compound components (e.g. `Tabs`, `Tabs.List`, `Tabs.Panel`) suit complex widgets.
- **Controlled vs uncontrolled:** support what consumers need; a form-like component should work with the project's form approach. Do not mix both modes in one instance.
- **Communication:** data down, events up. Avoid reaching into children or parents. Use context/DI/stores for deep cross-cutting data, not to avoid passing two props.
- **Pure where possible:** render from inputs; keep side effects in clearly marked places (effects, lifecycle hooks, services).
- **Lifecycle hygiene:** clean up subscriptions, timers, listeners, observers; cancel in-flight requests on teardown.
- **Stable identity:** keys on lists from stable ids, not array index when order can change.
- **Do not mutate inputs.** Do not copy props into state without a clear reason (stale-data bug source).

## Component categories (typical responsibilities)
- **Layout:** structure and spacing (shell, grid, stack, sidebar). No business logic.
- **Navigation:** links, menus, tabs, breadcrumbs, pagination. Use real links/landmarks; manage current-page state (`aria-current`).
- **Data presentation:** tables, lists, cards, charts. Handle empty/loading/error; accept data via props; do not fetch inside deep presentational pieces.
- **Form components:** label, control, hint, error as a unit; integrate with the form library; see `state-forms-and-data-flow.md`.
- **Feedback/interaction:** dialogs, toasts, tooltips, popovers, progress, skeletons. Need focus and announcement handling; see `accessibility.md`.
- **Container/page components:** fetch and orchestrate, pass data down.

## Shared vs feature-specific
- Start feature-specific. Promote to shared when a second real use appears and the abstraction is clear (rule of three is a guide, not a law).
- Shared components must be domain-free, accessible, documented by usage example/story, and tested.
- Do not abstract just because markup looks similar; if the uses diverge, duplication is cheaper than a wrong abstraction. Premature abstractions grow flag-laden APIs.
- Wrap library components to enforce project defaults only when many call sites need the same configuration.

## Variants and configurable behaviour
- Prefer a small closed set (`variant: 'primary' | 'secondary'`, `size`) typed as unions/enums.
- Pass-through of native attributes (`class`, `aria-*`, `data-*`, event handlers, `ref`) keeps components flexible and accessible.
- Avoid style props that bypass the design system (arbitrary colours) unless the project allows it.

## Integrating existing UI libraries
Libraries are illustrative: Material UI, Ant Design, Bootstrap, Tailwind CSS, shadcn/ui, Radix UI, Fluent UI, PrimeNG, MudBlazor, Telerik, Syncfusion, Angular Material, Vuetify, and others.

### Procedure
1. **Identify** the library and exact version (manifest/lock file); read docs for that version.
2. **Inspect** theme setup, global overrides, wrapper components, icon set, and how existing screens use it.
3. **Reuse** library components that satisfy the need.
4. **Customise** via supported mechanisms first (theme, props, slots, tokens/CSS variables, `className`/`sx`/`styled` per library idiom).
5. **Compose** library primitives into a project component when you need a recurring pattern.
6. **Build custom** only when the library cannot reasonably meet the requirement (functionality, accessibility, bundle cost). Build on accessible primitives (e.g. headless libraries or native elements) rather than from scratch where possible.
7. **Avoid adding a second UI library** without evaluating compatibility, style conflicts, duplicate functionality, bundle size, accessibility, licence, and maintenance. Prefer extending the current one.

### Library type notes (context-dependent)
- **Styled component libraries** (MUI, Ant, Fluent, PrimeNG, MudBlazor): customise via theme provider/config; avoid deep selectors into internal DOM, which break on upgrades.
- **Utility-first CSS** (Tailwind): style with utilities in markup; extract components (not `@apply` sprawl) for repetition; configure design values in the Tailwind config; keep class ordering consistent (use the project's formatter plugin if present).
- **Bootstrap-style CSS frameworks:** use its grid/utilities and variables (Sass or CSS variables); override via variables before compile rather than `!important`.
- **Copy-in/headless libraries** (shadcn/ui, Radix): components live in your repo, so you own them; keep changes deliberate and consistent; check update paths.
- **Commercial suites** (Telerik, Syncfusion, others): verify licence terms and keys are handled without committing secrets; use their data grids/charts rather than rebuilding when the licence is already in place.
- Respect the library's accessibility behaviour; do not strip roles, labels or keyboard handling when customising.

### Styling without fighting the library
- Use the documented theming layer first; then scoped overrides at component level; global overrides last.
- Avoid `!important` and selectors tied to generated class names or internal structure.
- Keep overrides in one clearly located place (theme file/module) so upgrades are manageable.
- Check cascade layering/order of the library's CSS vs yours.

## Component testing and documentation
- Test behaviour through the public contract: render, interact as a user, assert visible/accessible output. See `testing-and-quality.md`.
- If the project uses Storybook or similar, add states (default, variants, disabled, loading, error, long content).
- Document non-obvious props and usage near the component (types plus brief comments).
