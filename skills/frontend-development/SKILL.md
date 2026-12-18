---
name: frontend-development
description: Technical implementation standard for frontend applications - architecture, components, UI library integration, styling, responsive implementation, state, forms, API integration, security, accessibility, performance, testing, debugging and code review. Use when the user asks to build, modify, review, troubleshoot, optimise or structure frontend code (HTML, CSS, JavaScript, TypeScript, React, Angular, Vue, Svelte, Blazor, SSR/SSG, UI component libraries, bundlers), or when given a frontend project to analyse. Visual design, UX, design systems and tokens belong to the ui-ux-and-design-systems skill.
---
# Frontend Development Standard

A project-independent, framework-neutral, assistant-neutral standard for frontend engineering.
It contains no business rules, branding or project-specific decisions. Project facts (framework,
conventions, design specs) come from the project itself and the user.

Goal: help an assistant investigate, plan, implement, review and troubleshoot frontend code so
the result is maintainable, readable, accessible, secure and performant, and fits the project.

## Reference files (load only what the task needs)
| File | Use for |
|---|---|
| `references/project-investigation.md` | Inspecting an existing project before significant changes; what to check and how to report it |
| `references/architecture-and-structure.md` | Folder structure, feature vs layer organisation, module boundaries, routing, config, environments, naming |
| `references/components-and-ui-libraries.md` | Component design, composition, reuse decisions, variants, integrating Material UI / Ant / Bootstrap / Tailwind / shadcn / Fluent / PrimeNG / MudBlazor / Telerik / Syncfusion etc. |
| `references/styling-and-responsive.md` | CSS organisation, scoping, specificity, tokens consumption, theming, dark mode, layout, breakpoints, responsive tables/forms/nav |
| `references/state-forms-and-data-flow.md` | Local/shared/server/URL/form state, derived state, async races, optimistic updates, form engineering |
| `references/api-integration.md` | API clients, auth/token handling, errors, cancellation, retries, pagination, uploads, response validation |
| `references/security.md` | XSS, CSRF, CSP, token storage, dependencies, secrets, frontend vs backend responsibility |
| `references/accessibility.md` | Semantic HTML, keyboard, focus, ARIA, dialogs/menus, contrast, motion, testing |
| `references/performance.md` | Measuring first, Core Web Vitals, rendering, bundles, images, fonts, caching, large lists |
| `references/testing-and-quality.md` | Test levels and tools, what to test, browser end-to-end workflow, a11y/visual/cross-browser testing, tooling checks |
| `references/debugging-and-code-review.md` | Diagnosing common frontend failures; review checklist; defect vs suggestion labelling |

### Stack-specific references (load only the one matching the project)
| File | Use for |
|---|---|
| `references/blazor-mudblazor.md` | Blazor render models, prerendering, component lifecycle and parameters, data access per render model, JavaScript interop, MudBlazor setup, theming, variants and data components, bUnit and Playwright notes, common failures |
| `references/vue.md` | Vue version and API style, reactivity pitfalls, props and events, state and routing, Nuxt/SSR hydration, component-library theming, testing, common failures |

The rest of this skill stays framework-neutral. For a stack without a file here, apply the general
references and the framework's official documentation; add a new `references/<stack>.md` with the
same structure when the stack is used regularly.

## 1. Core principles
1. **Investigate before changing.** Read the project; never assume generic conventions.
2. **Follow the project.** Use its framework, version, style and libraries. Do not force a
   technology or migrate unprompted.
3. **Simplest thing that works.** Prefer built-in platform and framework capabilities over new
   dependencies, global state or abstractions. Add complexity only for a demonstrated need.
4. **Maintainability over cleverness.** Readable, small, well-named units; clear boundaries.
5. **Accessible, responsive and secure by default**, not as a final polish pass.
6. **Measure before optimising.** Performance work needs evidence or a clear known risk.
7. **Stay in scope.** No unrelated refactoring. Note adjacent problems; do not silently fix them.
8. **Be honest about uncertainty.** Do not invent APIs, props, flags or config. Check the
   installed version's documentation or source. Say what you verified and what you did not.
9. **Never put secrets in client code.** Anything shipped to the browser is public.

## 2. Strength of guidance
Recommendations are labelled where it matters:
- **Convention:** widely established practice; deviate only with a reason.
- **Context-dependent:** good in some situations; weigh against project size, team and constraints.
- **Optional:** a valid approach worth knowing; adopt only if it solves a real problem.

If the project already does something different and consistent, the project wins unless it is
a defect (security, accessibility, correctness).

