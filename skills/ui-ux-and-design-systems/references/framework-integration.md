# Existing Project and UI Framework Integration

Mandatory before suggesting significant design changes to an existing application. Scale
investigation to the task: a small tweak needs the nearby UI; a new page needs the checklist
below; a redesign needs all of it.

## What to investigate
- Frontend framework and UI component library, with versions.
- CSS framework and styling approach.
- Theme configuration, design tokens, typography and colour standards.
- Existing layouts, shells, navigation structure and patterns (shell evaluation: `layout-architecture-and-shell-patterns.md`).
- Reusable components already built (search before proposing new ones).
- Existing responsive behaviour and breakpoints.
- Existing accessibility implementation and known gaps.
- Project design documentation: brand guidelines, style guides, design-tool references, ADRs, README, content guidelines.
- Real screens: open or read several representative pages to see actual patterns, not assumed ones.

If implementation inspection is needed in depth, follow `frontend-development` (its project-investigation reference).

## Principles for working with an existing UI framework
1. Learn what the framework offers (components, layouts, data grids, charts, form controls, theming API, icons).
2. Map each design need to the framework's components first.
3. Reuse existing components when they satisfy the need.
4. Customise through supported mechanisms (theme, props, tokens, slots) before overriding internals.
5. Compose framework primitives into project-specific components when a pattern recurs.
6. Create custom components from the framework's building blocks only when needed, preserving its accessibility and theming conventions.
7. Respect the framework's design language so custom parts blend in; do not mix conflicting visual languages.
8. Avoid replacing the framework or adding another UI library without strong justification.

## Translating design into the project's components
For each element of the design, produce a short mapping, e.g.:

| Design need | Project component | Notes / customisation |
|---|---|---|
| Filter chips | library Chip/Tag | removable variant, add clear-all |
| Master-detail drawer | library Drawer/Sheet | width, push vs overlay |
| Dense record table | library Table/Grid | pin column, density, row selection |
The mapping tells implementers what to reuse, what to configure, and what is truly new.
Library names are examples only; use the project's actual vocabulary.

## When the framework cannot support the design
1. State precisely which requirement is unmet and why it matters to users.
2. Look for a supported alternative: a different component, a simplified pattern, a plugin or add-on from the same ecosystem, or a custom component built on the library's primitives.
3. Estimate cost: build effort, accessibility risk, maintenance, bundle size, visual consistency.
4. Present options with trade-offs: adapt the design, extend the framework, add a focused library (check compatibility, licence, theming, accessibility), or (rarely) migrate.
5. Recommend a significant framework change only with clear benefit, a migration path and impact analysis; get the user's decision before proceeding.
Prefer adapting a design slightly to the framework when the user impact is minor.

## Feasibility awareness
- Design within what is reasonable to build and maintain: avoid bespoke interactions when a standard component serves.
- Flag designs that need unusual capabilities (complex drag-and-drop, real-time collaboration, virtualised grids with inline editing, custom charts) so effort is understood.
- Consider performance and data volume in design (pagination, progressive loading) without prescribing the technical solution.
- Consider browser and device support targets, localisation (text expansion, RTL), and existing content constraints.

## Consistency with the existing product
- Match existing terminology, iconography, spacing rhythm, and interaction patterns unless they are defects.
- When improving a pattern, define a migration path (new screens adopt it; old screens are updated opportunistically) rather than creating a second incompatible style.
- Record intentional deviations and their reason.

## Handoff to implementation
Provide: page structure, component mapping, states, responsive rules, accessibility expectations, content rules, and edge cases. Implementation specifics (code, state, performance, tests) belong to `frontend-development`.
