# Visual Craft

Load this file when shaping the visual design of a new screen or application, when a review finds
that an interface "looks unprofessional" without an obvious reason, or when choosing how to apply
type, colour, spacing, surfaces and variants. `design-systems-and-theming.md` defines the tokens;
this file is about applying them well. Project brand rules and design documentation always win.

Labels follow `SKILL.md` section 2: Requirement, Convention, Context-dependent, Preference.
Numbers here are starting heuristics, not standards.

## 1. Set a visual direction before styling
For a new application or redesign, write a short direction first and check it against the brief:
- **Subject and audience:** what the product is, who uses it, how often, in what environment.
- **Primary job of the screen:** the one thing the user must achieve or notice.
- **Tone:** for operational and enterprise tools usually calm, precise and high-legibility; consumer
  or marketing surfaces may carry more expressive identity. (Context-dependent)
- **Colour roles:** 4-6 named roles (neutral surface, text, border, primary action, accent, status set).
- **Type roles:** family or families and their jobs (headings, body, labels, numbers).
- **Density:** compact, comfortable or spacious, chosen from the users' tasks and data volume.
- **One distinctive element:** spend boldness in one place (a header treatment, a key visual, a
  signature colour use); keep everything around it quiet and disciplined. (Preference)

Then review the direction: if a choice is the default you would make for any similar product rather
than one made for this subject and these users, revise it and say why. Where the brief or brand fixes
a direction, follow it exactly.

## 2. Hierarchy toolkit
Hierarchy comes from a few levers used deliberately: size, weight, contrast, position, space and,
last, colour.
- Use the fewest levers that make the order obvious; stacking all of them creates noise. (Convention)
- **One primary action per view or region,** visually strongest; secondary actions subordinate;
  tertiary actions as quiet text or menu items. (Convention)
- Destructive actions use the danger style and sit apart from the primary action, but are not the
  most prominent element unless deletion is the purpose of the screen. (Convention)
- Squint test: blur the screen mentally or literally; the most important element and the primary
  action should still stand out.

## 3. Typography in practice
- One family is usually enough for an application; if two, give them clearly different roles
  (for example headings and body), never two similar families. (Preference)
- Keep a small scale (about 5-8 sizes) and few weights: regular for body, medium for labels,
  semibold or bold for headings. Weight and size should agree. (Convention)
- **Sentence case** for headings, labels, buttons and menu items; it reads faster and avoids
  inconsistent title casing. Avoid all-caps labels except very short tags. (Convention)
- Comfortable line length for reading text (about 45-80 characters); body line-height about 1.4-1.6;
  heading line-height tighter. (Convention)
- **Numbers in data:** right-align numeric columns, use tabular (fixed-width) figures so digits line
  up and do not shift while updating, align decimals, and keep units in the header rather than every
  cell. (Convention)
- Prefer wrapping to truncation; when truncating, show the full text on focus and hover, and never
  truncate the part that distinguishes items (for example the end of a long code). (Requirement for
  essential text)
- Do not highlight a single word in a heading with a different colour or style unless it carries
  meaning; it is decoration that competes with real emphasis. (Preference)

## 4. Colour application
- **Neutral majority:** most of the interface is neutral surfaces and text; the accent is used
  sparingly for primary actions, selection and the few things that must draw the eye. A useful
  heuristic: if more than about a tenth of the screen is accent colour, it no longer signals
  anything. (Preference)
- **One meaning per colour,** everywhere in the product: status colours only for status, the
  primary colour only for primary action and selection, never both decoration and meaning. (Convention)
- **Paired roles:** every background role has a defined foreground ("on") role, for example text on
  primary, text on surface, muted text on surface, so contrast is checked once per pair and holds in
  every theme. (Convention; contrast itself is a Requirement)
- Avoid low-contrast grey-on-grey for anything users must read or operate, including placeholder,
  disabled-looking secondary text and borders that separate inputs. (Requirement where it fails
  WCAG contrast)
- Design light and dark themes together, from the same semantic roles; see
  `design-systems-and-theming.md` for dark-mode rules. (Convention)
