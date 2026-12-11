# Responsive and Accessible Design

Design-level guidance. Code techniques (media/container queries, ARIA, focus management)
belong to `frontend-development`.

## Responsive and adaptive design
Responsive design is not shrinking the desktop layout. Re-prioritise content and, where needed,
change the component or interaction model per screen class.

### Process
1. Rank content and actions by importance for each user task.
2. Define screen classes the product supports (typically compact/phone, medium/tablet, expanded/desktop, and wide); check actual usage devices if known.
3. Decide per component whether it reflows, collapses, transforms or is replaced.
4. Design for content extremes: long text, many items, zero items, large numbers, translations.
5. Prefer fluid layouts that adapt to content; add breakpoints where the design breaks, not at device names.
6. Consider context of use: phone in the field vs desktop at a desk; one-handed use; intermittent connectivity.

For the application shell (sidebar, topbar, page header, inset or floating canvas) per screen class, see `layout-architecture-and-shell-patterns.md` section 9.
| Component | Large screens | Small screens |
|---|---|---|
| Sidebar navigation | Persistent, collapsible | Drawer from a menu button, or bottom navigation for 3-5 key destinations |
| Top navigation | Horizontal items | Condensed with menu; keep search and key action accessible |
| Data table | Full columns, sortable | Priority columns with detail on tap; stacked key-value cards; horizontal scroll within a labelled region for wide, comparison-heavy data. Choose by whether users compare across rows |
| Cards grid | Multi-column | Single column or horizontal scroller (when browsing) |
| Forms | Multi-column for short related fields | Single column, full-width inputs, appropriate keyboards, sticky primary action |
| Dashboard | Multi-widget grid | Stacked in priority order; KPIs first; secondary widgets collapsed or in tabs |
| Master-detail | Side-by-side | List -> detail screen with back |
| Filters | Persistent panel or toolbar | Filter button opening a sheet/drawer; applied filters as chips |
| Modal | Centred dialog | Full-screen or bottom sheet |
| Tabs | Visible tab row | Scrollable tabs or a select when many |
| Charts | Full legend, annotations | Simplified, key series, tap for detail, table alternative |
| Multi-panel workspaces | Several panes | One pane at a time with navigation |
| Hover details | Tooltips | Tap/disclosure or inline text |

### Principles
- Touch-friendly controls: adequate size and spacing (about 44px recommended; WCAG 2.2 minimum 24px), primary actions within thumb reach, avoid close-together destructive targets.
- Avoid hover-only interactions; offer alternatives for touch and keyboard.
- Overflow and scrolling: avoid horizontal page scroll; scroll regions must be intentional, visible, and not nested without need; keep headers/actions reachable (sticky) without consuming too much space.
- Reading comfort: maintain line length; scale type with user settings; support zoom to 200%+ and reflow at narrow widths.
- Do not hide essential information or actions on small screens; relocate them. Hidden is not the same as secondary.
- Adaptive (distinct layouts/components per class) is justified when tasks or contexts differ; keep content, terminology and behaviour consistent across versions.
- Orientation: support portrait and landscape unless a task requires otherwise.
- Test with real content on real devices or emulation at representative widths (about 320, 375, 768, 1024, 1280, 1440+).

### Breakpoint strategy
Use a small set (3-5) of named breakpoints aligned to the design system; base them on content needs. Mobile-first is a good default; desktop-first can suit internal desktop tools, but still define the small-screen behaviour rather than ignoring it. Decide explicitly if a screen class is out of scope.

## Accessibility and inclusive design
Target WCAG 2.2 Level AA unless the project specifies otherwise. Accessibility is part of design from the start, not a final audit. Automated checks catch only a portion; manual testing with assistive technologies and expert review are needed for conformance claims.

### Design requirements
| Area | Design expectation |
|---|---|
| **Colour contrast** | Body text 4.5:1; large text 3:1; UI components, icons and focus indicators 3:1; check every theme and state, including disabled-looking text that still conveys content, text over images, and placeholder text |
| **Non-colour cues** | Status, errors, charts and selection use text, icons, patterns or shape in addition to colour; legends and direct labels for chart series |
| **Typography and readability** | Minimum comfortable body size (about 16px equivalent), relative units, adequate line height and spacing, left-aligned text for reading, avoid long all-caps or justified blocks, plain language |
| **Layout and structure** | Clear headings, grouped content, predictable positions of navigation and actions, consistent patterns |
| **Keyboard** | Visible focus order matches visual order; all functions operable; no traps; shortcuts do not break assistive tech |
| **Focus indicators** | Visible, at least 3:1, not obscured by sticky elements (WCAG 2.2) |
| **Target size** | At least 24x24 CSS px with spacing (AA); larger recommended |
| **Forms** | Visible labels, instructions before the field, clear required markers, errors that identify the field and fix, no reliance on placeholder, no unnecessary re-entry (WCAG 2.2) |
| **Navigation** | Consistent across pages, skip links, multiple ways to find content on larger sites, clear current location |
| **Dialogs and overlays** | Clear titles, dismissal paths, predictable focus return, no content that disappears before it can be read |
| **Motion** | Honour reduced motion; avoid auto-playing/moving content, or give pause/stop; no flashing above thresholds |
| **Time limits** | Warn and allow extension; preserve work |
| **Timeouts/auth** | Avoid cognitive-function tests as the only authentication method; support password managers and paste |
| **Errors** | Specific messages, suggestions, prevention for important data (review, confirm, undo) |
| **Content** | Alt text strategy for informative images; captions/transcripts for media; accessible chart alternatives (data table, summary) |
| **Text scaling and reflow** | Layouts survive 200% text size and 400% zoom at 320px width without loss |
| **Language and cognitive** | Consistent terms, short sentences, avoid unexplained abbreviations, support different literacy levels, avoid time pressure |
| **Input diversity** | Do not assume mouse, precise pointing or fast reaction; support voice, switch, screen magnification and keyboard |

Inclusive design extends beyond permanent disabilities to temporary and situational limits (bright sunlight, one hand, slow network, stress, non-native language). Design for the range.

### Review prompts
Can the primary task be completed using only a keyboard? At 200% zoom? Without seeing colour? With a screen reader announcing a meaningful name for every control? With reduced motion? With errors? If unsure, state what needs manual verification.
