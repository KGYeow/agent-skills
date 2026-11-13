# Debugging and Code Review

## Debugging method
Diagnose before modifying.
1. **Reproduce.** Get exact steps, environment (browser/version, viewport, OS, data, user role, build mode dev vs prod). Make a minimal reproduction if possible.
2. **Observe.** Console errors/warnings, Network panel (status, payload, timing, CORS), Elements/Computed styles, Sources/breakpoints, framework devtools, Performance/Memory panels, build logs.
3. **Hypothesise and narrow.** Bisect: disable code/features, `git bisect`, compare working vs failing environment, test in another browser.
4. **Find the root cause**, not just the symptom. Distinguish cause from trigger.
5. **Fix minimally**, add a regression test, and verify in the original scenario plus neighbours.
6. **Report** cause, fix, evidence, and residual risk. If unconfirmed, label the cause a hypothesis.

## Symptom guide
| Area | Common causes and checks |
|---|---|
| **Rendering: blank/incorrect UI** | Uncaught exception (console); wrong conditional; undefined data; missing keys; hydration mismatch in SSR (server/client differences: dates, random, `window` access, locale); stale build/cache; wrong route/base path; CSS hiding content |
| **Lifecycle/effects** | Missing or wrong dependency arrays (React); effect running twice in StrictMode dev (cleanup missing, not a bug in React); subscriptions not cleaned; reading DOM before mount; async callback after unmount; change detection issues (Angular OnPush, mutated inputs); Vue reactivity loss (destructured reactive, non-reactive additions) |
| **Styling conflicts** | Specificity/order; library CSS loaded after yours; global resets; `!important`; scoped style not applied to child/portal content; CSS Modules class name typos; Tailwind class not detected by content config (dynamic class strings); cascade layers; inheritance; `z-index`/stacking context (transform, opacity, position create contexts); missing `min-width: 0`; `box-sizing` |
| **Responsive layout** | Missing viewport meta; fixed widths; `100vh` on mobile; overflowing long content; flex/grid children not shrinking; breakpoint ordering; hover-only UI on touch; container vs viewport query confusion; `position: sticky` broken by ancestor `overflow` |
| **State synchronisation** | Duplicated state; stale closures; derived state stored; mutation vs immutability; multiple sources of truth (store + local + URL); race between requests; cache key missing a variable; optimistic update not rolled back; uncontrolled/controlled input switching |
| **API failures** | CORS (preflight, credentials, headers), mixed content, wrong base URL/env, 401 (token missing/expired), 403, content-type or body serialisation, caching (304/stale), proxy config, request cancelled by navigation, trailing slash, HTTP method mismatch, date/enum format mismatch, response shape differs from types |
| **Browser-specific** | Feature support (check caniuse/MDN and browserslist), vendor prefixes, Safari date/flex/viewport quirks, Firefox differences, extensions interfering, autofill styling, polyfill missing, transpile target; test in the failing browser |
| **Performance** | Profile first (`performance.md`): long tasks, re-render storms, huge bundle, waterfalls, large DOM, layout thrash, memory leaks |
| **JavaScript/TypeScript errors** | Read the full stack and source-mapped line; `undefined`/`null` access (optional chaining, narrowing, data not loaded); type assertions hiding bugs; `this` binding; async errors without `await`/`catch` (unhandled rejections); circular imports; ESM/CJS interop; wrong module resolution; `any` leakage |
| **Accessibility defects** | Run axe plus keyboard pass; inspect accessibility tree in devtools; check names, roles, focus order, focus visibility, live regions |
| **Dependency/build failures** | Read first error not last; Node/package-manager version mismatch (`engines`, `.nvmrc`); lockfile drift or mixed managers; peer-dependency conflicts; duplicate package versions; cache (`node_modules`, `.next`, `.angular`, Vite cache) stale; TS config path aliases not mirrored in bundler/test config; env variables missing at build time; case-sensitive paths on CI/Linux; ESM-only packages in CJS tests; clean install to confirm |

Do not "fix" by suppressing errors, adding `any`, `// @ts-ignore`, `eslint-disable`, blanket try/catch, arbitrary timeouts or `!important`, unless justified and documented.

## Code review

### Mode
Review the actual code or diff provided. Read surrounding code and the project's conventions
before judging. Do not rewrite the whole area; do not request unrelated refactors.

### Dimensions
- **Correctness:** meets the requirement; edge cases (empty, null, long, concurrent, error); async races; state transitions; types accurate.
- **Readability:** clear names, small functions/components, minimal nesting, comments explain why.
- **Maintainability and reuse:** appropriate abstractions, no needless duplication or premature abstraction, clear boundaries, dependency direction respected.
- **Architectural and framework consistency:** follows the project's patterns and the idioms of the installed framework version; no stray second library for the same job.
- **Performance:** obvious inefficiencies only (re-render hot paths, heavy imports, waterfalls, unbounded lists); request evidence for micro-optimisation.
- **Accessibility:** semantics, labels, keyboard, focus, contrast, motion (`accessibility.md`).
- **Security:** XSS sinks, secrets, token handling, unvalidated redirects, trusting client-side checks (`security.md`).
- **Responsive and styling:** breakpoints, overflow, token usage, specificity.
- **Testing:** meaningful tests for new behaviour and bug fixes; tests assert behaviour; no flakiness.
- **Operational:** error handling, logging without sensitive data, config, docs updated.

### Classify every finding
| Label | Meaning |
|---|---|
| **Defect - blocker** | Breaks requirement, security issue, data loss, crash, serious accessibility barrier. Must fix. |
| **Defect - major** | Likely bug, regression risk, significant a11y/perf problem. Should fix before merge. |
| **Minor** | Small issue with low impact; fix if cheap. |
| **Suggestion** | Optional improvement or alternative; reasonable people may differ. |
| **Question** | Intent unclear; need clarification. |
| **Praise** | Notable good practice (brief, optional). |

Never present a stylistic preference as a defect. If the code follows the project's convention
but differs from your preference, do not flag it.

### Review output format
1. One-paragraph summary and overall verdict (approve / approve with changes / request changes).
2. **Defects** grouped by severity, each with location, problem, why it matters, and a concrete fix.
3. **Suggestions** (separate, clearly optional).
4. **What was not verified** (not run, not visible, assumptions).
Be specific and actionable; cite file and line where possible; keep a respectful, direct tone.
