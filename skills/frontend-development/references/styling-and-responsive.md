# Styling and Responsive Implementation

Visual decisions (palette, scale, typography choices, token definitions, theming governance)
belong to `ui-ux-and-design-systems`. This file covers how to implement styling in code.

## Choose the approach the project already uses
Common approaches: plain CSS / preprocessors (Sass, Less), CSS Modules, framework-scoped styles (Vue/Svelte/Angular component styles, Blazor CSS isolation), utility-first (Tailwind), CSS-in-JS (styled-components, Emotion, vanilla-extract), library theming (MUI, Fluent...).
- Use one primary methodology per project. Mixing needs a clear reason (e.g. utilities plus a few scoped styles is normal; three competing systems is not).
- New greenfield: prefer scoped styles or CSS Modules or utility-first, with CSS variables for tokens. Runtime CSS-in-JS has performance and SSR costs; weigh them.

## Organisation
- Global layer: reset/normalise, root variables, base typography, utility classes. Small and stable.
- Component layer: styles co-located with the component.
- Avoid page-level stylesheets that reach into components.
- Keep one source of truth for values: use tokens/variables rather than repeating literals (colours, spacing, radii, shadows, z-index, breakpoints).
- Maintain a z-index scale and avoid ad hoc `9999`.

## Naming
- Follow the project. If none: BEM (`block__element--modifier`) for global CSS; short semantic names inside scoped/module CSS; no names based on appearance (`.red-box`) or position.
- Prefix or namespace shared utility classes. State classes via attributes or modifiers (`[aria-expanded="true"]`, `.is-active`).

## Specificity and cascade
- Keep specificity low and flat: class selectors, avoid IDs and deep descendant chains, avoid `!important` (acceptable only for utilities or to defeat third-party inline styles, documented).
- Understand source order, `@layer`, `:where()` (zero specificity) and `:is()`. Cascade layers help order reset < library < components < utilities.
- Debug with browser devtools "Computed" and "Styles" panes before adding more overrides.
- Avoid styling by tag in components; avoid depending on DOM depth.

## Modern CSS capabilities (check browser support targets first)
- Custom properties (CSS variables): runtime theming, component APIs.
- Flexbox for one-dimensional layout; Grid for two-dimensional; `gap` for spacing; `minmax`, `auto-fit/auto-fill`, `clamp()`.
- Logical properties (`margin-inline`, `padding-block`, `inset`) for RTL/i18n readiness.
- Container queries for component-level responsiveness; `:has()`, `aspect-ratio`, `subgrid`, `@layer`, nesting, `color-mix()`: confirm support against the project's browserslist and use progressive enhancement or fallbacks.
- `prefers-color-scheme`, `prefers-reduced-motion`, `prefers-contrast`, `forced-colors` media features.

## Units
- `rem` for typography and spacing that should scale with user font settings; `em` for component-relative sizing; `%`/`fr`/`ch` for fluid layout; `px` for hairlines and borders; `vw/vh` with care (use `dvh`/`svh` where mobile browser UI matters).
- Never disable user zoom or fix text in `px` that blocks scaling.
- Fluid type/spacing with `clamp(min, preferred, max)`.

## Typography implementation
- Set base font size on root to the default (do not shrink below the user's setting); line-height unitless.
- Font loading: `font-display: swap` (or `optional`), preload critical fonts, subset, prefer WOFF2/variable fonts, system font stack as fallback.
- Limit font families and weights loaded.

## Theming and dark mode
- Implement themes by swapping CSS variables on a root attribute/class (`[data-theme="dark"]`), with `prefers-color-scheme` as default and a user override persisted.
- Reference semantic variables (`--color-surface`, `--color-text`) in components, not raw palette values.
- Avoid flash of wrong theme: set theme before first paint (small inline script or SSR cookie).
- Verify contrast in every theme; test images/icons/shadows/borders in dark mode; set `color-scheme` so native controls adapt.
- For UI libraries, use their theme provider and map project tokens into it.

## Avoiding duplicate and conflicting styles
- Search for existing classes/utilities/components before adding.
- Remove dead CSS when you remove its component; use unused-CSS tooling carefully (dynamic classes).
- Do not copy-paste blocks; extract a variable, mixin, utility or component when the same declarations recur and mean the same thing.

---

## Responsive implementation
Responsive means preserving usability and content priority, not shrinking the desktop layout.

### Approach
- **Mobile-first** (`min-width` queries) is a sound default; match the project if it is desktop-first.
- Prefer **intrinsic/fluid layouts** (Grid/Flex wrapping, `minmax`, `clamp`) that adapt without many breakpoints; add breakpoints where content breaks, not at fixed device names.
- Use the project's breakpoint tokens. Typical ranges (illustrative): small <640px, medium 640-1024px, large >1024px.
- Container queries for reusable components placed in varying-width regions.
- Test real widths: ~320px, 375, 768, 1024, 1280, 1440+, and zoom to 200-400%, landscape, and large text settings.
- Include `<meta name="viewport" content="width=device-width, initial-scale=1">`.

### Interaction and touch
- Touch targets at least about 44x44 CSS px (WCAG 2.2 minimum is 24x24 with spacing; 44 is the common comfortable target).
- Do not depend on hover; provide focus and tap equivalents. Use `@media (hover: hover) and (pointer: fine)` for hover-only enhancements.
- Avoid fixed-height containers that clip text; avoid `100vh` traps on mobile.
- Respect safe areas (`env(safe-area-inset-*)`) for fixed bars on notched devices.

### Overflow and scrolling
- Prevent unintended horizontal page scroll: check long words (`overflow-wrap: anywhere`), wide media (`max-width: 100%`), fixed widths, and `min-width: 0` on flex/grid children that must shrink.
- Scroll within a labelled, focusable region when content must be wide (tables, code), not the whole page.
- Avoid nested scroll areas where possible; keep scroll containers keyboard accessible.

### Common patterns
- **Navigation:** collapse to disclosure/drawer on small screens, using a button with `aria-expanded`; keep primary actions reachable; do not hide essential navigation without an alternative.
- **Tables/data grids:** options by context: horizontal scroll in a labelled region; stacked card/definition layout per row; column prioritisation/hiding with a way to reveal; summary rows with drill-down. Keep header associations for accessibility.
- **Forms:** single column on small screens; correct `type`, `inputmode`, `autocomplete`; full-width controls; sticky/visible primary action; avoid horizontal field groups that crush.
- **Dashboards:** reflow cards by priority; collapse secondary widgets; charts need responsive sizing and legible labels, with a fallback summary/table.
- **Content containers:** max line length around 60-80ch for reading text; consistent gutters; images and media with intrinsic ratios.
- **Adaptive vs fluid:** fluid by default; use adaptive (distinct layouts per breakpoint, or different components) when interaction models truly differ, and keep logic shared so behaviours do not diverge.
- Do not hide content with `display:none` for mobile when it contains essential information; also avoid loading hidden heavy content unnecessarily.

### Images and media
- `srcset`/`sizes` or framework image components; explicit `width`/`height` or `aspect-ratio` to avoid layout shift; `loading="lazy"` for below-the-fold images.
