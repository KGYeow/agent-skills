# Accessibility Implementation

Target WCAG 2.2 Level AA unless the project specifies another level or standard (e.g. EN 301 549,
Section 508, ADA). Automated tools catch only part of the issues; full conformance requires
manual testing with assistive technologies and expert review. State this limit when asked about compliance.

## Principles
1. **Native HTML first.** A `<button>`, `<a>`, `<input>`, `<select>`, `<dialog>`, `<details>` gives role, keyboard, focus and semantics for free.
2. **No ARIA is better than bad ARIA.** ARIA changes semantics only; it adds no behaviour. Use it to fill gaps native HTML cannot, and implement the keyboard behaviour it promises.
3. Build accessibility in from the start; retrofitting costs more.

## Semantic structure
- Landmarks: `<header>`, `<nav>` (label if multiple), `<main>` (one), `<aside>`, `<footer>`, `<form>`/`<section>` with accessible names when they are landmarks.
- Headings form a logical outline (one `<h1>` per page/view; no skipped levels for styling; style with CSS instead).
- Lists for lists, tables for tabular data (`<th scope>`, `<caption>`), `<button>` for actions, `<a href>` for navigation. Do not use `div`/`span` with click handlers.
- Set `<html lang>` and mark language changes. Unique, descriptive `<title>`, updated on SPA route changes.
- Provide a "skip to main content" link.

## Names, labels and text alternatives
- Every control has an accessible name: visible `<label for>` preferred; else `aria-label`/`aria-labelledby`. The visible text should be contained in the accessible name (label-in-name).
- Images: meaningful `alt`; `alt=""` for decorative; icons-only buttons need an accessible name; hide decorative SVGs (`aria-hidden="true"`, `focusable="false"`).
- Link text understandable out of context; avoid "click here". Distinguish identical link texts via context.
- Do not convey information by colour, shape, or position alone.

## Keyboard
- All functionality operable by keyboard, in a logical order matching visual order (DOM order, not positive `tabindex`).
- `tabindex="0"` to add to tab order only when needed; `-1` for programmatic focus; never positive values.
- Visible focus indicator with sufficient contrast (do not `outline: none` without a replacement; prefer `:focus-visible`). Focus not obscured by sticky headers (WCAG 2.2).
- No keyboard traps (except intentional modal containment with escape).
- Custom widgets follow the WAI-ARIA Authoring Practices keyboard patterns (arrows within tabs/menus/listbox/radiogroup, Home/End, Escape to close, Enter/Space to activate).
- Pointer gestures (drag, multi-finger, path-based) need single-pointer alternatives (WCAG 2.2 dragging movements).

## Focus management
- On SPA navigation, move focus to the new view's heading or main container and announce the change.
- Opening a dialog: focus moves inside (first meaningful control or the dialog); closing returns focus to the trigger.
- Removing the focused element (delete row, close toast) moves focus to a sensible neighbour.
- Do not steal focus on load or on async updates unless the user triggered it.

## Dialogs, menus and widgets
- **Modal dialog:** prefer native `<dialog>` with `showModal()` (provides focus containment, `Esc`, backdrop inertness) or a vetted library (Radix, Headless UI, library dialogs). Needs accessible name (`aria-labelledby`), `aria-modal` where not native, background inert, scroll lock, return focus.
- **Menus:** Do not use `role="menu"` for site navigation; use a list of links in `<nav>` (optionally a disclosure button with `aria-expanded`). Use `role="menu"` only for application-style action menus with full arrow-key support.
- **Tabs, accordions, comboboxes, tooltips, listboxes, trees:** use vetted accessible components from the project's library or headless primitives; implementing from scratch is error-prone.
- **Tooltips:** accessible via focus, dismissible, hoverable, not the sole carrier of essential information.
- **Disclosure:** `<button aria-expanded aria-controls>`.
- **Toggle buttons:** `aria-pressed`; **current item:** `aria-current`; **selected:** `aria-selected` in composite widgets.

## Forms
- Labels, instructions, required state, input purpose (`autocomplete`) per WCAG 1.3.5, grouping with `fieldset/legend`.
- Errors: identify the field, describe the problem and fix in text, link with `aria-describedby`, set `aria-invalid`; announce via focus management or `role="alert"`/`aria-live`. Avoid placeholder-only labels.
- Do not rely on colour for error state; avoid disabling submit as the only error feedback.
- Do not require re-entering information already provided in the same process (WCAG 2.2 redundant entry); provide accessible authentication alternatives (no cognitive function test only).

## Dynamic content and announcements
- Live regions (`aria-live="polite"` for status, `role="alert"` for urgent) must exist in the DOM *before* content changes. Keep messages short; avoid over-announcing.
- Loading: `aria-busy` on regions, textual status; skeletons need an announced loading status.
- Toasts: reachable, long enough to read, not the only way to get critical information, dismissible.

## Visual: contrast, zoom, motion
- Contrast: text 4.5:1 (3:1 for large text), UI components and meaningful graphics 3:1, focus indicators 3:1.
- Support zoom to 200% (text resize) and 400% reflow at 320 CSS px without two-dimensional scrolling (except data tables, maps). Use relative units; do not block zoom.
- Text spacing overrides should not break layout; avoid fixed-height text containers.
- Respect `prefers-reduced-motion` (remove or reduce parallax, auto-play, large transitions); no flashing more than 3 times per second; provide pause/stop for moving/auto-updating content.
- Support `forced-colors` (Windows High Contrast): do not rely on background images or box-shadow for essential indicators; use borders/outlines.
- Target size at least 24x24 CSS px (WCAG 2.2 AA minimum), bigger is better.
- Media: captions, transcripts, no autoplay with audio, accessible controls.

## Testing accessibility
1. Lint: `eslint-plugin-jsx-a11y`, Angular template a11y rules, `vue-a11y` equivalents.
2. Automated: axe-core (via jest-axe, vitest-axe, `@axe-core/playwright`, Cypress axe), Lighthouse, pa11y; run in CI on key pages/states.
3. Manual: keyboard-only pass; zoom to 200%/400%; screen reader spot-check (NVDA/JAWS on Windows, VoiceOver on macOS/iOS, TalkBack on Android); test with reduced motion and forced colours.
4. Test with real states: errors, dialogs open, loading, empty.
Test queries by role/label (Testing Library) double as accessibility checks.

## Common defects to flag
Clickable `div`s, missing labels, removed focus outlines, insufficient contrast, ARIA roles without keyboard support, wrong or duplicated ids in `aria-labelledby`, modal without focus trap/return, focus lost on route change, colour-only error state, auto-moving content with no pause.