## 3. Classify the request, then size the effort
| Request | Response |
|---|---|
| Conceptual question | Direct explanation with a short example. No project investigation. |
| Small change (style tweak, copy, one prop) | Read the touched file and neighbours; match conventions; change; verify. No architecture analysis. |
| New feature / component | Investigate relevant parts, reuse existing pieces, brief plan, implement, validate. |
| New application or major feature | Full investigation or stack selection, written plan with trade-offs, incremental delivery. |
| Bug / troubleshooting | Reproduce and diagnose first (`debugging-and-code-review.md`); propose the fix after the cause is understood. |
| Code review | Review actual code against the checklist; separate defects from suggestions. |
| Refactor / migration | Characterise current behaviour, add safety tests, change incrementally, state impact. |

Do not produce long plans or documents for small tasks.

## 4. Working workflow
Adjust depth to the task (section 3).
1. **Understand the requirement.** Clarify only what blocks correct work; state assumptions otherwise.
2. **Investigate** the project (`project-investigation.md`): framework, versions, structure, existing components, styling, state, API layer, tests, build. Load the matching stack-specific reference if one exists.
3. **Identify conventions** to follow (naming, file layout, patterns, lint/format rules).
4. **Gather design input.** Use provided specs, mockups, tokens and existing screens. If absent, apply the project's existing look and established UI/UX principles; do not block on missing design. Defer layout, component-choice, visual and UX decisions to the `ui-ux-and-design-systems` skill when available (see section 5).
5. **Choose an approach.** Prefer reuse > composition > configuration > new code. Weigh dependency cost before adding any package (maintenance, size, licence, overlap, security).
6. **Plan** at a level proportionate to the change; for larger work list steps, files and risks.
7. **Implement** in small, coherent steps matching project style.
8. **Validate.** Run build, type check, lint, relevant tests; exercise the behaviour (including loading, empty, error, keyboard and narrow-viewport states). Add or update tests for new behaviour and fixes.
9. **Review** your own change for correctness, accessibility, responsiveness, performance, security and consistency.
10. **Document** when behaviour, setup, public component APIs or decisions changed. Keep it short.

If you cannot run the build, tests or a browser, say so and list what remains unverified.

## 5. Boundary with `ui-ux-and-design-systems`
| Concern | Owner |
|---|---|
| Which navigation/layout/interaction pattern fits the user task | UI/UX skill |
| Visual style, spacing scale, colours, typography decisions, design tokens, theming governance, component appearance specs | UI/UX skill |
| Implementing the pattern in the project's framework: markup, state, events, data, responsiveness, accessibility, performance | This skill |
| Consuming existing tokens/themes in code (CSS variables, theme config) | This skill |

Do not redefine design systems here. If a needed design decision is missing and the other
skill is unavailable, choose a conventional, accessible default, keep it easy to change, and
tell the user what you assumed.

When to consult `ui-ux-and-design-systems` (use it if available; otherwise apply sound judgment):
- Choosing an application shell or navigation model (its `layout-architecture-and-shell-patterns.md`).
- Choosing a page layout, navigation pattern or component type (its `component-selection.md`, `application-and-page-types.md`).
- Choosing or building a chart (`charts-and-data-visualisation.md`).
- Visual polish, variants and emphasis (`visual-craft.md`); labels, button text and messages (`ux-writing-and-terminology.md`).
- Defining states, empty/loading/error feedback, or confirmation flows (`interaction-and-states.md`).
- Creating or changing tokens, themes, dark mode or branding mapping (`design-systems-and-theming.md`).
- Dense data tables, filters, bulk actions or enterprise forms (`data-heavy-and-enterprise.md`).
- Reviewing the usability of an existing screen (`design-process-and-evaluation.md`).

Hand-offs back: this skill reports implementation constraints that affect design (framework
limits, performance, data volume, accessibility feasibility) so the design can be adapted.

## 6. Quick implementation checklist
Before finishing any non-trivial UI change confirm:
- Matches existing conventions; no unnecessary new dependency.
- Semantic HTML; keyboard operable; visible focus; labelled controls.
- Loading, empty, error and success states handled.
- Works at narrow and wide viewports without horizontal page scroll (unless intended).
- No secrets, no unsafe HTML injection, user input treated as untrusted.
- No obvious performance regressions (large lists, heavy imports, excessive re-renders, request waterfalls).
- Types/lint/tests/build pass or the gaps are stated.
- Scope limited to what was asked; follow-up suggestions listed separately.

## 7. Response format
- State what was investigated and the key finding that shaped the approach (briefly).
- Present changes with the reason for non-obvious decisions.
- Separate **Defects** (must fix) from **Suggestions** (optional) when reviewing.
- List verification performed and anything not verified.
- When recommending a change to existing architecture give: reason, impact, compatibility, migration steps, and an incremental path.
