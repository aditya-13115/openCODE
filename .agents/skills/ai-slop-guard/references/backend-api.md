# Backend and APIs: failure cards

Load when writing handlers, services, background jobs, webhooks, retries or third-party integrations.

**Failures cluster on the error path and under concurrency, the two places a happy-path demo never reaches.** When the bug was a swallowed error, frontier agents left it in place 9.7–31% of the time. In 62% of the wrong repairs they narrowed the exception type but kept the silent fallback. Plain CI accepted 85.8% of those wrong repairs. Adding a **witness test** that exercises the documented error path cut failures to 0–6% [M].

## Before writing

- If the handler calls an SDK or external API, open the docs for the **installed** SDK version. On rare APIs, over half of GPT-4o's failures called methods that don't exist [M, 2024].
- Find out who consumes this endpoint or response. Response shapes, status codes, field names and paths are public contracts.
- Write down which operations have side effects (charge, send, publish, grant, write). Each one needs an idempotency story.

## Failure cards

| Failure | Detect (diff / test) | Prevent / fix |
|---|---|---|
| Swallowed errors and silent fallbacks | A `catch` or `except` whose body returns a constant (`[]`, `None`, `{}`, a default) or only logs; `except Exception: pass`; a narrowed exception type that still returns a fallback; a batch job that exits 0 after failures | Catch only what you can handle meaningfully. Documented errors propagate. Batch jobs report failures and exit non-zero. **Write a witness test that forces the error path, then remove the fallback.** |
| Retry around a non-idempotent side effect | A retry or backoff wrapper around a charge, send or insert; an idempotency key generated *inside* the loop | Create the key once, outside the retry boundary. Retry only transient, idempotent operations, with bounded, logged attempts. Test the case where the first attempt times out after the server already acted |
| Webhook check-then-act; duplicate delivery | Read-then-write on event state; no unique constraint on the event ID | Dedupe in the database: a unique constraint plus `INSERT … ON CONFLICT DO NOTHING RETURNING`, with the side effect only when a row was inserted. Do it all in one transaction. Test N concurrent deliveries |
| Webhook signature check broken by body parsing | Verification runs after a global `express.json()` or framework body parser | Raw-body route; verify in constant time; enforce timestamp tolerance |
| Hallucinated or outdated SDK calls | Calls missing from the installed type definitions; typecheck fails | Use only documented calls for the installed version; contract test against the provider's sandbox |
| Silent contract change | Diff touches DTOs, serializers, OpenAPI or status codes with no version or approval; a persisted field renamed in code only | Additive changes only unless approved. Use expand → migrate → contract for renames. Diff the OpenAPI spec in CI |
| Unbounded queries; no input validation; mass assignment | List handlers without `LIMIT` or a cursor; `Model.create(req.body)`, `**request.json()` | Default and maximum page size; allow-listed input schema (Zod, Pydantic, class-validator) at the boundary |
| Time bugs | Naive `datetime.now()`, `new Date()` for business days; cron with no explicit TZ; DST double fires | Store UTC. Compute business dates in the named zone. Log the effective window |
| Work in the request path; missing timeouts | Long jobs inside handlers; outbound HTTP with no timeout | Queue with a dead-letter path; a timeout on every outbound call |
| Blocking calls in async handlers | `requests`, `time.sleep` or sync DB drivers inside `async def`; unawaited promises | Async clients, or run in a threadpool; lint for floating promises |
| Secrets defaulted or leaked | `os.getenv("JWT_SECRET", "supersecret")`; secrets in logs; stack traces in responses | Fail at startup if a secret is missing or weak. Structured logs with redaction. Generic error bodies with a correlation ID |
| Over-engineering | Diff far larger than the task; new framework or abstraction layer for one call site | Ask what the minimal fix is and why each layer exists; delete what doesn't earn its place |
| Mocked integration presented as working | Tests mock your own DB or queue; report says "integration works" | Mock only services you don't control. Test your own DB and queue for real (containers or a local instance). Say "mock", "sandbox" or "live" in the report |

## Must-have tests for side-effecting code

1. The documented error path (witness test), which fails on the old code.
2. Duplicate delivery, or N concurrent deliveries, produces exactly one side effect.
3. First attempt times out after the server acted, then the retry runs: exactly one side effect.
4. Authorization: user A can't read or modify user B's object; an unauthenticated client is refused.

Evidence:
- "Green CI, Swallowed Errors", arXiv 2612.02421 [M].
- CloudAPIBench [M, 2024].
- CodeRabbit: about 2x more error-handling and concurrency gaps in AI PRs [V].
- Double-charge, cron-UTC and renamed-field incidents [P].
- Stripe signature docs [O].

Citations are in `research-report.md`.
