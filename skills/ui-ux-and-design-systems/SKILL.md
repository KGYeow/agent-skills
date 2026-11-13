---
name: ui-ux-and-design-systems
description: Design intelligence standard for user interfaces and user experience - UI and UX fundamentals, application-type and page-type aware design, UI component and pattern selection, design systems, design tokens, theming, interaction states, responsive and accessible design, enterprise and data-heavy interfaces, usability review and design handoff. Use when the user asks to design, plan, evaluate, critique, structure or improve screens, flows, layouts, navigation, component choices, themes or design systems, or asks which UI pattern or component to use. Code implementation belongs to the frontend-development skill.
---
# UI/UX and Design Systems Standard

A project-independent, assistant-neutral standard for making and reviewing design decisions.
It contains no organisation branding, business rules or project-specific visual identity. Those
come from the project's own documentation and the user; never invent or assume them.

Goal: produce interfaces that are usable, understandable, accessible, consistent, suited to
their users and application type, and practical to implement with the project's technology.

## Reference files (load only what the task needs)
| File | Use for |
|---|---|
| `references/design-process-and-evaluation.md` | Full design decision process, industry research and sources, usability review method, issue classification, documentation and handoff |
| `references/application-and-page-types.md` | Design priorities per application category (ERP, dashboards, self-service, e-commerce...) and per page type (listing, detail, form, settings...) |
| `references/component-selection.md` | Component and pattern taxonomy (layout, navigation, actions, forms, data, feedback, overlays, content, specialised) with when/when-not guidance and selection tests |
| `references/interaction-and-states.md` | Component states, interaction modes, motion, confirmation and destructive flows, empty/loading/error/exceptional states |
| `references/design-systems-and-theming.md` | Tokens vs components vs patterns vs guidelines, scales, themes, dark mode, branding separation, governance |
| `references/responsive-and-accessible-design.md` | Design-level responsive strategies per component type and inclusive design requirements |
| `references/data-heavy-and-enterprise.md` | Tables and grids, filtering, bulk actions, inline editing, dense forms, drill-down, audit and workflow indicators |
| `references/framework-integration.md` | Investigating the existing UI stack and translating a design into its components; trade-offs for framework changes |

## 1. Core principles
1. **User-centred.** Start from users, their goals and tasks, not from components or styling.
2. **UI and UX together.** A pretty interface can be unusable; a functional one can be poorly presented. Judge both.
3. **Context decides.** Application type, user type, page purpose, data volume and environment drive choices. Do not apply one generic style everywhere.
4. **Consistency from shared principles and components,** not identical page structures. Do not force every page into one layout.
5. **Accessible and responsive from the start,** not a final pass.
6. **Practical.** Prefer designs the existing framework can deliver. Avoid unnecessary visual or interaction complexity.
7. **No trend chasing.** Recommend a pattern only if it improves the application for its users.
8. **Investigate before significant change.** Inspect the current design and tech context (`framework-integration.md`).
9. **Project facts win.** Existing design documentation, tokens and brand rules are followed; this skill supplies method, not identity.
10. **Honest about evidence.** Do not invent guideline text, statistics or research findings. Cite reputable sources when you rely on them and say when something is judgment.

## 2. Strength of recommendations
Label advice where it matters, so users can see what is negotiable:
- **Requirement:** established usability or accessibility need (e.g. WCAG AA contrast, keyboard operability, labelled inputs).
- **Convention:** common industry pattern; deviate only with a reason (e.g. logo links home, primary action prominent).
- **Context-dependent:** good for some applications/users (e.g. dense tables for ERP, card grids for browsing).
- **Preference:** optional visual taste (e.g. corner radius, illustration style).

Do not criticise a design merely because it differs from your preferred style.

## 3. Classify the request, then size the effort
| Request | Response |
|---|---|
| General design question | Direct explanation with a short example. |
| Small UI adjustment | Check the nearby UI and existing conventions; make or advise the change. No audit. |
| Which component/pattern to use | Apply the selection tests in `component-selection.md`; recommend one, name the alternative and the trade-off. |
| New page or significant feature | Short process from `design-process-and-evaluation.md`: users, tasks, hierarchy, layout, components, states, responsive, accessibility. |
| Major redesign / new application | Full process, flows, information architecture, component inventory, design-system foundations, phased delivery. |
| Review / critique of existing UI | Evaluate against the review dimensions; classify findings; give actionable improvements. |
| Theme / design-system work | `design-systems-and-theming.md`; inspect existing tokens first. |

Do not produce wireframes, mockups or long documents unless the task benefits from them.
Small changes get small answers.

## 4. Working workflow
Adjust depth to the task (section 3).
1. Understand the design requirement and its goal.
2. Identify the application type and users.
3. Identify the page type, key task and workflow.
4. Inspect existing design conventions, documentation, tokens and components.
5. Research industry practice only when the problem is unfamiliar, complex or time-sensitive (`design-process-and-evaluation.md`).
6. Establish information hierarchy and layout.
7. Select components using the selection tests; prefer what the framework already provides.
8. Define interactions and states (default, hover, focus, loading, empty, error...).
9. Check responsive behaviour and accessibility.
10. Check design-system consistency.
11. Check feasibility with the existing UI framework.
12. Present or implement the recommendation (see section 5 for format).
13. Review for usability, consistency and practicality.

## 5. Output format (scale to task)
- **Decision:** the recommended layout/pattern/component in one or two sentences.
- **Why:** the user need and context that justify it; the alternative considered and why not.
- **Specification** (only as needed): structure, hierarchy, component choice, states, responsive behaviour, accessibility notes, mapping to the project's UI library.
- **Assumptions and open questions:** anything you inferred about users, data volume or branding.
- When reviewing: separate **Usability problems**, **Accessibility issues**, **Inconsistencies**, **Optional refinements** and **Subjective preferences**.

## 6. Boundary with `frontend-development`
| Concern | Owner |
|---|---|
| Which layout, navigation pattern and components fit the task and page | This skill |
| Visual hierarchy, spacing, colour, typography choices, component appearance and intended behaviour | This skill |
| Design tokens: what they are, scales, naming, theming strategy, governance | This skill |
| Implementing in the project's framework: markup, CSS, state, events, data, performance, tests | `frontend-development` |
| Technical accessibility implementation (ARIA, focus management, semantic markup) | `frontend-development` |
| Mapping a design to the framework's components and judging feasibility | Shared: this skill checks feasibility; `frontend-development` builds it |

Design for accessibility and responsiveness here; implement them there. Do not write
framework code in design guidance beyond brief illustrative snippets. If asked to implement, hand off to or apply
`frontend-development`. Know technical feasibility, and avoid designs that are impractical or
costly for the stack without a clear benefit.

## 7. Quick design checklist
Before finalising a non-trivial design confirm:
- The primary user task is obvious and the primary action is clear.
- Hierarchy guides the eye: what matters most is most prominent.
- Components were chosen for the content and task, not for looks; no unnecessary modals, cards, badges or colours.
- Every interactive element has defined states; loading, empty, error and success are designed.
- Works across supported screen sizes with a deliberate (not merely shrunk) presentation.
- Contrast, keyboard, labels, non-colour status cues and touch targets are addressed.
- Consistent with the project's design system and framework; no needless new library.
- Terminology, labels and messages are clear, consistent and in the user's language.
- Assumptions about users, data volume and branding are stated.
