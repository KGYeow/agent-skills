# Existing Project Investigation

Mandatory before significant changes to an existing app. Scale to the task: a one-line style
fix needs the file and its neighbours; a new feature needs the checklist below.

## What to inspect (in rough order)
1. **Docs:** README, CONTRIBUTING, ADRs, AGENTS/assistant guidance files, style guides.
2. **Manifest and lock files:** `package.json`, lock file (identifies package manager), `.csproj`, `pnpm-workspace`, monorepo config (Nx, Turborepo, workspaces). Note framework and library **versions**; APIs differ between majors.
3. **Build and tooling:** Vite/Webpack/Angular CLI/Next/Nuxt/SvelteKit config, `tsconfig` (strictness, path aliases), browserslist, env files (names only; do not echo secret values), CI pipeline files.
4. **Quality config:** ESLint, Prettier/EditorConfig, Stylelint, commit hooks. These define the code style; obey them.
5. **Structure:** top-level folders, feature vs layer layout, where shared code lives, naming patterns.
6. **Routing:** route table, guards, lazy loading, layouts, nested routes.
7. **UI stack:** component library + version, theme config, global styles, CSS approach (modules, utility, CSS-in-JS, preprocessors), design tokens in code.
8. **Existing components:** search for something that already does the job before writing new code.
9. **State and data:** state library or built-in patterns, server-state/caching library, API client, interceptors, auth handling, models/types.
10. **Testing:** runner, utilities, mocks, e2e setup, existing coverage patterns, how tests are run.
11. **Deployment constraints:** SSR/SSG/SPA, hosting, base paths, CSP headers, supported browsers.

## Useful commands (adapt to package manager)
- List scripts: read `package.json` `scripts`.
- Installed version: `npm ls <pkg> --depth=0` (or `pnpm`/`yarn` equivalent).
- Find usage: search the repo for the component, hook, service or CSS class before adding another.
- Outdated/vulnerable: `npm outdated`, `npm audit` (report; do not upgrade unrequested).

## Rules
- Verify; do not infer from folder names alone. Open representative files (a page, a component, a service, a test).
- Identify the *dominant* pattern; if the codebase is inconsistent, follow the most recent/majority pattern or ask.
- Preserve existing architectural decisions that remain appropriate. Legacy is not automatically wrong.
- Do not upgrade dependencies, change formatting repo-wide, or restructure folders as a side effect.
- Use documentation matching the **installed** version.
- Greenfield: choose the stack from requirements (rendering needs, SEO, team skills, ecosystem, hosting), state the trade-offs, and prefer mainstream, actively maintained tools.

## Reporting findings
Summarise briefly: stack and versions, structure style, UI library, styling approach, state/data approach, test setup, notable constraints or risks, and how the planned change fits. For recommended changes give reason, impact, compatibility, migration needs, and an incremental path.
