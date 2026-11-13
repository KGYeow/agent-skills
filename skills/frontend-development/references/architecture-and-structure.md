# Architecture and Project Structure

## Fit structure to size
| Size | Suitable structure |
|---|---|
| Small (few pages, 1-2 devs) | Flat: `components/`, `pages/` or `routes/`, `lib/` or `utils/`, `styles/`. No ceremony. |
| Medium | Feature folders plus a `shared/` area. |
| Large / multi-team | Feature-based modules with enforced boundaries, possibly a monorepo with shared packages. |

Do not impose a large architecture on a small app. Do not leave a growing app as one flat
folder; restructure incrementally when pain appears (hard to find code, circular imports,
unrelated features changing together).

## Organisation approaches
- **Layer-based** (`components/`, `services/`, `hooks/`, `models/`): simple, familiar; scales poorly because one feature spreads across many folders. *Context-dependent: fine for small apps.*
- **Feature-based** (`features/orders/{components,api,state,types,tests}`): code that changes together lives together; easier ownership and deletion. *Convention for medium and large apps.*
- **Hybrid:** feature folders for domain code, plus `shared/` (or `common/`, `ui/`) for generic, domain-free code. Most common in practice.
- Follow framework conventions where they exist (Angular modules/standalone and feature areas, Next/Nuxt/SvelteKit file-based routing, Blazor `Pages/` and `Shared/`).

## Boundaries and dependency direction
- Dependencies point inward/downward: `app/routes -> features -> shared -> platform/libs`.
- Features should not import from each other's internals. Share through `shared/` or a public entry point (`index` file) when truly needed.
- `shared/` must not import from features.
- Avoid circular imports; they cause initialisation bugs and break tree shaking. Enforce with lint rules (import boundaries, no-cycle) when the project is large.
- Keep barrel (`index`) files deliberate; large barrels can hurt bundling and dev-server speed.

## Separation of concerns
- **Presentation** (markup, styling, interaction) separate from **logic** (data fetching, transformation, rules).
- Put non-trivial logic in plain functions, hooks/composables/services that can be tested without rendering.
- Pages/containers orchestrate data; presentational components receive data and emit events.
- Do not duplicate business rules in the UI. The backend is authoritative; the UI may mirror rules for fast feedback.
- Shared utilities: only when used in 2-3+ places and domain-free. Avoid a dumping-ground `utils` file; group by purpose (`date`, `format`, `url`).

## Routing and navigation
- Route definitions are architecture: keep them central and readable; lazy-load route-level code.
- Use route params/query for shareable state (ids, filters, pagination, tabs).
- Guards and redirects improve UX only; the server must enforce access.
- Handle 404, unauthorised, and error routes. Preserve scroll/focus on navigation (move focus to the new page heading or main region for accessibility).
- Prefer real links (`<a href>` or router link) for navigation, buttons for actions.

## Configuration and environments
- Separate build-time config (env vars baked into the bundle) from runtime config (loaded at startup, e.g. a served JSON) when one build must be promoted across environments.
- Everything shipped to the browser is public. Only put non-secret values (public API base URLs, feature flags, public keys) in client config.
- Document required variables with a committed example file; never commit real secrets.
- Centralise config access in one module with validation, not scattered `process.env`/`import.meta.env` reads.

## Dependency management
- Prefer platform features and existing dependencies. Before adding a package check: need, size (bundle impact), maintenance activity, licence, security record, overlap with existing tools, framework compatibility.
- Pin or lock versions through the lock file; commit it. Use one package manager per repo.
- Keep dev and runtime dependencies separate. Remove unused packages when touching them.
- Wrap third-party libraries behind a thin adapter only when swapping them is plausible or the API is awkward; do not wrap everything.

## Naming conventions (follow the project first)
- Components: framework convention (PascalCase in React/Vue/Svelte/Blazor; Angular kebab-case selectors with its suffix conventions).
- Files: consistent casing across the repo (kebab-case is a common neutral default).
- Names describe purpose, not implementation. Boolean names read as questions (`isOpen`, `hasError`). Event handlers: `handleX` internally, `onX` for props/outputs (React-style) or the framework's convention.
- Constants and types: follow language norms; avoid abbreviations that are not universal.
- Co-locate tests, styles and stories with the component unless the project separates them.

## Evolving a structure incrementally
1. Identify the concrete pain.
2. Pick the smallest change that removes it (move one feature, add one boundary rule).
3. Move code in isolated commits with no behaviour change; update imports; run tests.
4. Document the convention so it persists.
Avoid big-bang rewrites.