- When there is no brand, choose a calm neutral base and one accent suited to the subject, and state
  it as a replaceable proposal; do not reach for whatever accent is fashionable. (Convention)

## 5. Spacing, alignment and rhythm
- Use the spacing scale only; ad hoc values are the most common source of visual untidiness. (Convention)
- **Proximity encodes grouping:** space inside a group is smaller than space between groups; a label
  is closer to its field than to the previous field. (Convention)
- Consistent padding per component class (all cards, all dialogs, all table cells). (Convention)
- Align to shared edges and a grid; every element should line up with something. Left-align text,
  labels and form fields in left-to-right languages; right-align numbers; avoid centred body text in
  applications. (Convention)
- Keep a consistent vertical rhythm between sections of a page and between pages of the same type.

## 6. Surfaces, borders and elevation
- Separate with whitespace first, then a subtle border or background change, and shadows last;
  each step adds weight. (Preference)
- Elevation means layering (menus, dialogs, sticky areas), not importance; keep a few levels and use
  them consistently. (Convention)
- Not every group needs a card. A page of identical cards with the same radius and shadow hides
  hierarchy; use cards for distinct, separable items, and plain sections for the rest. (Convention)
- Radius by component class (controls, containers, overlays), from the token scale; radius is tone,
  so keep it consistent rather than mixing sharp and round at random. (Preference)

## 7. Variants and emphasis
- Define variants by **intent and emphasis**, not by look: for example primary (filled), secondary
  (outlined or tonal), tertiary (text only), and danger. Map each intent to one visual treatment and
  use it everywhere. (Convention)
- Keep variants few; each one is long-term cost and a new decision for every designer and developer.
- States (hover, focus, pressed, selected, disabled) look consistent across variants and components;
  see `interaction-and-states.md`. (Requirement for focus visibility)
- Use the same names for variants in design files, documentation and code.

## 8. Icons and imagery
- One icon set with a consistent style (stroke weight, corner treatment, grid). (Convention)
- Icon size follows the text it sits beside; keep a small set of icon sizes per context.
- In data-heavy and enterprise tools, pair icons with text labels except for universally understood
  actions (close, search) and dense toolbars where a tooltip and accessible name are provided. (Convention)
- Do not use emoji as interface icons, and do not put a decorative icon on every list item or heading.
- Use real content and real data in designs; placeholder imagery and lorem ipsum hide layout problems.

## 9. Motion
Follow `interaction-and-states.md` for durations, easing and reduced motion. In addition:
- Motion answers a user's action (open, expand, confirm, move) and shows what changed. (Convention)
- Avoid ambient motion: entrance animations on every section and hover lifts on every card add
  noise and slow expert users. (Preference)

## 10. Structure must carry information
Borders, dividers, numbering, labels above sections and badges should encode something true about
the content. Numbered markers belong to real sequences (steps, rankings, timelines); a label above a
heading should add information the heading does not already give. Remove structure that only
decorates. (Convention)

## 11. Tells of generic, template-like interfaces
Check reviews and new designs for these defaults; each is acceptable when chosen for a reason, but
together they make an interface feel generated rather than designed:
- Everything in identical rounded cards with the same soft shadow, regardless of hierarchy.
- Gradient washes and glows used as decoration.
- A small all-caps label above every heading; metadata strings joined with dots; arrows appended
  to every link and button.
- One word in each heading highlighted in a different colour or weight.
- A dashboard of KPI cards plus a chart as the default answer for every landing page, whatever the
  users' task.
- Fade-and-slide entrance on every section; hover animation on every card.
- Decorative icons on every item; emoji as icons.
- Accent colour on many unrelated elements, so nothing stands out.

## 12. Visual polish review
Before finalising, check:
- The primary task and primary action are the most prominent things on the screen.
- Only scale values are used for spacing, type, radius and elevation.
- Each colour has one meaning; contrast pairs pass in every theme.
- Text and numbers align correctly; numeric columns use tabular figures.
- Similar things look and behave the same across pages (variants, states, icons, empty states).
- Nothing decorative remains that carries no meaning (remove one more element if in doubt).
- The design uses real content, including long names, large numbers and empty and error states.
