# Stack Notes: Vue

Load this file only when the project uses Vue (optionally with Nuxt or a Vue component library).
The general rules in `SKILL.md` and the other references still apply; this file adds what is
specific to this stack. Check the installed Vue, Nuxt and library versions first and confirm details
against the documentation for those versions.

Labels: Convention, Context-dependent, Optional (`SKILL.md` section 2).

## 1. Identify the setup first
- **Vue version:** Vue 3 is current; Vue 2 reached end of life at the end of 2023. In a Vue 2
  project, follow its patterns and do not mix in Vue 3 APIs; treat migration as a separate decision. (Convention)
- **API style:** Composition API with `<script setup>` is the common Vue 3 style; many projects still
  use the Options API. Follow the project's style within a file and a feature. (Convention)
- **TypeScript or JavaScript,** build tool (usually Vite), router, state library, component library,
  and whether the app is client-only or server-rendered (Nuxt or custom SSR).

## 2. Reactivity
- Use `ref` for single values and when a value is replaced; `reactive` for objects that are mutated
  in place. Be consistent within the project. (Convention)
- Destructuring a `reactive` object or a store loses reactivity; use `toRefs`, or the store's helper
  for refs (for example `storeToRefs` in Pinia). (Convention)
- Derived values belong in `computed`, not in watchers that copy data into other state. (Convention)
- Use `watch` for side effects in response to specific sources and clean up in-flight work when the
  source changes again, so an older response cannot overwrite a newer one. (Convention)
- Avoid deep watchers on large objects; watch the specific property. (Convention)

## 3. Components
- Props flow down and are read-only in the child; emit events (declared with `defineEmits`) to ask
  the parent to change data. For `v-model` on a component, use the model macro where the Vue version
  supports it, or a `modelValue` prop plus an `update:modelValue` event. (Convention)
- Type props and emits; give optional props defaults. (Convention)
- Use `:key` with a stable identity in `v-for`, not the index, when items can change order. Do not put
  `v-if` and `v-for` on the same element. (Convention)
- Extract reusable stateful logic into composables (`useSomething`) rather than mixins. (Convention)
- Use slots for flexible content instead of many configuration props. (Context-dependent)
- Clean up listeners, timers and subscriptions in `onUnmounted` (or the composable's scope). (Convention)

## 4. State, data fetching and routing
- Keep state local first; use Pinia for genuinely shared client state. Avoid a global store for data
  that belongs to one page. (Convention)
- Server data: use the project's approach (a fetch composable, a query library, or Nuxt's data
  functions) consistently; handle loading, empty and error states. (Convention)
- Lazy-load route components for larger apps. Route guards improve the experience but are not
  security; enforce permissions in the backend. (Convention)

## 5. Server rendering (Nuxt or SSR)
- Code in setup runs on the server and the client. Access `window`, `document` and browser storage
  only after mount (or in client-only components). (Convention)
- Hydration mismatches come from output that differs between server and client: current time, random
  values, locale or time-zone formatting, browser-only checks. Make them deterministic or render them
  on the client only. (Convention)
- Use the framework's data functions so data fetched on the server is not fetched again on the client. (Convention)
- Variables exposed to the client through runtime config or prefixed environment variables are public. (Convention)

## 6. Styling and component libraries
- Scoped styles (`<style scoped>`) by default; use `:deep()` sparingly to reach into child components. (Convention)
- With a component library (Vuetify, PrimeVue, Element Plus, Naive UI, Quasar and others), map the
  design's semantic roles and variants through the library's theme or design-token configuration, not
  through deep selectors into its internal classes. Map design intents (primary, secondary, tertiary,
  danger) to one treatment each. (Convention)
- Register library components on demand where the library supports it, to limit bundle size. (Optional)

## 7. Security
- `v-html` with user-provided content is an injection risk; sanitise or avoid it. (Convention)
- Never bind user input into URLs (`href`, `src`) without validating the scheme. (Convention)

## 8. Testing
- Unit and component tests with Vitest plus Vue Test Utils or Testing Library for Vue; query by role,
  label and text. (Convention)
- Mock network calls at the network layer; wrap components that need a router or store with test
  instances of them. (Convention)
- End-to-end with Playwright or the project's tool, following the browser workflow in
  `testing-and-quality.md`. In SSR apps, wait for hydration before interacting. (Convention)

## 9. Common failures
| Symptom | Likely cause |
|---|---|
| Value does not update in the template | Reactivity lost by destructuring, or a plain variable instead of `ref` |
| Older search results replace newer ones | Watcher without cancellation or a check for the latest request |
| Child edits are overwritten | Child mutated a prop instead of emitting |
| List items keep the wrong state after sorting | Index used as `key` |
| Hydration mismatch warning | Time, random, locale or browser-only output during server render |
| `window is not defined` in SSR | Browser API used during setup on the server |
| Library styles break after upgrade | Deep selectors into internal classes |
