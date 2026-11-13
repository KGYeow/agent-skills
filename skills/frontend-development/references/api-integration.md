# API Integration and Asynchronous Communication

## Responsibility split
The frontend presents, collects input, and improves feedback. The **backend is authoritative**
for validation, authorization, business rules, and data protection. Frontend checks (hiding a
button, route guards, client validation) are UX only and are bypassable. Never rely on them for security.

## Structure
- Centralise HTTP in an **API client / service layer** (a configured `fetch` wrapper, Axios instance, Angular `HttpClient` services, generated client). Components should not build URLs or parse raw responses.
- One place for: base URL (from config), default headers, auth attachment, error normalisation, serialisation, correlation/request ids, logging hooks.
- Group endpoint functions by feature/resource and give them typed inputs and outputs.
- Separate **transport DTOs** (what the API sends) from **view models** (what the UI needs) when shapes differ; map at the boundary so API changes do not ripple through components.
- Generating clients/types from OpenAPI/GraphQL schemas is a good *context-dependent* option when a contract exists; do not hand-write drifting types if generation is available.
- Match the project's data-fetching tool (TanStack Query, SWR, RTK Query, Apollo, Angular services/resources, framework loaders). Do not add another.

## Requests and responses
- Use correct HTTP methods and status semantics (GET safe/idempotent; avoid side effects in GET).
- Serialise with explicit formats: ISO 8601 dates, stable enums, no reliance on locale formatting. Mind numeric precision (large ids as strings), `null` vs missing, and case conversion conventions.
- Encode query params with `URLSearchParams`; do not concatenate user input into URLs.
- Handle empty bodies (204), non-JSON error bodies, and content types.
- **Validate responses at the boundary** when the API is untrusted, unversioned, or frequently changing (runtime schema parsing with Zod/Valibot or similar); TypeScript types alone are not runtime guarantees. At minimum guard against null/undefined and unexpected shapes where failure would crash the UI.

## Authentication and authorization
- Prefer the platform's recommended flow (OIDC/OAuth 2.0 Authorization Code with PKCE for SPAs; backend-for-frontend or server-set `HttpOnly`, `Secure`, `SameSite` cookies where the architecture allows). Never implement custom crypto or password handling in the client.
- Attach credentials in one place (interceptor/middleware).
- Handle `401` (re-authenticate or refresh once, then redirect; avoid refresh storms by sharing one in-flight refresh) and `403` (show an access-denied state; do not retry).
- Use authorization claims/permissions in the UI only to shape what is shown; enforce on the server.
- Clear caches, stores and storage on logout; handle session expiry mid-edit without losing user input where feasible.
- Token storage trade-offs: see `security.md`.

## Error handling
- Normalise errors into a small shape (kind, status, message, field errors, correlation id, retryable).
- Distinguish: network/offline, timeout, cancelled, validation (4xx field errors), auth, not found, conflict (409/412 for concurrency), rate limit (429, honour `Retry-After`), server (5xx).
- Show user-meaningful messages; log technical details (without sensitive data) to the console/monitoring in a controlled way. Do not display raw server stack traces.
- Provide global error boundaries/handlers for unexpected failures, plus local handling for expected ones.
- Support RFC 7807 problem-details responses if the backend uses them.

## Cancellation, timeouts, retries
- Use `AbortController` (fetch/Axios), `takeUntil`/`switchMap` (RxJS), or the query library's cancellation on navigation, unmount, or superseding input.
- `fetch` has no default timeout; add one (`AbortSignal.timeout()` where supported or manual) with a sensible limit.
- **Retry** only idempotent requests (GET, PUT, DELETE) and transient failures (network, 502/503/504, 429), with exponential backoff plus jitter and a small max attempts. Do not auto-retry non-idempotent POSTs without idempotency keys. Do not retry 4xx client errors.
- Let the user retry manually on persistent failure.

## Pagination, filtering, sorting
- Use the server's scheme: offset/limit, page/size, or **cursor-based** (preferred for large or changing datasets). Keep state in the URL.
- Perform filtering/sorting server-side for large datasets; client-side only for small, fully loaded sets.
- Reset to page 1 when filters change; preserve selection semantics deliberately; show total count only if the API provides it cheaply.
- Infinite scroll needs accessible alternatives (load-more button), preserved scroll position, and virtualization for long lists.
- Debounce free-text filtering; cancel superseded requests.

## File uploads and downloads
- Upload with `FormData` (let the browser set the multipart boundary header), progress via XHR/`fetch` streams or library support, cancel support, and server-side validation. Large files: chunked or pre-signed direct-to-storage uploads.
- Download via `Blob` and object URL (revoke afterwards), or a direct authenticated link/redirect; respect `Content-Disposition`. Do not open untrusted URLs; handle errors that come back as JSON when a file was expected.

## Caching and freshness
- Respect HTTP caching headers (ETag, Cache-Control) where the API sets them; use the query library cache with query keys covering all variables.
- Invalidate precisely after mutations. Avoid caching sensitive or user-specific data in shared caches or persistent storage.

## Other protocols
- GraphQL, WebSockets, SSE, gRPC-Web, tRPC: follow the project's existing stack; handle reconnection, backoff, authentication on connect, and cleanup on unmount.

## Local development and testing
- Mock at the network boundary (MSW or equivalent) so tests exercise real client code. Keep fixtures realistic, including error and edge cases.
- Handle CORS properly through server configuration or a dev proxy; do not disable security to make it work.
