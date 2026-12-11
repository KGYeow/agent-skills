# Design Process, Research, Evaluation and Handoff

## UI and UX fundamentals (what to reason about)
**UI:** visual hierarchy, typography, colour, spacing and alignment, layout composition, shape and consistency, icons and imagery, contrast, emphasis, component appearance, responsive presentation, interaction states.
**UX:** user goals and expectations, journeys and task flows, information architecture, navigation, interaction design, usability, cognitive load, feedback and affordances, error prevention and recovery, learnability and consistency, accessibility, user efficiency.

Balance four forces: visual quality, usability, business requirements, technical feasibility.

### Durable principles (Requirement/Convention level)
- **Visibility of system status:** always show what is happening (loading, saved, failed).
- **Match with the real world:** use the users' words, not system jargon or database names.
- **User control and freedom:** undo, cancel, back; easy exits.
- **Consistency and standards:** same thing looks and behaves the same; follow platform conventions.
- **Error prevention** over error messages: constraints, defaults, confirmations for destructive actions.
- **Recognition over recall:** show options and context rather than forcing memory.
- **Flexibility and efficiency:** shortcuts and bulk paths for experts without burdening novices.
- **Minimalist design:** every extra element competes with the important ones; remove what does not serve the task.
- **Help users recover:** plain-language errors that say what happened and how to fix it.
- **Hierarchy and proximity:** group related items; use size, weight, contrast and position to rank importance; whitespace separates groups.
- **Fitts's and Hick's laws in practice:** large, near targets for frequent actions; limit simultaneous choices or chunk them.
- **Progressive disclosure:** show the common first, reveal advanced on demand, but never hide what users must compare or need to decide.
- **Cognitive load:** reduce the number of decisions, remembered items and visual noise per screen.

## Design decision process (new page, feature or application)
1. **Purpose:** what business or user goal does this serve? What does success look like?
2. **Users:** roles, expertise, frequency of use, devices, environment (desk, field, public), accessibility needs, language.
3. **Tasks:** top 3-5 tasks in priority order; frequency and criticality of each; the happy path and main exceptions.
4. **Page type:** identify (see `application-and-page-types.md`).
5. **Information hierarchy:** what must be seen first, what compared, what is secondary, what can be hidden until requested.
6. **Density and relationships:** how much data, how structured, how related; choose density appropriate to expert vs occasional users.
7. **Layout and navigation:** choose the structure that matches the hierarchy and the application's navigation model. For a new or redesigned application shell, use `layout-architecture-and-shell-patterns.md` (decision framework and comparison of alternatives) before page-level layout.
8. **Components:** select by task and content (`component-selection.md`).
9. **Interactions and states:** define states and behaviours (`interaction-and-states.md`).
10. **Responsive and accessibility:** decide presentation per screen class and inclusive requirements (`responsive-and-accessible-design.md`).
11. **Design-system consistency:** reuse tokens, components, patterns; note justified deviations.
12. **Technical constraints:** framework capabilities, performance, data limits, timelines.
13. **Review:** walk the main task as each user type; check the quick checklist in `SKILL.md`.

Ask the user only what blocks a sound decision (typically: who uses it, main task, data volume, existing
design rules). Otherwise state assumptions and proceed.

## Industry research
Research when the problem is unfamiliar, the stakes are high, a platform convention matters, or current information is needed. Not for routine choices.

**Source preference (most to least authoritative for the question):**
1. Standards: W3C WCAG, WAI-ARIA Authoring Practices, platform accessibility guidance.
2. Evidence-based usability research: Nielsen Norman Group, Baymard Institute (e-commerce, forms, checkout), Gov.uk Design System and similar public-service systems (heavily tested patterns), U.S. Web Design System.
3. Design systems for platform expectations: Material Design (Google), Apple Human Interface Guidelines, Microsoft Fluent, IBM Carbon (enterprise and data-dense), Atlassian, Salesforce Lightning, Shopify Polaris, GitHub Primer; plus the documentation of the project's own UI library.
4. Reputable articles and case studies; treat opinion pieces and trend roundups cautiously.

**Rules:**
- These inform judgment; they are not mandatory systems. Do not copy one blindly or mix incompatible ones in the same product.
- Check publication dates and versions; patterns and guidelines change.
- Prefer behaviour that is consistent across several authoritative sources over one source's quirk.
- Evaluate fit: user population, task, device, regulatory context, and the product's existing language.
- Report what was consulted and distinguish findings from your inference. If you could not access sources, say the advice is from general knowledge.

## Usability and design quality review
Evaluate (as relevant): visual hierarchy, consistency, readability, navigation clarity, information architecture, discoverability, task efficiency, cognitive load, form usability, feedback quality, accessibility, responsive behaviour, information density, component suitability, clutter, unnecessary interactions.

**Method:**
1. Establish the intended users and tasks (even if inferred). Review against them, not against taste.
2. Walk the primary tasks step by step; count steps, decisions, context switches and dead ends.
3. Check states: empty, loading, error, partial, permission denied, long content, many items.
4. Check accessibility and responsive behaviour quickly (keyboard path, contrast, narrow width).
5. Check consistency against the project's own patterns, not an outside style.
6. Prioritise by user impact and frequency.

**Classify every finding:**
| Class | Meaning |
|---|---|
| Usability problem | Users likely to fail, err, slow down or be confused in a task. Prioritise by severity. |
| Accessibility issue | Barrier for people with disabilities or violating WCAG. |
| Inconsistency | Same concept presented/behaving differently across the product. |
| Optional refinement | Improves polish; not harming tasks. |
| Subjective preference | Taste; mention only if useful, mark as such. |

Give a concrete, implementable improvement with each finding, ordered by impact. Note what is working well when it affects what to preserve.

## Design documentation and handoff
Create documentation only when the task needs it. Scale to the project: a paragraph for a small change; a structured document for a new application.

Possible contents (choose the relevant):
- Overview and design principles; users, personas or goals (only if they inform decisions).
- User flows and task flows; page structure and navigation hierarchy.
- Component inventory and specifications (purpose, variants, states, behaviour, content rules).
- Interaction behaviour, responsive behaviour, accessibility considerations.
- Design tokens and theme configuration (names and roles; values live in the project).
- Decisions with rationale; known limitations; open questions.

Handoff to implementation: state the structure, hierarchy, chosen components (mapped to the project's library),
states, responsive rules, accessibility expectations and edge cases (long text, many rows, zero data).
Prefer concise text, simple structural outlines or ASCII/markdown wireframes over elaborate artefacts.
Use tables for component specs. Keep documentation next to the code or in the project's docs location and keep it updated.
