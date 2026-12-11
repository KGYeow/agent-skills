# Application-Type and Page-Type Aware Design

Identify both the application type and the page type before choosing layout and components.
Shell-level layout (sidebar, topbar, canvas) per application type: see `layout-architecture-and-shell-patterns.md`. Lists are illustrative. Mixed products (e.g. an ERP with dashboards and a self-service portal) apply
different approaches per area, while sharing one design system.

## Application types
| Type | Typical priorities | Typical patterns | Watch out for |
|---|---|---|---|
| **ERP / back-office** | Information density, efficient data entry, consistent navigation, operational speed, auditability | Left sidebar or module menu, dense tables with filters, master-detail, keyboard-friendly forms, bulk actions, status workflows | Over-simplified consumer style; deep menus; slow multi-page data entry |
| **Management dashboard** | At-a-glance KPIs, comparison, trends, drill-down, decision speed | KPI cards, charts with clear context (period, target, delta), filter bar, drill-through links | Decorative charts, too many widgets, no baseline/target, colour-only meaning |
| **BI / analytics / reporting** | Exploration, filters, slice/dice, reproducibility, export | Filter panes, linked visuals, tables with totals, saved views, scheduled/export controls | Chart type misuse, unlabeled units/periods, unclear data freshness |
| **CRM** | Fast lookup, relationship context, activity history, pipeline progress | Record pages with summary + timeline, kanban/pipeline, quick-add, global search | Burying activity and next actions; slow logging of interactions |
| **Admin portal** | Control, safety, clarity of effect, permission awareness | Settings groups, user/role tables, permission matrices, audit logs, confirmations | Risky actions too easy; unclear scope of changes |
| **Internal business app** | Efficiency over novelty; learnable; matches how staff work | Task-focused screens, clear status, minimal clicks | Over-design; ignoring training and expert shortcuts |
| **Employee self-service** | Simplicity, clarity, occasional users, trust | Task-oriented home (what can I do), simple navigation, guided forms, plain-language status, clear instructions | Jargon, exposing system complexity, hard-to-find common tasks |
| **Workflow / approval** | Status clarity, next action, accountability | Inbox/queue, request detail with decision bar, approval timeline, comments, delegate/reassign | Hiding what is needed to decide; unclear who is responsible |
| **Inventory / asset mgmt** | Quick search/scan, status, location, bulk operations | Searchable tables, detail with history, scanning-friendly inputs, filters by status/location | Poor mobile/handheld support where staff are in the field |
| **Project management** | Overview of progress, ownership, dates, flexible views | List/board/timeline/calendar views, filters, detail drawer | View overload, ambiguous status semantics |
| **E-commerce** | Discovery, trust, conversion, mobile-first | Search/browse/filter, product cards or lists, clear price/availability, simple checkout | Distractions in checkout; hidden costs; weak product comparison |
| **CMS** | Author efficiency, content structure, preview, publishing control | Content lists, structured editors, preview, draft/publish states, media library | Editor complexity; unclear publication status |
| **Public website** | Clarity of message, trust, discoverability, speed, SEO, broad accessibility | Clear header/navigation, scannable content, strong calls to action, footer navigation | Ambiguous navigation, carousels hiding key content, heavy media |
| **SaaS product** | Onboarding, activation, discoverability, scale from novice to expert | Guided setup, empty states with next steps, settings and billing areas, in-app help | Feature sprawl; no onboarding; inconsistent modules |
| **Mobile-oriented web app** | Thumb reach, minimal input, short sessions, connectivity | Bottom navigation or simple top bar, single-column tasks, large targets, offline-aware messaging | Desktop patterns squeezed down |
| **Data-intensive tool** | Scanning, comparing, speed, precision | See `data-heavy-and-enterprise.md` | Cards where tables serve better |

### Information density guide (Context-dependent)
- **High (expert, daily use):** compact rows, smaller controls, more columns, persistent filters. Keep readable type and touch alternatives; offer a density toggle if users vary.
- **Medium (mixed users):** balanced spacing, progressive disclosure for advanced options.
- **Low (occasional/public users):** generous spacing, fewer choices per screen, guided flow.

## Page types
For each page, define the primary task, the primary action, and what is secondary.

| Page | Primary purpose | Recommended elements | Notes |
|---|---|---|---|
| **Landing** | Communicate value, drive one main action | Hero with clear headline + CTA, benefits, proof, secondary CTA, footer | One primary CTA; avoid carousels that hide key content |
| **Login / auth** | Get a user in quickly and safely | Minimal form, labelled fields, show/hide password, clear errors, recovery links, SSO options | Do not block paste or password managers; neutral error wording; support MFA clearly |
| **Dashboard** | Monitor status and spot what needs attention | Top KPIs, trends, exceptions/alerts, shortcuts, filters for period/scope | Prioritise actionable info; show last updated; allow drill-down |
| **Overview / home** | Orient and route | Summary cards, recent items, tasks waiting, quick actions | Personalise to role if possible |
| **Listing** | Find and act on records | Page header + primary action, search, filters, sort, pagination or infinite scroll, bulk actions, row actions | Persist filters; show result counts; design no-results |
| **Data table page** | Scan, compare, edit many rows | Sticky header, column controls, sorting, filtering, totals, inline edit, export | See `data-heavy-and-enterprise.md` |
| **Detail** | Understand one record and act on it | Header with identity + status + key actions, summary panel, tabbed or sectioned details, related records, activity timeline | Put most-used info above the fold; separate read from edit clearly |
| **Create / edit form** | Capture accurate data with minimum effort | Logical groups, clear labels, appropriate inputs, inline validation, helper text, sticky submit/cancel | Single column by default; mark required; save drafts for long forms |
| **Multi-step workflow** | Guide a complex or sequential process | Stepper/progress, per-step validation, back/next, summary/review step, save and resume | Use only when steps are truly sequential or too long for one page |
| **Approval** | Decide with full context | Request summary, attachments, history, decision bar (approve/reject/return) with required comment on reject | Make consequence and next step clear |
| **Settings** | Configure with confidence | Grouped sections, left sub-nav or tabs, immediate vs saved indicators, descriptions, reset | Say when changes apply; protect dangerous settings |
| **Profile** | View/manage personal info | Identity header, editable sections, security, preferences | Separate personal from system-managed fields |
| **Reporting** | Produce and consume reports | Parameters panel, preview, export/schedule, saved reports | Show applied filters in the output; units and period explicit |
| **Analytics** | Explore trends | Interactive charts, comparative filters, annotations, drill-down, table fallback | Offer a data table equivalent for accessibility |
| **Search results** | Help find the right thing | Query shown, result count, relevance ordering, facets, snippets, spelling suggestions | Design zero-results with alternatives |
| **Administration** | Manage users, roles, config | Tables + detail panels, role/permission matrices, audit trail | Show scope/impact; confirm destructive actions |
| **Empty state** | Turn "nothing here" into a next step | Short explanation, primary action, optional illustration/help link | Differentiate first-use empty vs no-results vs no-permission |
| **Error page** | Help users recover | Plain explanation, what happened, what to do, links home/back/support, reference ID if useful | Match tone to severity; never blame users |
| **Help / docs** | Answer questions quickly | Search, categories, scannable articles, contextual links, contact fallback | Keep content close to where help is needed |

## Applying the choice
- Do not force every page into one template to look uniform. Consistency comes from shared components, spacing, language and behaviours.
- A single application may have a dense data page next to a spacious self-service page; keep tokens and component behaviour shared.
- When type or page type is unclear, state the assumed type and ask only if the answer would change the design materially.
