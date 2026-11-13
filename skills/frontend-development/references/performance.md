# Frontend Performance

**Measure first.** Optimise a demonstrated problem or a known high-risk pattern; avoid
speculative micro-optimisation, blanket memoisation and complexity that is not paying for itself.

## Define and measure
- **Core Web Vitals (field targets, 75th percentile):** LCP <= 2.5s, INP <= 200ms, CLS <= 0.1. Also watch TTFB, FCP, TBT (lab proxy for INP).
- Lab tools: Lighthouse, Chrome DevTools Performance and Network panels (use CPU/network throttling), WebPageTest. Field: RUM (`web-vitals` library, analytics), CrUX.
- Framework profilers: React DevTools Profiler, Angular DevTools, Vue Devtools. Bundle analysis: `source-map-explorer`, `webpack-bundle-analyzer`, `rollup-plugin-visualizer`, `vite-bundle-visualizer`.
- Record a baseline, change one thing, re-measure. Use realistic data volumes and mid-range devices.
- Consider performance budgets in CI (bundle size, Lighthouse CI) for mature projects.

## Loading and delivery
- **Rendering strategy** (context-dependent): SPA (simple, interactive apps), SSR (SEO, fast first paint, dynamic data), SSG/ISR (mostly static content), islands/partial hydration (content-heavy with pockets of interactivity). Choose per requirement, follow the project.
- **Code splitting:** split by route first, then heavy components (editors, charts, maps, modals) via dynamic `import()` / framework lazy APIs. Provide fallbacks and error handling for chunk-load failures.
- **Bundle size:** analyse before trimming. Prefer ESM, tree-shakeable libraries, named imports; avoid pulling whole libraries (lodash full, moment locales, icon packs) for one function; replace heavy deps with platform features (`Intl`, `fetch`, native date/dialog) where reasonable. Remove dead code and duplicates (check multiple versions of one package).
- Target modern output per browserslist; avoid shipping unnecessary polyfills/transpilation.
- **Compression and caching:** Brotli/gzip; content-hashed filenames with long-lived `Cache-Control: immutable`; short or revalidated cache for HTML; CDN; HTTP/2 or 3.
- **Critical path:** minimise render-blocking CSS/JS; `defer`/`type="module"` scripts; inline small critical CSS if measured to help; `preload` for LCP image/fonts, `preconnect` to critical origins, `fetchpriority="high"` on the LCP image; avoid preloading everything.
- **Third-party scripts:** load async/defer, delay non-critical tags, audit cost regularly.

## Assets
- **Images:** modern formats (AVIF/WebP with fallback), correctly sized via `srcset`/`sizes`, compress, `width`/`height` or `aspect-ratio` to prevent CLS, `loading="lazy"` for off-screen (not the LCP image), `decoding="async"`; use SVG for icons/logos (optimise with SVGO) or an icon sprite; use framework image components/CDN transforms where available.
- **Fonts:** WOFF2, subset, limited families/weights, `font-display: swap|optional`, preload the critical file, size-adjust fallback to reduce CLS.
- **Video/animation:** lazy load, poster images, avoid autoplay of heavy media; prefer CSS animations on `transform`/`opacity` (compositor-friendly) and avoid animating layout properties.

## Rendering performance
- Understand the framework's reactivity model before optimising. Typical causes of slowness: unnecessary re-renders from unstable props/context changes, state held too high, expensive computation during render, large lists, layout thrash, and large DOMs.
- Techniques, applied after profiling: keep state local, split components so updates are narrow, memoisation (`memo`, `useMemo`, `useCallback`, `computed`, `OnPush`/signals, `trackBy`/keys) for proven hot paths, selector-based store subscriptions, deferring non-urgent updates (`startTransition`, `useDeferredValue`, `requestIdleCallback`), debouncing/throttling input handlers, moving heavy work to Web Workers.
- Avoid forced synchronous layout (reading layout properties then writing styles in loops); batch DOM reads/writes; use `ResizeObserver`/`IntersectionObserver` instead of scroll polling; passive listeners for scroll/touch.
- `content-visibility: auto` and CSS containment can reduce rendering work for long, off-screen content (check support).
- Keep DOM small (guideline: < ~1,500 nodes, depth < 32; flagged by Lighthouse); avoid deeply nested wrappers.

## Large data
- **Pagination or server-side filtering** first. Virtualise (windowing: TanStack Virtual, react-window, Angular CDK virtual scroll, vue-virtual-scroller) when rendering thousands of rows is required; keep row height predictable, preserve keyboard and screen-reader behaviour (announce counts/positions; consider that virtualisation can hurt find-in-page and accessibility).
- Transform/aggregate data once (memoised selectors, worker) rather than on every render.
- Stream or progressively render big responses where the API allows.

## Network efficiency
- Avoid request waterfalls and duplicate requests (use a cache/dedupe layer); batch where the API supports it; prefetch likely next routes on hover/idle; select only needed fields; use conditional requests (ETag).
- Debounce typeahead; cancel stale requests; paginate; compress payloads; avoid polling when push or longer intervals suffice.
- Offline/caching with service workers is *optional* and adds invalidation complexity; use only for real offline or caching needs, preferably via a maintained library (Workbox).

## Layout stability and interaction
- Reserve space for async content (skeletons, fixed aspect ratios, min-heights), avoid inserting content above existing content, avoid late-loading fonts that reflow.
- Keep main-thread tasks short (< 50ms); break up long tasks; yield to the event loop; avoid heavy synchronous work in event handlers (INP).
- Provide immediate feedback for interactions (pressed state, pending indicator) even when work takes longer.

## Memory and leaks
- Remove event listeners, timers, observers, subscriptions on teardown. Watch for detached DOM nodes and growing caches. Verify with the DevTools Memory panel when symptoms appear.

## Reporting performance work
State the metric, baseline, change and result. If you could not measure, say the change is based on a known pattern and unverified.
