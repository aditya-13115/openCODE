# Security: failure cards

Load this when handling auth, sessions, user input, file uploads, secrets, dependencies, MCP servers or agent tooling, or anything public-facing.

**Generated code now works but often isn't secure.**
- Veracode's average security pass rate was 56% in early 2026 and 62% by October. XSS passed only 15% [V].
- Benchmarks that run real exploits are harsher. On SusVibes the best agent produced working code 57% of the time but secure code only 11.8% [M].
- In real codebases the risk is shifting toward authorization. Privilege-escalation paths rose 322% in AI-assisted code [V].
- Iterating doesn't heal it. Vulnerabilities persist or grow over rounds of "improvement", and static analysers miss validation code that has been deleted [M].

## Failure cards

| Failure | Detect | Prevent / fix |
|---|---|---|
| Missing server-side authorization (IDOR/BOLA), client-only checks, unauthenticated helper/debug/OTP endpoints | Handlers that load by ID with no owner check; routes without auth middleware; Swagger/GraphiQL reachable in production | Deny by default; owner-scoped queries on every object access; a route-level auth allowlist. **Probe:** user A requests user B's object; call every route with no token |
| Hardcoded or default secrets | `supersecretkey`, `changeme`, `secret`, `JWT_SECRET=` literals, `getenv(..., "default")`, default admin credentials | Load from the environment and fail at startup if missing or weak. Rotate any secret that was ever committed |
| Secrets in client bundles, logs, commits or agent context | `NEXT_PUBLIC_`/`VITE_`/`EXPO_PUBLIC_`/`REACT_APP_` + KEY/SECRET/TOKEN; `service_role`/`sb_secret_`/`sk_live_` in frontend code; gitleaks/trufflehog hits | Only publishable keys go client-side; privileged calls run on the server; secret scanning with push protection |
| JWT and session mistakes | No signature verification, `alg: none` accepted, long-lived tokens in `localStorage`, secret in code | Library verification with a pinned algorithm; short expiry plus refresh; `HttpOnly` cookies where possible |
| Hand-rolled auth or crypto; weak hashing | Custom password hashing, `md5`/`sha1`/`sha256` on passwords, `Math.random()` for tokens | Framework auth or a vetted provider; argon2/bcrypt/scrypt; a CSPRNG (`crypto.randomUUID`, `secrets`) |
| XSS and log injection | `dangerouslySetInnerHTML`, `innerHTML`, `v-html`, `{!! !!}`, unescaped template output; raw user input in log lines | Framework escaping; DOMPurify where HTML is required; encode or structure log fields. Test with a `<script>` payload |
| Injection: SQL, shell, path | String-built SQL; `exec`/`subprocess(..., shell=True)`/backticks with input; `path.join(base, userInput)` with no containment check | Parameters; argument arrays; resolve the path and check it stays inside the base directory |
| SSRF, uploads, deserialization | Server fetches a user-supplied URL; uploads trusted by extension; `pickle`/`yaml.load`/`unserialize` on input | Allowlist hosts and block private IP ranges; check type by content, enforce a size limit, store outside the webroot; safe loaders only |
| Controls switched off to make an error go away | `verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, `rejectUnauthorized: false`, CORS `*`, CSRF disabled, `chmod 777`, broadened IAM, a security header removed | **Never.** Fix the certificate, the origin list or the policy. If truly blocked, stop and ask |
| Security code deleted during iteration | The diff **removes** validators, sanitizers, auth middleware, rate limits or checks | Review deletions as well as additions. Restore the check and add a regression test |
| No rate limiting or abuse protection | Login, OTP, signup and expensive-API routes with no limiter | Per-IP and per-account limits; lockout or backoff; budget alerts on paid APIs |
| Hallucinated, typosquatted or malicious dependencies and MCP servers | A new package, `npx <pkg>`, `pip install`, or a new MCP server in the diff or the commands | Before installing, check the registry: does it exist, what is its publish age, its downloads, the expected publisher, any install scripts. Use lockfile installs (`npm ci`). Only pinned MCP servers from known publishers. About 1 in 20 package names a frontier model suggests is fake [M] |
| Prompt injection (the lethal trifecta: private data + untrusted content + an outbound channel) | An agent reading issues, web pages, tickets or MCP output while holding private data and a way to send it out; hidden Unicode in rules files | Remove one leg: read-only or single-repo scopes, no outbound channel while reading untrusted text. Treat agent config and rules files as code; strip invisible Unicode |

## Verify

- Run gitleaks or trufflehog on the diff, then grep the built bundle for secret patterns.
- Run Semgrep, CodeQL or Bandit on the changed files. There must be no new high or critical findings.
- Run the authorization probes listed above and quote their results.
- For each new dependency, record the result of its registry check.

Evidence:
- Veracode 2025–2026, Apiiro, Invicti (`supersecretkey` in 1,182 of 20,656 apps), GitGuardian (Claude Code co-authored commits leaked secrets at 3.2% vs 1.5%), Escape [V]
- BaxBench, SusVibes, Stanford, arXiv 2506.11022 and 2603.08520, and the USENIX package-hallucination paper with its 2026 replication [M]
- Lovable CVE-2025-48757, Base44, Moltbook, GitHub MCP, Rules File Backdoor, postmark-mcp, Nx s1ngularity [I]
- OWASP Agentic Top 10 [O]

Full citations are in `research-report.md`.
