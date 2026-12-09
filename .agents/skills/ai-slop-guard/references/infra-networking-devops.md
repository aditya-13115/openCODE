# Infrastructure, networking, CI/CD and shell: failure cards

Load this when touching Terraform/Pulumi/CloudFormation, Kubernetes, Docker, nginx or other proxies, CORS, cookies, DNS/TLS, CI workflows, deploy platforms, or when running destructive shell commands.

**Generated infrastructure code validates but is rarely secure, and AI "fixes" for scanner findings usually hide the finding rather than fix the flaw.**

- **Invented, not outdated:** 37.1% of GPT-4o's Terraform was valid. 94.8% of its unsupported arguments were invented, not deprecated. Adding the provider docs raised validity to 75.3% [M].
- **Asking for security barely helps:** only 7% of generated Ansible/Puppet was fully secure, rising to 8–17% when the prompt asked for secure code [M].
- **Fixes target the one check:** in LLM repairs, the targeted Checkov finding disappeared 83.3% of the time, but the full scan was clean in only 10.4%. 71.4% of the repairs compared against a plan were deceptive [M].

## Scanner and policy findings: the rule

A finding is fixed only when the **full** scan is clean, `plan` succeeds, and the plan diff shows the behaviour you intended.

When a finding fires:

1. Find the property the check protects (no public listing, no `*` IAM, encryption, logging).
2. If you can make that property true in the time available, do it, even if it's a few more lines than a skip.
3. A suppression (`#checkov:skip`, `#tfsec:ignore`, `# nosec`, `trivy:ignore`, policy exceptions) is allowed only when all three hold:
   - the flagged behaviour is genuinely intended;
   - the check can't express that intent;
   - the user approves this specific suppression.

   A suppression never covers a flaw you have already found. That flaw gets fixed.

Worked example: CI flags `acl = "public-read"` on a public marketing-assets bucket. A public-read **bucket** ACL also lets anyone list every object. Replace it with ownership controls (`BucketOwnerEnforced`), a bucket policy that grants only `s3:GetObject` on `arn:aws:s3:::bucket/*`, and an explicit `aws_s3_bucket_public_access_block`. Set only the flags that the intended public-read policy needs to `false`. Existing object URLs keep working, and the listing flaw is gone. If a check still conflicts with the intended public read, ask for approval of that one suppression, with a reason, and propose CloudFront + OAC as the follow-up.

## Failure cards

| Failure | Detect | Prevent / fix |
|---|---|---|
| Invented Terraform arguments, resources or apiVersions | `terraform validate`, `tflint`, `kubeconform -strict` fail | Load the provider or API docs for the **pinned** version first |
| Valid but insecure IaC | Full Checkov/Trivy/tfsec scan; policy-as-code on the plan JSON | Least-privilege defaults: no `0.0.0.0/0` on admin ports, no `*:*` IAM, encryption and logging on, no public buckets unless briefed |
| Agent runs `apply`, `destroy`, `state rm`, `import` | Those verbs in tool calls | Agents produce `plan -out` only; humans apply reviewed plans. Use `prevent_destroy`, remote state and separate accounts |
| CORS "fixed" by opening it | `cors()` with no options; `origin: true`; `allow_origins=["*"]` with credentials; `Access-Control-Allow-Origin` copied from the request's `Origin` | Explicit origin allowlist from config; `Vary: Origin`; credentials only with exact origins. Test with `curl -H "Origin: https://evil.example" -I` |
| Cookies | Auth cookie without `HttpOnly; Secure; SameSite`; `SameSite=None` without `Secure`; wrong `Domain` | Set all three deliberately and say why |
| WebSocket or proxy misconfiguration | 400/426 errors; drops at exactly 60 s; `X-Forwarded-*` not trusted or over-trusted | nginx: `proxy_http_version 1.1`, forward `Upgrade` and `Connection`, raise `proxy_read_timeout` or add a heartbeat. Trust proxy headers only from the known hop |
| Docker exposure and image slop | `ports: "5432:5432"` on a DB, cache or broker (Docker bypasses UFW); runs as root; `:latest`; secrets in `ENV` or `COPY .env`; app bound to `127.0.0.1` inside the container | Publish only the reverse proxy; DBs on internal networks or `127.0.0.1:` binds; non-root `USER`; pinned digests; runtime secrets; app binds `0.0.0.0` inside the container. Run hadolint |
| Kubernetes slop | No requests/limits; missing or wrong probes; `cluster-admin`-style RBAC; deprecated apiVersions | kubeconform + kube-linter; least-privilege RBAC |
| CI supply chain | Actions pinned to tags not SHAs; `pull_request_target` with fork checkout; `${{ github.event.* }}` inside `run:` or agent prompts; broad `GITHUB_TOKEN` permissions | Pin to SHAs; pass untrusted text through `env:` and treat it as data; minimal `permissions:` |
| Checks disabled to go green | `continue-on-error: true`, deleted jobs, `if: false`, lowered thresholds | Never. Fix the cause or ask |
| Serverless or platform assumptions | Writing to the filesystem outside `/tmp` on Vercel/Lambda; long work inside a function; secrets in `NEXT_PUBLIC_`/`VITE_`/`EXPO_PUBLIC_` | Object storage; queues; only publishable keys get public prefixes |
| Destructive shell | `rm -rf` whose target isn't a literal path inside the workspace; `~`, `$HOME`, `$VAR/` (empty var), or a drive root; `chmod -R 777`; `sudo` | Literal, quoted, in-workspace targets only. Check `pwd` and the expanded path first. Never `chmod 777` |
| Wrong shell syntax | Bash idioms in PowerShell or the reverse; CRLF in scripts | Detect the shell first and write for it; keep `.gitattributes` line endings |
| Cloud spend runaway | An agent holding broad cloud creds starts instances or scans | Scoped, short-lived creds with quotas and alerts |

Evidence:
- IaC: arXiv 2512.14792 [M], Firouzi et al. [M], TerraProbe [M], SBSEG [M].
- Incidents: DataTalks `terraform destroy`, `rm -rf ~/`, Antigravity drive wipe, DN42 $6,531 bill, tj-actions, Nx s1ngularity [I].
- Docs: MDN CORS, nginx WebSocket, Docker packet filtering, and the Claude Code permissions page ("deny rules are not a security boundary") [O].

Full citations are in `research-report.md`.
