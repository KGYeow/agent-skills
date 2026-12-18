# Design Systems, Tokens and Theming

## Four layers (keep them distinct)
| Layer | What it is | Examples |
|---|---|---|
| **Design tokens** | Named foundational values | colour roles, spacing scale, type scale, radii, shadows, motion durations, z-index, breakpoints |
| **Design components** | Reusable UI elements built from tokens | buttons, inputs, cards, tables, navigation |
| **Design patterns** | Reusable solutions combining components for common problems | filtering, pagination, master-detail, multi-step flow, empty states, bulk actions |
| **Design guidelines** | Rules for how and when to use the above | when to use a modal vs drawer; button hierarchy; content writing; accessibility rules |

Plus: design principles (a few statements that guide trade-offs), documentation, and governance.

Encourage consistency without making the system restrictive. Provide escape hatches and a route to propose additions. A design system serves product teams; it is not an end in itself. A small project may need only tokens plus a handful of documented components.

## Design tokens
How to apply tokens well (hierarchy, colour proportion, spacing rhythm, variants) is in `visual-craft.md`.

**Tiers (Convention):**
1. **Primitive / global:** raw palette and scales (`blue-500`, `space-4`).
2. **Semantic / alias:** purpose-based (`color-text-primary`, `color-surface`, `color-border-subtle`, `color-action-primary`, `color-status-danger`).
3. **Component-level (optional):** component specific overrides (`button-primary-bg`) when theming per component is needed.

Components consume semantic tokens, never raw values. Themes remap semantic tokens to different primitives.

**Naming:** consistent, role-based and platform-neutral (`category-property-variant-state`); describe purpose, not value (`color-text-muted`, not `color-grey-600-text`). Follow the project's existing naming or the W3C Design Tokens Community Group format if the project is adopting a cross-tool format.

**Categories and guidance:**
- **Colour:** neutral scale (surfaces, borders, text), brand/accent, and status colours (success, warning, danger, info). Ensure contrast pairs (text on each surface, UI components 3:1) in every theme. Limit palette; use colour for meaning, not decoration; never colour alone.
- **Typography:** a small modular or hand-tuned scale (e.g. 5-8 sizes), 1-2 families, limited weights, line-height about 1.4-1.6 for body, comfortable measure (about 45-80 characters), clear heading hierarchy. Use relative units for accessibility. Define roles (display, heading levels, body, label, caption, code).
- **Spacing:** a consistent scale on a base unit (4px or 8px grid); named steps; use for padding, gaps, and layout rhythm; proximity encodes grouping.
- **Sizing:** control heights (small/medium/large), icon sizes, container widths, minimum touch targets.
- **Border radius:** a few steps; consistent per component class; radius communicates tone (preference).
- **Shadows / elevation:** a few levels tied to layer meaning (raised, overlay, modal); in dark themes elevation is often shown with lighter surfaces instead of shadows.
- **Iconography:** one icon family, consistent stroke/size/grid, paired with text for ambiguous meaning; accessible names; use icons to support, not replace, labels in complex apps.
- **Motion:** duration and easing tokens; reduced-motion variants.
- **Breakpoints and layout:** named breakpoints, container widths, grid columns and gutters.
- **Z-index:** named layers (dropdown, sticky, overlay, modal, toast).

## Component specification (what a component spec contains)
- Purpose and when to use / not use; anatomy (parts).
- Variants (type, emphasis, size) and states (see `interaction-and-states.md`).
- Content rules (label length, truncation, casing, icons).
- Behaviour (interaction, keyboard, validation, loading).
- Responsive behaviour.
- Accessibility requirements (name, role expectations, contrast, focus).
- Token usage; do/don't examples; related components.
Keep variants few; each added variant is long-term cost.

## Patterns and layout guidelines
- Document recurring solutions (e.g. "list page" skeleton, form layout, confirmation wording, empty states, filter behaviour, bulk actions, error handling).
- Define page templates as starting points, not rigid moulds.
- Define grid, spacing rhythm, content width, and responsive rules.

## Theming
**Principle: separate how to build a maintainable theme (this skill) from what the organisation's brand is (project documentation).** Never invent branding.

- Theme = a set of semantic token values (+ optionally component overrides, density, typography choices, logo and imagery).
- Support: brand colours, typography choices, logo usage, navigation/top bar appearance, component styling, light/dark themes, and variants (high contrast, density, white-label tenants).
- Implementation concept: tokens map to CSS variables or the framework's theme object; the implementation details belong to `frontend-development`. Framework theming (e.g. UI library theme providers, SCSS variables, design-token pipelines) should be used rather than overriding internal selectors.
- **Brand mapping:** from brand guidelines, derive semantic roles: primary action colour, accent, surfaces, status colours. Check brand colours against contrast requirements; adjust shades (not hue identity) to pass, and report conflicts to the user rather than silently deviating.
- **Dark mode:** not a simple inversion. Use dark neutral surfaces (not pure black by default), reduced saturation for accents, re-checked contrast, elevation via surface lightness, adjusted imagery/illustrations/shadows, respect system preference with a user override.
- **Density variants:** compact/comfortable/spacious as a spacing and control-height token set; useful in data-heavy apps.
- **When no brand guidance exists:** recommend a neutral, accessible direction suited to the application: restrained palette (neutral surfaces plus one accent plus status colours), a legible system or widely available typeface, modest radii and shadows. Present it as a proposal that can be replaced, with tokens centralised so rebranding is cheap. Enterprise tools usually favour calm, high-legibility styling; consumer products may carry more expressive identity.
- **When project design docs exist:** read and follow them first. Ask before deviating.

## Working with an existing system
1. Inventory current tokens, components, patterns and docs (source of truth may be code, a design tool file, or a wiki).
2. Identify gaps and inconsistencies (duplicate colours, ad hoc spacing, near-identical components).
3. Prefer incremental consolidation: introduce tokens for the most repeated values, converge variants gradually.
4. Reuse before adding; add new components or variants only when a real, repeated need exists.
5. Record decisions and deprecations.

## Governance (proportional to team size)
- Ownership and contribution process (propose, review, accept); versioning and changelog; deprecation policy and migration notes.
- Quality bar for new components: spec, accessibility check, states, responsive behaviour, tests, docs.
- Periodic audits for drift; usage examples in a living catalogue (e.g. a component explorer).
- Avoid heavy governance for small projects; a README and a few conventions may suffice.
