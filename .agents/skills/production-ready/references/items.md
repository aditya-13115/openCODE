# Items: usual stage, proof and skip reason

The app's own facts decide the stage; these are the usual answers. The numbers are starting points, not standards: agree them with the owner.

## Now: data, money, access

| Item | Applies when | Proof | Skip when |
|---|---|---|---|
| Record ownership | Customers share tables | A asks for B's id on every read, change and delete route: 404 or 403 | One user, no accounts |
| Roles (RBAC) | People in one account may do different things | Lowest role calls each admin route directly: 403 | One login per account; ownership is what matters |
| SQL injection | Any SQL | Values go in as parameters; a `' OR 1=1 --` search returns nothing extra | No database |
| User text shown safely | Pages show what users typed | `<img src=x onerror=alert(1)>` appears as text | No user text |
| Input validation | Any form or API | Missing, too long and wrong-type fields give a clear 4xx, not a 500 | Static site |
| Passwords | You store them yourself | Argon2id with OWASP's current settings; old hashes upgraded at login; login still works, also after a rollback (first release code that reads both kinds, then the upgrade) | A sign-in provider holds them |
| Login cookie | Cookie sessions | `HttpOnly`, `Secure`, `SameSite` in the real response; logout ends the session on the server | No login |
| Rate limits | Login, signup, reset, paid or AI calls | The attempt over the limit gets 429; a normal user doesn't | Nothing to guess or pay for |
| Keys on the server | Any secret key | Search the built front end and Git history for it; replace any key found | No keys |
| Webhook signature | Payments or other webhooks | A forged message is refused; a missing secret refuses everything, so set it on the host before the release | No webhooks |
| Exactly once (idempotency) | Payments, webhooks, retries, double clicks | Same event or key twice: one row, one credit, one email | Read-only app |
| API timeouts | Any outside call | Point it at an address that never answers: the request ends in the set time with a clear error | No outside calls |
| Uploads | Users send files | Wrong type and too large are refused; files are private; photo location data removed | No uploads |
| Backup and restore | Any data you can't recreate | Automatic copy outside the host's disk, restored elsewhere, counts match. First row when real data exists | Everything is in Git |
| Migrations | A database that will change | They run on a copy of real data; the old code still works afterwards | No database |

## Before launch: the first week of real users

| Item | Applies when | Proof | Skip when |
|---|---|---|---|
| Integration tests | Any login, payment or data flow | They run before each deploy; each one was seen failing on broken code | Static site |
| Rollback | Every app | Do one: previous version back in minutes, data fine | - |
| Automated rollback | Many deploys a day | A bad test release goes back by itself | A person can do it in minutes |
| Error alerts | Every server app | Cause an error; the message reaches a person | Static site |
| Uptime check | Paying or outside users | Stop a test copy; the alert arrives | - |
| Structured logs | Server code | One request can be followed by its id; no passwords, tokens or personal data | Static site |
| p95 latency | Server code | The number is written in the table with its date and source | Static site |
| Empty, loading, error states | Every screen with data | Seen with no data, slow network, server error and expired login | - |
| Responsive layout | Every screen | No sideways scroll at 360, 768 and 1280 px | - |
| Accessibility | Every screen | Keyboard only works; contrast checked with a tool; every field has a label | - |
| Layout shifts | Images, fonts or late content | CLS 0.1 or less | Plain text pages |
| N+1 queries | Lists with related data | Query count is the same for 10 and 100 rows | No database |
| Pagination | A list that can pass about 200 rows | Largest real customer's list opens in the target time; totals still right | Lists stay short; check the largest |
| Debounced search | Search while typing | One request per pause; an old answer never replaces a newer one | Search on Enter |
| Photo size (WebP, lazy load) | Photos | First screen under about 1 MB; the main photo is not lazy-loaded | No photos |
| Compression (Brotli) | Text over the network | `content-encoding: br` or `gzip` in the live response | The host does it: one check is enough |
| Dependency check | Any packages | Audit shows no critical issue; lock file committed | - |
| Personal data | Names, phones, photos | Consent, deletion and retention are written down; the owner had the law checked | None held |

## At a number: only when measured

| Item | Start when | Try first | Watch out |
|---|---|---|---|
| Redis cache | p95 over 500 ms for a week and the same reads repeat | Fix the query, add an index, cache in the process | Old data after a change |
| Job queue | Work over about 2 s inside a request, or it must survive a restart | The framework's background task with a saved status | Jobs run twice: make them exactly-once |
| Stateless servers | A second server is planned, or a deploy signs people out | Sessions in the database, files in object storage | - |
| Horizontal scaling, load balancer | CPU over 70% in busy hours, or no downtime is allowed | A bigger server | SQLite or a local disk must move first |
| Circuit breaker | An outside service often fails and slows the rest | Timeout, one retry, a clear message | - |
| OpenTelemetry tracing | Requests cross three or more services | Logs with a request id | Cost and personal data in traces |

## Polish: when the wait or jump is visible

| Item | Applies when | Skip when |
|---|---|---|
| Skeleton loaders | A screen takes over about 300 ms | Faster than that: they flicker |
| Optimistic UI | Small changes that can be undone, with a visible undo on failure | Payments, deletes, bookings: show the server's answer |
| Page transitions | The jump confuses people; reduced motion is respected | It only decorates |
