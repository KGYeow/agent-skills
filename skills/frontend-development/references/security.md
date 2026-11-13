# Frontend Security

The browser is an untrusted environment. Users can read, modify and replay anything in the
client. Frontend measures reduce risk and limit damage; they never replace backend enforcement.

| Frontend responsibility | Backend responsibility |
|---|---|
| Safe rendering and encoding, avoiding XSS sinks | Authentication, authorization on every request |
| Not leaking secrets/PII into the bundle, logs or URLs | Input validation, business rules, rate limiting |
| Secure use of tokens/cookies, correct CORS-compatible calls | Setting CSP, security headers, cookie flags, CSRF defences |
| Dependency hygiene, safe third-party scripts | Data protection, auditing, secret storage |

## Cross-site scripting (XSS)
- Frameworks escape interpolated text by default. **Keep it that way.**
- Avoid raw-HTML sinks: `innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML`, React `dangerouslySetInnerHTML`, Vue `v-html`, Angular `[innerHTML]` bypass (`bypassSecurityTrust*`), Svelte `{@html}`, Blazor `MarkupString`.
- If rich content must render: sanitise with a maintained library (DOMPurify or the framework sanitiser) using a strict allow-list, close to the sink; or render from a safe format (Markdown to AST) rather than raw HTML.
- Validate and allow-list URL schemes (`https:`, `mailto:`) for user-supplied links; block `javascript:` and unsafe `data:` URLs. Use `rel="noopener noreferrer"` for `target="_blank"` (modern browsers imply noopener but be explicit).
- Never build code from strings: avoid `eval`, `new Function`, string `setTimeout`.
- Encode for the context (HTML, attribute, URL, JS, CSS); do not hand-roll. Do not put untrusted data into inline scripts or style attributes.
- Consider Trusted Types where supported and practical.
- User-generated content: treat as hostile when stored and displayed; sanitise on server and render safely on client (defence in depth).

## CSRF
- Relevant when authentication uses ambient credentials (cookies). Defences: `SameSite=Lax/Strict` cookies, anti-forgery tokens (double-submit or synchroniser) sent in a header, `Origin`/`Referer` checks, requiring custom headers or JSON content types. Server sets/verifies; the client must send the token the framework expects.
- Bearer tokens in the `Authorization` header are not sent automatically, so are not CSRF-prone, but have XSS-exfiltration trade-offs.
- Never use GET for state-changing actions.

## Content Security Policy and headers
- CSP is set by the server/CDN, not the client; design the frontend to comply: avoid inline scripts/styles (or use nonces/hashes), avoid `eval`, list third-party origins explicitly.
- Start in report-only mode, then enforce. Prefer `script-src` with nonces/`strict-dynamic` over long allow-lists.
- Related headers to coordinate with the backend/ops: `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors` (clickjacking), HSTS, COOP/COEP when needed.
- Use Subresource Integrity (`integrity` + `crossorigin`) for third-party scripts/styles loaded from CDNs; prefer self-hosting.

## Authentication integration and token storage
- Use established flows (OIDC / OAuth 2.0 Authorization Code + PKCE). Do not use the implicit flow or ROPC for new work.
- **Token storage (context-dependent trade-offs):**
  - `HttpOnly; Secure; SameSite` cookie set by the server/BFF: JavaScript cannot read it (resists XSS theft); needs CSRF protection. Generally the strongest browser option when the architecture permits.
  - In-memory (JS variable) access tokens with short lifetimes and refresh via secure cookie: no persistence across reloads; reduces exposure.
  - `localStorage`/`sessionStorage`: readable by any script on the origin, so XSS exposes tokens. Avoid for long-lived or refresh tokens; if the project uses it, note the risk and invest in XSS/CSP controls.
- Never place tokens, credentials or PII in URLs (they leak via history, logs, referrers).
- Clear tokens and cached data on logout; handle multi-tab logout.

## Sensitive data and configuration
- Anything in the bundle, source maps, environment variables prefixed for client exposure (`VITE_`, `NEXT_PUBLIC_`, `REACT_APP_`...), HTML or network responses is public. **No secrets, private keys, API secrets, database credentials or internal-only URLs in client code.** Public identifiers (publishable keys, client ids) are acceptable by design.
- If a third-party API needs a secret, proxy it through a backend.
- Do not log tokens, passwords, or PII to the console or analytics. Mask sensitive inputs (`type="password"`, `autocomplete` appropriate values), avoid caching sensitive pages (`Cache-Control` from server), and avoid putting sensitive values in `localStorage`.
- Consider disabling/limiting public source maps for production if the project's policy requires it; this is obscurity, not security.
- Do not commit `.env` files with real values.

## Secure communication
- HTTPS everywhere; avoid mixed content; no hardcoded `http://` endpoints in production.
- Configure CORS on the server with explicit origins; never use `*` with credentials. Do not "fix" CORS by disabling browser security.
- `postMessage`: always check `event.origin` and specify the target origin; validate message shape.
- Iframes: `sandbox`, `allow` attributes, and `frame-ancestors`; be careful embedding third-party content.

## Dependencies and supply chain
- Run `npm audit` (or equivalent) and review advisories; prioritise runtime, reachable vulnerabilities; avoid blind `audit fix --force`.
- Commit lock files; use `npm ci` in CI; consider lockfile and install-script scrutiny; avoid unmaintained or typo-squat-looking packages; prefer exact versions for new additions.
- Limit third-party scripts (analytics, tag managers, widgets); each runs with full page privileges.
- Keep frameworks and libraries patched; schedule upgrades rather than letting versions rot.

## Other browser-side concerns
- Open redirects: validate redirect targets (post-login `returnUrl`) against an allow-list or relative paths.
- Clickjacking: server `frame-ancestors`/`X-Frame-Options`.
- Prototype pollution: be careful with deep merges of untrusted objects; avoid `Object.assign` from raw JSON into config.
- ReDoS: avoid catastrophic regexes on user input.
- Local storage of user data: encrypt-at-rest in browsers is not a meaningful guarantee; do not store what you cannot afford to expose.
- Clipboard, geolocation, camera: request permissions in context; handle denial.

## Review prompts
Ask: where does untrusted data enter, where does it reach a sink, what happens if the client is modified, what is public in the bundle, and does the server independently enforce this?
