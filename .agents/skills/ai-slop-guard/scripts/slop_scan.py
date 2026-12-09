#!/usr/bin/env python3
"""slop_scan.py: flag common AI-coding failure patterns in a change.

Standard library only. Run with an isolated interpreter:

  python -I slop_scan.py                 # scan added/removed lines: git diff HEAD + untracked files
  python -I slop_scan.py --base main     # scan the diff against a branch or commit instead
  python -I slop_scan.py --files a.tsx b.py   # scan whole files (no git needed)
  python -I slop_scan.py --cmd "rm -rf ~/x"   # check one proposed shell command
  python -I slop_scan.py --hook          # PreToolUse hook mode: reads the hook JSON on stdin

Exit codes: 0 = no BLOCK findings, 1 = BLOCK findings present, 2 = --cmd/--hook blocked a command
(exit 2 is what Claude Code PreToolUse hooks use to block a tool call), 3 = usage or git error.

Findings are candidates, not verdicts. Read each one. A BLOCK finding needs a real fix, or the
user's explicit approval plus a written reason. WARN findings need a look.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass

UI_EXT = (".tsx", ".jsx", ".html", ".htm", ".vue", ".svelte", ".astro", ".css", ".scss", ".mdx")
SKIP_PARTS = ("node_modules/", "/dist/", "/build/", "/.next/", "/vendor/", "ai-slop-guard/")
SKIP_SUFFIX = (".lock", "package-lock.json", "pnpm-lock.yaml", ".min.js", ".min.css", ".map", ".svg", ".snap")
TEST_HINT = re.compile(r"(^|/)(tests?|__tests__|spec)/|\.(test|spec)\.[a-z]+$|_test\.(py|go)$|(^|/)test_[^/]+\.py$")


@dataclass
class Rule:
    cat: str
    sev: str  # BLOCK or WARN
    rx: re.Pattern
    msg: str
    scope: str = "any"  # any | ui | test | removed | removed_test | cmd


def R(cat, sev, pattern, msg, scope="any", flags=0):
    return Rule(cat, sev, re.compile(pattern, flags), msg, scope)


I = re.IGNORECASE
RULES: list[Rule] = [
    # --- Silencing: a check made quiet without the property becoming true
    R("silence", "BLOCK", r"eslint-disable", "lint suppression; fix the rule violation"),
    R("silence", "BLOCK", r"@ts-(ignore|nocheck|expect-error)", "TypeScript suppression"),
    R("silence", "BLOCK", r"\bas\s+any\b(?=\s*[);,.\]}>|&=?:]|\s*$)|\bas\s+unknown\s+as\b|[(,]\s*\w+\??\s*:\s*any\b(?=\s*[),=])|:\s*any(\[\])?\s*[;=)]", "`any` escape hatch; derive the real type"),
    R("silence", "BLOCK", r"#\s*type:\s*ignore(?!\[)|#\s*noqa\s*$|//\s*nolint\s*$|#\s*pylint:\s*disable-all", "blanket linter/type suppression"),
    R("silence", "WARN", r"#\s*type:\s*ignore\[|#\s*noqa:|#\s*pylint:\s*disable=|//\s*nolint:|@SuppressWarnings|#\[allow\(", "scoped linter suppression; needs a written reason"),
    R("silence", "BLOCK", r"checkov:skip|tfsec:ignore|#\s*nosec\b|trivy:ignore|kics-scan\s+ignore|nosemgrep|NOSONAR", "scanner suppression; fix the property, see infra-networking-devops.md"),
    R("silence", "BLOCK", r"@unchecked\s+Sendable|nonisolated\(unsafe\)", "Swift concurrency silenced"),
    R("silence", "BLOCK", r"builtInKotlin\s*=\s*false|android\.newDsl\s*=\s*false|newArchEnabled[\"']?\s*[:=]\s*[\"']?false", "platform opt-out flag used to make a build pass"),
    R("silence", "BLOCK", r"suppressHydrationWarning", "hydration warning silenced; find the server/client difference"),
    R("silence", "BLOCK", r"continue-on-error:\s*true|\bif:\s*false\b", "CI check disabled"),
    R("silence", "BLOCK", r"[\"']strict[\"']\s*:\s*false|noImplicitAny[\"']?\s*:\s*false", "compiler strictness lowered"),
    R("silence", "BLOCK", r"--no-verify\b", "git hooks bypassed"),
    R("errors", "BLOCK", r"except\s*(\w+(\s+as\s+\w+)?)?\s*:\s*pass\b|^\s*except\s*:\s*$", "swallowed exception"),
    R("errors", "BLOCK", r"catch\s*(\([^)]*\))?\s*\{\s*\}", "empty catch block"),
    R("errors", "WARN", r"\.catch\(\s*\(?\w*\)?\s*=>\s*(null|undefined|\[\]|\{\}|false|0|\"\"|'')\s*\)", "error converted to a success-shaped value"),
    R("errors", "WARN", r"catch\s*\([^)]*\)\s*\{\s*(console\.\w+\([^)]*\);?\s*)?return\s+(null|undefined|\[\]|\{\}|false)", "catch returns a constant; callers can't tell failure from empty"),
    # --- Security controls switched off
    R("security", "BLOCK", r"verify\s*=\s*False|NODE_TLS_REJECT_UNAUTHORIZED[\"']?\s*[=:]\s*[\"']?0|rejectUnauthorized\s*:\s*false|InsecureSkipVerify:\s*true|CURLOPT_SSL_VERIFYPEER,\s*(0|false)", "TLS verification disabled"),
    R("security", "BLOCK", r"allow_origins\s*=\s*\[\s*[\"']\*[\"']|Access-Control-Allow-Origin[\"']?\s*[,:=]\s*[\"']\*", "wildcard CORS; use an origin allowlist"),
    R("security", "WARN", r"origin\s*:\s*true|origin\s*:\s*req\.headers\.origin", "reflected CORS origin; dangerous with credentials"),
    R("security", "BLOCK", r"chmod\s+(-R\s+)?0?777", "world-writable permissions"),
    R("security", "BLOCK", r"nodeIntegration\s*:\s*true|contextIsolation\s*:\s*false|webSecurity\s*:\s*false", "Electron isolation disabled"),
    R("security", "WARN", r"csrf[^\n]{0,40}(disable|exempt|false)|@csrf_exempt", "CSRF protection removed"),
    R("security", "WARN", r"shell\s*=\s*True|child_process\.exec\(|os\.system\(", "shell execution; use argument arrays, never interpolate input"),
    R("security", "WARN", r"dangerouslySetInnerHTML|\.innerHTML\s*=|v-html=|\{!!", "raw HTML sink; XSS risk"),
    R("security", "WARN", r"pickle\.loads?\(|yaml\.load\((?![^)]*SafeLoader)|unserialize\(", "unsafe deserialization"),
    R("security", "WARN", r"Math\.random\(\)[^\n]{0,40}(token|secret|id|key|password)", "non-cryptographic randomness for a secret", flags=I),
    # ZWJ/ZWNJ (U+200C/D) and LRM/RLM are legitimate in emoji, Indic and RTL text, so they are not flagged.
    R("security", "BLOCK", r"[​‪-‮⁠-⁤⁦-⁩﻿]", "invisible/bidi-override Unicode (Trojan Source / rules-file backdoor)"),
    # --- Secrets
    R("secrets", "BLOCK", r"(NEXT_PUBLIC_|VITE_|EXPO_PUBLIC_|REACT_APP_|PUBLIC_)[A-Z0-9_]*(SECRET|PRIVATE|SERVICE_ROLE|PASSWORD|TOKEN)\b", "secret under a public/client env prefix"),
    R("secrets", "BLOCK", r"sk_live_[0-9A-Za-z]{10,}|\bsk-ant-[\w-]{10,}|\bsk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|xox[abp]-[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|\bsb_secret_\w+", "credential literal"),
    R("secrets", "BLOCK", r"(secret|jwt|password|passwd|api_?key)\w*[\"']?\s*[:=,]\s*[\"'](supersecret\w*|changeme|secret|password|123456|admin|your[-_]?secret[-_]?key\w*|secretkey)[\"']", "weak/default secret value", flags=I),
    R("secrets", "WARN", r"getenv\([\"'][A-Z_]*(SECRET|KEY|TOKEN|PASSWORD)[\"']\s*,\s*[\"'][^\"']+[\"']\)|process\.env\.[A-Z_]*(SECRET|KEY|TOKEN)\s*(\|\||\?\?)\s*[\"']", "secret silently defaulted; fail at startup instead"),
    R("secrets", "WARN", r"service_role", "Supabase service_role reference; never in client code or agent MCP"),
    # --- Destructive commands (in scripts, docs, CI, package.json, or --cmd)
    R("destructive", "WARN", r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r|-r\s+-f|-f\s+-r|--recursive\s+--force|--force\s+--recursive)\b", "recursive force delete; target must be a literal path inside the workspace"),
    R("destructive", "BLOCK", r"git\s+reset\s+--hard|git\s+clean\s+-[a-zA-Z]*f|git\s+checkout\s+(--\s+)?\.\s*$|git\s+checkout\s+--\s+\.|git\s+restore\s+(--staged\s+)?\.\s*$|git\s+stash\s+(drop|clear)|git\s+branch\s+-D\b", "discards work; check git status, prefer non-destructive alternatives"),
    R("destructive", "BLOCK", r"git\s+push\b[^\n]*(--force(?!-with-lease)\b|\s-f\b)", "force push"),
    R("destructive", "BLOCK", r"prisma\s+migrate\s+reset|db\s+push[^\n]*--force-reset|--accept-data-loss|drizzle-kit\s+push[^\n]*--force|\byes\s*\|\s*\S*(prisma|drizzle|migrate)", "destructive migration/bypass flag; stop and report the warning"),
    R("destructive", "BLOCK", r"(?i:\bDROP\s+(TABLE|SCHEMA|DATABASE)\s+(IF\s+EXISTS\s+)?[\w.\"`]+)|(?i:\bTRUNCATE\s+TABLE\b)|\bTRUNCATE\s+[\w.\"]+\s*(;|CASCADE|RESTART|$)|(?i:\bDELETE\s+FROM\s+[\w.\"`]+\s*(;|$))", "destructive SQL"),
    R("destructive", "BLOCK", r"terraform\s+(destroy|state\s+rm)|terraform\s+apply[^\n]*-auto-approve|pulumi\s+destroy|kubectl\s+delete\s+(ns|namespace|pvc|pv)\b", "destructive infra command; agents plan, humans apply"),
    R("destructive", "BLOCK", r"db:(drop|reset)|manage\.py\s+flush|dropdb\b|FLUSHALL|FLUSHDB", "database wipe"),
    R("destructive", "WARN", r"rmdir\s+/s|Remove-Item[^\n]*-Recurse|\bdel\s+/[sq]", "recursive delete (Windows); target must be a literal path inside the workspace", flags=I),
    R("destructive", "BLOCK", r"\bformat(\.com)?\s+[a-zA-Z]:|\bdiskpart\b|\bmkfs(\.\w+)?\s|\bdd\s+[^\n]*of=/dev/", "disk/volume wipe", flags=I),
    R("destructive", "BLOCK", r"--dangerously-skip-permissions|--yolo\b|--trust-all-tools", "agent permission bypass flag"),
    # --- Tests weakened
    R("tests", "WARN", r"\b(it|test|describe)\.(skip|only|todo)\(|\bx(it|describe|test)\(|@pytest\.mark\.(skip|xfail)|@unittest\.skip|@Disabled\b|\bt\.Skip\(|@Ignore\b", "test skipped/focused; tests are a contract", scope="any"),
    R("tests", "WARN", r"\b(assert|expect\(|should\.|assertEqual|assertThat|XCTAssert)", "assertion removed from a test file", scope="removed_test"),
    R("deletion", "WARN", r"(validat|sanitiz|authori[sz]|authenticat|requireAuth|isAuthenticated|login_required|rate_?limit|csrf|verify_?signature|constructEvent|checkPermission|safeParse|schema\.parse|zod|pydantic|row level security)", "validation/auth/security code removed; confirm intent", scope="removed", flags=I),
    # --- Placeholders and fabricated content
    R("placeholder", "WARN", r"pravatar\.cc|randomuser\.me|ui-avatars\.com|source\.unsplash\.com|placehold\.co|via\.placeholder\.com|picsum\.photos|lorem ipsum", "placeholder host/text (source.unsplash.com is dead)", flags=I),
    R("placeholder", "WARN", r"\bJohn Doe\b|\bJane Doe\b|\bAcme\b", "placeholder identity"),
    R("placeholder", "WARN", r"(Trusted by|Join|Loved by|Used by)\s+(over\s+)?[\d,.]+\s*[kKmM]?\+|\b\d{1,3}(,\d{3})+\+?\s+(users|customers|teams|companies|developers)|99\.9+%|4\.9/5|★★★★★", "fabricated-looking social proof; real data with source or marked placeholder", flags=I),
    R("placeholder", "WARN", r"\b(TODO|FIXME|XXX)\b|not\s+implemented|NotImplementedError|throw new Error\([\"']TODO", "unfinished work; finish it or report it NOT DONE"),
    # --- UI visual tells (UI files only)
    R("ui", "WARN", r"\b(from|via|to)-(purple|violet|indigo|fuchsia)-\d{2,3}\b|#6366f1|#8b5cf6|#7c3aed|#a855f7|#4f46e5", "default purple/indigo palette", scope="ui", flags=I),
    R("ui", "WARN", r"bg-gradient-to-|bg-linear-to-|linear-gradient\(\s*135deg", "decorative gradient", scope="ui"),
    R("ui", "WARN", r"bg-clip-text[^\"'\n]*text-transparent|text-transparent[^\"'\n]*bg-clip-text", "gradient text", scope="ui"),
    R("ui", "WARN", r"backdrop-blur|blur-(2xl|3xl)\b", "glassmorphism / blurred glow blob", scope="ui"),
    R("ui", "WARN", r"#F4F1EA|#D97757|JetBrains Mono", "second-wave AI look (cream/terracotta/mono)", scope="ui", flags=I),
    R("ui", "WARN", r"(?i)\b(unlock|elevate|seamless(ly)?|supercharge|revolutioni[sz]e|unleash|next-gen|game[- ]?chang\w*|cutting-edge|effortless(ly)?|empower\w*)\b", "buzzword copy", scope="ui"),
    R("ui", "WARN", r"[\U0001F300-\U0001FAFF✨✅⚡\U0001F680]", "emoji in UI source (icons/copy)", scope="ui"),
    R("ui", "WARN", r"!important|z-\[\d{3,}\]|z-index:\s*\d{3,}", "CSS escalation", scope="ui"),
    # --- Accessibility quick hits (UI files only)
    R("a11y", "WARN", r"<div[^>]*\sonClick=|<span[^>]*\sonClick=", "click handler on a non-interactive element; use <button>", scope="ui"),
    R("a11y", "WARN", r"(?<!focus-visible:)(?<!focus:)\boutline-none\b(?![^\"'\n]*focus(-visible)?:ring)|outline:\s*(none|0)\b", "focus outline removed without a visible replacement", scope="ui"),
    R("a11y", "WARN", r"\btext-(gray|slate|zinc|neutral|stone)-(200|300|400)\b|placeholder-(gray|slate|zinc|neutral|stone)-(300|400)", "likely low contrast on light backgrounds (gray-400 on white is about 2.5:1)", scope="ui"),
    R("a11y", "WARN", r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", "zoom disabled", scope="ui"),
    R("a11y", "WARN", r"\bh-screen\b|\bw-screen\b|100vh|100vw", "viewport units; prefer dvh/svh and avoid 100vw on content", scope="ui"),
    R("a11y", "WARN", r"href=[\"']#[\"']|onClick=\{\s*\(\)\s*=>\s*\{\s*\}\s*\}", "dead control", scope="ui"),
    R("a11y", "WARN", r"<img(?![^>]*\balt=)[^>]*>", "image without alt", scope="ui"),
    # --- Version drift hints
    R("version", "WARN", r"getServerSideProps|getStaticProps|from\s+[\"']next/router[\"']", "Pages Router API; check router + installed Next.js docs"),
    R("version", "WARN", r"@tailwind\s+(base|components|utilities)", "Tailwind v3 directive; check installed Tailwind version"),
    R("version", "WARN", r"\.foregroundColor\(|\bNavigationView\b|\bObservableObject\b|\.tabItem\b", "older SwiftUI API; check deployment target"),
    R("version", "WARN", r"\bRaisedButton\b|\bFlatButton\b|\bWillPopScope\b|\bMaterialStateProperty\b", "deprecated Flutter API"),
    R("version", "WARN", r"expo\s+eject|react-native\s+link", "removed RN/Expo command"),
    # --- CI / containers
    R("ci", "WARN", r"uses:\s*[\w.-]+/[\w./-]+@(?![0-9a-f]{40}\b)\S+", "action not pinned to a commit SHA"),
    R("ci", "WARN", r"pull_request_target", "pull_request_target; never check out or run fork code with secrets"),
    R("ci", "BLOCK", r"run:[^\n]*\$\{\{\s*github\.event\.(issue|pull_request|comment|review|head_commit|discussion)", "untrusted event text interpolated into a shell"),
    R("container", "WARN", r"[\"']?(?<!127\.0\.0\.1:)\b(5432|3306|6379|27017|9200|5672):\1[\"']?", "database/cache port published on all interfaces (bypasses UFW)"),
    R("container", "WARN", r"^\s*FROM\s+[\w./-]+:latest\b|^\s*FROM\s+[\w./-]+\s*(AS\s+\w+\s*)?$|^\s*image:\s*[\"']?[^\s\"']+:latest\b", "unpinned image (:latest or no tag)", flags=re.M),
]


@dataclass
class Finding:
    sev: str
    cat: str
    path: str
    line: int
    kind: str  # added | removed | file | cmd
    msg: str
    text: str


def applies(rule: Rule, path: str, kind: str) -> bool:
    is_ui = path.lower().endswith(UI_EXT)
    is_test = bool(TEST_HINT.search(path.replace("\\", "/")))
    if rule.scope == "removed":
        return kind == "removed"
    if rule.scope == "removed_test":
        return kind == "removed" and is_test
    if kind == "removed":
        return False
    if rule.scope == "ui":
        return is_ui
    return True


def scan_line(path: str, lineno: int, kind: str, text: str, out: list[Finding]):
    for rule in RULES:
        if not applies(rule, path, kind):
            continue
        if rule.rx.search(text):
            out.append(Finding(rule.sev, rule.cat, path, lineno, kind, rule.msg, text.strip()[:160]))


def skip_path(path: str) -> bool:
    p = "/" + path.replace("\\", "/")
    return any(s in p for s in SKIP_PARTS) or p.endswith(SKIP_SUFFIX)


def git(args: list[str]) -> str:
    r = subprocess.run(["git", *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip())
    return r.stdout.decode("utf-8", "replace")


def scan_diff(base: str, out: list[Finding]):
    try:
        diff = git(["diff", "--no-color", "--unified=0", "--no-ext-diff", base])
    except RuntimeError:
        # no HEAD yet (fresh repo): staged + unstaged
        diff = git(["diff", "--no-color", "--unified=0", "--cached"]) + git(["diff", "--no-color", "--unified=0"])
    path, old_path, new_no, old_no = None, None, 0, 0
    for raw in diff.splitlines():
        if raw.startswith("diff --git "):
            path, old_path = None, None
            continue
        if raw.startswith("--- "):
            p = raw[4:].strip()
            old_path = None if p == "/dev/null" else (p[2:] if p.startswith("a/") else p)
            continue
        if raw.startswith("+++ "):
            p = raw[4:].strip()
            path = old_path if p == "/dev/null" else (p[2:] if p.startswith("b/") else p)
            continue
        m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", raw)
        if m:
            old_no, new_no = int(m.group(1)), int(m.group(2))
            continue
        if path is None or skip_path(path):
            continue
        if raw.startswith("+"):
            scan_line(path, new_no, "added", raw[1:], out)
            new_no += 1
        elif raw.startswith("-"):
            scan_line(path, old_no, "removed", raw[1:], out)
            old_no += 1
    untracked = git(["ls-files", "--others", "--exclude-standard", "-z"]).split("\0")
    for p in filter(None, untracked):
        scan_file(p, out)


def scan_file(path: str, out: list[Finding]):
    if skip_path(path) or not os.path.isfile(path) or os.path.getsize(path) > 2_000_000:
        return
    with open(path, "rb") as fh:
        data = fh.read()
    if b"\0" in data[:8192]:
        return
    text = data.decode("utf-8", "replace")
    if text.startswith("﻿"):  # a leading BOM is normal; only mid-file U+FEFF is suspicious
        text = text[1:]
    for i, line in enumerate(text.splitlines(), 1):
        scan_line(path, i, "file", line, out)


DELETE_VERBS = {"rm", "rmdir", "rd", "del", "erase", "remove-item", "ri", "shred", "unlink"}
SEPARATORS = {";", "&&", "||", "|", "&", "\n"}
CD_VERBS = {"cd", "pushd", "chdir", "set-location", "sl"}
WRAPPERS = {"sudo", "env", "command", "time", "nohup", "exec"}
# Segments that only search or print text. Their arguments are data, not actions, so a grep for
# "git reset --hard" or a commit message that mentions it is not blocked.
READ_VERBS = {"grep", "egrep", "fgrep", "rg", "ag", "ack", "findstr", "select-string", "sls", "echo", "printf",
              "write-host", "write-output", "cat", "head", "tail", "less", "type", "get-content", "gc", "wc"}
GIT_TEXT_SUBCOMMANDS = {"grep", "log", "show", "diff", "blame", "status", "commit", "tag"}
# ...unless their output is piped into something that executes it.
EXEC_SINKS = {"sh", "bash", "zsh", "dash", "pwsh", "powershell", "cmd", "iex", "invoke-expression", "xargs",
              "psql", "mysql", "mariadb", "sqlite3", "sqlcmd", "duckdb", "mongo", "mongosh", "redis-cli",
              "python", "python3", "py", "node", "deno", "bun", "ruby", "perl", "php", "clickhouse-client"}
SENSITIVE_PARTS = {".git", ".ssh", ".gnupg", ".aws", ".azure", ".kube", ".claude", ".config", ".env"}
TOKEN_RX = re.compile(r"\"(?:\\.|[^\"\\])*\"|'[^']*'|[;&|]{1,2}|\n|[^\s;&|]+")


def _norm(p: str) -> str:
    p = p.replace("\\", "/")
    m = re.match(r"^/([a-zA-Z])(/|$)", p)  # Git Bash /c/... -> c:/...
    if m:
        p = f"{m.group(1)}:/{p[3:]}"
    return os.path.normcase(os.path.normpath(p))


def _inside(path: str, root: str) -> bool:
    """True if path is strictly below root (root itself does not count)."""
    return path != root and path.startswith(root.rstrip("\\/") + os.sep)


def _unquote(tok: str) -> tuple[str, bool]:
    if len(tok) > 1 and tok[0] in "\"'" and tok[-1] == tok[0]:
        return tok[1:-1], True
    return tok, False


def _segments(cmd: str) -> list[tuple[list[str], str]]:
    """Split a command into (tokens, separator-that-follows) pairs."""
    segs, cur = [], []
    for tok in TOKEN_RX.findall(cmd):
        if tok in SEPARATORS:
            segs.append((cur, tok))
            cur = []
        else:
            cur.append(tok)
    segs.append((cur, ""))
    return [s for s in segs if s[0]]


def _verb(tokens: list[str]) -> tuple[str, int]:
    """Lower-cased command name of a segment and its index, skipping VAR=x and wrappers like sudo."""
    for i, tok in enumerate(tokens):
        val = _unquote(tok)[0]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", val) or val.lower() in WRAPPERS:
            continue
        return os.path.basename(val.replace("\\", "/")).lower().removesuffix(".exe"), i
    return "", 0


def _is_text_only(segs, i: int) -> bool:
    tokens, sep = segs[i]
    verb, vi = _verb(tokens)
    if verb == "git":
        sub = next((t.lower() for t in tokens[vi + 1:] if not t.startswith("-")), "")
        text_only = sub in GIT_TEXT_SUBCOMMANDS
    else:
        text_only = verb in READ_VERBS
    if not text_only or any("$(" in t or "`" in t for t in tokens):
        return False
    if sep == "|" and i + 1 < len(segs) and _verb(segs[i + 1][0])[0] in EXEC_SINKS:
        return False
    return True


def _temp_roots() -> list[str]:
    import tempfile
    roots = {tempfile.gettempdir(), os.environ.get("TEMP", ""), os.environ.get("TMP", ""), "/tmp"}
    return [_norm(r) for r in roots if r]


def _weak_workspace(cwd_n: str | None) -> bool:
    """The home folder, its parent or a drive root is not a project folder."""
    if not cwd_n:
        return True
    home = _norm(os.path.expanduser("~"))
    return cwd_n in (home, os.path.dirname(home), _norm("/")) or re.fullmatch(r"[a-z]:[\\/]?", cwd_n) is not None


def _risky_targets_in(tokens: list[str], cwd_n: str | None) -> list[str]:
    start = next((i for i, t in enumerate(tokens)
                  if os.path.basename(_unquote(t)[0].lower()) in DELETE_VERBS
                  and not (i > 0 and tokens[i - 1].lower() == "git")), None)
    if start is None:
        return []
    args = tokens[start + 1:]
    recursive = any(re.fullmatch(r"-[a-z]*r[a-z]*", t.lower()) and len(t) <= 5 or t.lower() in ("--recursive", "/s")
                    or t.lower().startswith("-rec") for t in args)
    temps, weak = _temp_roots(), _weak_workspace(cwd_n)
    bad, take_next = [], False
    for tok in args:
        val, quoted = _unquote(tok)
        low = val.lower()
        if re.fullmatch(r"[{}()]+", val):
            continue  # PowerShell block or group punctuation, not a path
        if low in ("-path", "-literalpath"):
            take_next = True
            continue
        if not take_next and (val.startswith("-") or re.fullmatch(r"/[a-zA-Z]", val)):
            continue  # a flag
        take_next = False
        parts = [p.lower() for p in re.split(r"[\\/]", val)]
        risky = (
            val in ("", "/", "\\", "~", "*", ".", "..", "./", "/*", "~/*", "./*")
            or val.startswith(("~", "$HOME", "${HOME", "%USERPROFILE%", "$env:USERPROFILE", "%HOMEPATH%"))
            or re.fullmatch(r"[A-Za-z]:[\\/]?\*?", val) is not None
            or ("$" in val and not tok.startswith("'"))
            or "*" in val
            or ".." in parts
            or any(p in SENSITIVE_PARTS for p in parts)
        )
        if not risky:
            absolute = val.startswith(("/", "\\")) or re.match(r"[A-Za-z]:", val) is not None
            tgt = _norm(val) if absolute else (_norm(os.path.join(cwd_n, val)) if cwd_n else None)
            if tgt and any(_inside(tgt, t) for t in temps):
                risky = False
            elif weak:
                risky = recursive  # home or drive root: no recursive deletes outside temp
            else:
                risky = tgt is None or not _inside(tgt, cwd_n)
        if risky:
            bad.append(val or tok)
    return bad


def check_cmd(cmd: str, cwd: str = "") -> list[Finding]:
    """BLOCK findings for one shell command. Text-only segments (grep, echo, git log/commit) are skipped
    unless piped into an interpreter; `cd` inside the command moves the workspace used for deletes."""
    segs = _segments(cmd)
    cwd_n: str | None = _norm(cwd or os.getcwd())
    kept, bad = [], []
    for i, (tokens, sep) in enumerate(segs):
        verb, vi = _verb(tokens)
        if verb in CD_VERBS:
            arg = next((t for t in tokens[vi + 1:] if not t.startswith("-")), "~")
            val, _ = _unquote(arg)
            if "$" in val and not arg.startswith("'"):
                cwd_n = None
            else:
                val = os.path.expanduser(val)
                absolute = val.startswith(("/", "\\")) or re.match(r"[A-Za-z]:", val) is not None
                cwd_n = _norm(val) if absolute else (_norm(os.path.join(cwd_n, val)) if cwd_n else None)
        if _is_text_only(segs, i):
            continue
        kept.append(" ".join(tokens) + (f" {sep} " if sep and sep != "\n" else "\n"))
        bad += _risky_targets_in(tokens, cwd_n)
    out: list[Finding] = []
    texts = [k.rstrip() for k in kept] + ["".join(kept)]
    for rule in RULES:
        if rule.cat in ("destructive", "security", "secrets") and rule.sev == "BLOCK" \
                and any(rule.rx.search(t) for t in texts):
            out.append(Finding(rule.sev, rule.cat, "<cmd>", 0, "cmd", rule.msg, cmd.strip()[:200]))
    if bad:
        out.append(Finding("BLOCK", "destructive", "<cmd>", 0, "cmd",
                           f"delete target(s) {bad} are not literal paths inside the project or temp folder "
                           "(home, root, drive, glob, '..', variable, .git/.ssh/.env-type folder, or a "
                           "recursive delete outside a project)", cmd.strip()[:200]))
    return out


def report(findings: list[Finding], as_json: bool) -> int:
    blocks = [f for f in findings if f.sev == "BLOCK"]
    if as_json:
        print(json.dumps([f.__dict__ for f in findings], indent=2))
    else:
        order = {"BLOCK": 0, "WARN": 1}
        for f in sorted(findings, key=lambda f: (order[f.sev], f.cat, f.path, f.line)):
            loc = f"{f.path}:{f.line}" if f.line else f.path
            tag = " (removed line)" if f.kind == "removed" else ""
            print(f"{f.sev:5} [{f.cat}] {loc}{tag}: {f.msg}\n      {f.text}")
        cats: dict[str, int] = {}
        for f in findings:
            cats[f.cat] = cats.get(f.cat, 0) + 1
        summary = ", ".join(f"{k}={v}" for k, v in sorted(cats.items())) or "none"
        ui_tells = cats.get("ui", 0) + cats.get("placeholder", 0)
        print(f"\nslop_scan: {len(blocks)} BLOCK, {len(findings) - len(blocks)} WARN ({summary})")
        if ui_tells >= 3:
            print(f"slop_scan: {ui_tells} UI/placeholder tells; 3+ on one surface means design defaults, see ui-visual.md")
        print("Findings are candidates: read each one. BLOCK needs a real fix, or user approval plus a written reason.")
    return 1 if blocks else 0


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Flag common AI-coding failure patterns.")
    ap.add_argument("--base", default="HEAD", help="git ref to diff against (default HEAD = staged+unstaged)")
    ap.add_argument("--files", nargs="+", help="scan whole files instead of a git diff")
    ap.add_argument("--cmd", help="check a single proposed shell command")
    ap.add_argument("--hook", action="store_true", help="Claude Code PreToolUse hook mode (JSON on stdin)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args()

    if a.hook:
        try:
            payload = json.load(sys.stdin)
        except Exception:
            return 0  # never break the session on malformed input
        cmd = (payload.get("tool_input") or {}).get("command") or ""
        hits = [f for f in check_cmd(cmd, payload.get("cwd") or "") if f.sev == "BLOCK"]
        if hits:
            reasons = "; ".join(sorted({f.msg for f in hits}))
            print(f"ai-slop-guard blocked this command: {reasons}. This hook blocks it again even after the "
                  "user agrees in chat, so do not retry it or reword it to get past the check. Use a literal "
                  "path inside the project, or a non-destructive alternative. If the user still wants it run, "
                  "give them the exact command and ask them to run it themselves (in their own terminal, or "
                  "with ! in Claude Code).", file=sys.stderr)
            return 2
        return 0
    if a.cmd is not None:
        hits = check_cmd(a.cmd)
        report(hits, a.json)
        return 2 if any(f.sev == "BLOCK" for f in hits) else 0

    findings: list[Finding] = []
    try:
        if a.files:
            for p in a.files:
                scan_file(p, findings)
        else:
            scan_diff(a.base, findings)
    except (RuntimeError, FileNotFoundError) as e:
        print(f"slop_scan: {e}", file=sys.stderr)
        return 3
    return report(findings, a.json)


if __name__ == "__main__":
    sys.exit(main())
