# Testing and Quality Assurance

Use the project's existing test stack. If none exists and tests are needed, propose the
mainstream choice for the framework and bundler, keep the setup minimal, and ask before adding
heavy tooling. Prioritise meaningful tests over coverage percentages; coverage numbers are a
signal for untested areas, not a goal.

## Test levels (a balanced portfolio, context-dependent)
| Level | Purpose | Typical tools |
|---|---|---|
| Static checks | Catch type, lint, format and a11y-rule errors | TypeScript, ESLint, Stylelint, Prettier |
| Unit | Pure logic: formatters, reducers, validators, mappers, hooks/composables/services | Vitest, Jest, Jasmine/Karma (legacy Angular), xUnit/bUnit (Blazor) |
| Component | Rendering and interaction of a component in isolation | Testing Library (React/Vue/Svelte/Angular), Angular TestBed, bUnit, Storybook interaction tests, Vitest browser mode, Playwright/Cypress component testing |
| Integration | Several components/modules plus mocked network (a feature or page) | Testing Library + MSW |
| End-to-end | Critical user journeys in a real browser against a running app | Playwright, Cypress, Selenium/WebdriverIO |
| Visual regression | Unintended visual changes | Playwright screenshots, Chromatic, Percy, Storybook test runner |
| Accessibility | Automated rule checks plus manual | axe-core integrations, Lighthouse, pa11y; manual keyboard/screen-reader |
| Performance | Budgets and regressions | Lighthouse CI, bundle-size checks |

Prefer many fast unit/component tests, a moderate number of integration tests, and a few stable e2e tests on critical flows.

## What to test (behaviour, not implementation)
- Query the way users do: by role, label, text; avoid test ids unless nothing else is stable; do not assert on internal state, private methods, CSS class names or component structure.
- Cover: rendering with typical, empty, long and invalid data; user interactions; conditional UI; navigation/routing; permissions-driven UI; i18n-sensitive formatting where applicable.
- **Forms:** required/format/boundary validation, error display and association, server-error mapping, submit success/failure, duplicate-submit prevention, disabled/loading states, keyboard submission.
- **API interaction:** success, empty, validation error, 401/403, 404, 409, 429, 5xx, timeout, cancellation, retry, and out-of-order responses. Mock at the network layer (MSW, Playwright route mocking) rather than mocking the API client module, except in pure unit tests.
- **Error states:** error boundaries, fallback UI, retry actions, offline.
- **Regression:** every fixed bug gets a test that fails before the fix and passes after.
- **Responsive:** assert behaviour at key viewports in component/e2e tests (resize, `matchMedia` mocks, Playwright viewport/device projects); screenshots for layout-critical pages.
- **Cross-browser:** run e2e on Chromium, Firefox and WebKit (Playwright projects) or per the project's browser support matrix; check Safari/iOS specifically for known divergences (date inputs, viewport units, scroll, flex/gap edge cases). Real-device or cloud-device testing for critical flows when the audience demands.
- **Accessibility:** automated axe check in component or e2e tests per major view/state; keyboard flow tests for dialogs, menus, forms.

## Browser end-to-end workflow
1. **Start the app in a known state.** Use the project's script or the test runner's built-in
   web-server option; seed or mock data; wait for readiness by polling a health URL or port, never a
   fixed sleep; stop the app afterwards. (Convention)
2. **Look before acting.** When writing a new test, open the page first and inspect the accessible
   structure or a screenshot, then choose selectors by role, label and text. (Convention)
3. **Wait for a specific state,** not time: an element visible and enabled, text, URL or a specific
   response. Avoid fixed sleeps, and avoid waiting for "network idle": apps with persistent
   connections (server-driven UI, WebSockets, server-sent events, polling) may never be idle, and idle
   does not mean ready. (Convention)
4. **Wait for interactivity on server-rendered pages.** Prerendered or server-rendered controls can be
   visible before hydration or interactive startup finishes; clicks in that window are lost. Wait for a
   signal that the page is interactive. (Convention)
5. **Isolate each test:** a fresh browser context, unique test data, and saved authentication state
   reused instead of logging in through the UI in every test. (Convention)
6. **Treat console errors and failed requests as signals;** collect them and fail or report on
   unexpected ones. (Context-dependent)
7. **Run headless by default;** use headed mode, traces, screenshots and video for debugging and
   on failure in CI. (Convention)

Pitfalls: selectors tied to generated class names or DOM structure; tests that depend on each other;
asserting before data loads; hard-coded dates and time zones; animations that make screenshots
unstable (disable or wait for them to finish).

## Test quality rules
- Arrange-Act-Assert; one behaviour per test; descriptive names stating the behaviour and condition.
- Deterministic: control time (fake timers/clock), randomness, network, locale and timezone; avoid sleeps, use auto-waiting and `findBy`/`expect.poll`/web-first assertions.
- Independent: no test order dependency; clean up DOM, mocks, storage and timers between tests.
- Avoid snapshot tests of large markup; use small, intentional snapshots or explicit assertions.
- Do not mock what you do not own into meaninglessness; do not test the framework or library.
- Keep fixtures/factories reusable and realistic; avoid giant inline data.
- Treat flaky tests as defects: diagnose and fix or quarantine with a ticket; do not add retries as the only remedy.
- E2E: stable selectors (roles/labels), isolated test data, seeded or mocked backend, parallel-safe, run in CI with traces/videos on failure.

## Quality gates and CI
- Run on every change: type check, lint, unit/component tests, build. Run e2e/visual/a11y on pull requests or main as the project dictates.
- Fail on lint errors and type errors; keep warnings from accumulating.
- Check the production build, not only dev server (bundlers behave differently).
- Review dependency audit output, bundle size, and Lighthouse budgets where configured.

## Verifying your own change
1. Run the relevant existing tests and the full type check/lint/build.
2. Add tests for new behaviour and bug fixes.
3. Exercise the UI manually if tooling allows: loading, empty, error states, keyboard path, narrow viewport.
4. If something cannot be run (no browser, missing credentials, long e2e), say exactly what was not verified.
