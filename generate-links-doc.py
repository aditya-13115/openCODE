"""Write docs/LINKS.md: every Git repository and MCP server the skills use or mention. Usage (repo root): python generate-links-doc.py ."""
import collections
import os
import re
import sys

root = sys.argv[1]
SOURCES = ['.agents/skills', 'addyosmani-agent-skills/skills', 'mlflow-skills', 'anthropic-skills/skills']
TEXT = ('.md', '.mdx', '.txt', '.py', '.js', '.mjs', '.ts', '.tsx', '.sh', '.ps1', '.json', '.yaml', '.yml', '.toml')
SKIP_DIRS = {'.git', 'node_modules', 'vendor', '__pycache__', '.venv', 'venv'}
# Names used as examples in instructions, and GitHub pages that aren't repositories.
NOT_OWNERS = {'user', 'users', 'org', 'orgs', 'owner', 'username', 'your-org', 'your-username', 'yourname', 'you', 'example', 'acme', 'my-org', 'myorg',
              'foo', 'settings', 'marketplace', 'features', 'apps', 'sponsors', 'topics', 'search', 'login', 'about', 'repos', 'raw', 'wiki', 'your-user', 'someone', 'company', 'team', 'manual'}

repos, servers = collections.defaultdict(set), collections.defaultdict(set)
names = {}
for source in SOURCES:
    base = os.path.join(root, source)
    if not os.path.isdir(base):
        sys.exit(f'{source} is missing. Run setup-opencode.ps1 first, or its links would be left out.')
    for folder, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for file in files:
            path = os.path.join(folder, file)
            parts = os.path.relpath(path, base).replace('\\', '/').split('/')
            if len(parts) < 2 or not file.endswith(TEXT):
                continue
            text = open(path, encoding='utf-8', errors='replace').read()
            for owner, repo in re.findall(r'(?:github\.com|raw\.githubusercontent\.com)[/:]([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+)', text):
                repo = re.sub(r'(\.git)?[.]*$', '', repo)
                if owner.lower() in NOT_OWNERS or not repo or repo.lower() in ('repo', 'your-repo', 'repository', 'project', 'skill-name'):
                    continue
                key = f'{owner}/{repo}'.lower()
                names.setdefault(key, f'{owner}/{repo}')
                repos[key].add(parts[0])
            for url in re.findall(r'https://[A-Za-z0-9.-]+/(?:[A-Za-z0-9._/-]*/)?(?:mcp|sse)\b(?![/.A-Za-z-])|https://mcp\.[A-Za-z0-9.-]+[A-Za-z0-9](?:/[A-Za-z0-9._/-]*[A-Za-z0-9])?', text):
                if 'example' not in url and 'github.com' not in url and not url.endswith('.md'):
                    servers[url].add(parts[0])

saved = [line.strip() for line in open(os.path.join(root, 'links.txt'), encoding='utf-8') if line.strip().startswith('http')]


def used_by(skills):
    found = sorted(skills)
    return ', '.join(f'`{s}`' for s in found[:6]) + (f' and {len(found) - 6} more' if len(found) > 6 else '')


out = ['# Links', '',
       f'Every link behind this workspace: {len(saved)} saved by hand, {len(repos)} Git repositories used or mentioned in the skills, and {len(servers)} MCP servers they mention. '
       'Written by `generate-links-doc.py`; run it again after adding a skill or a link. What is installed, and how, is in [`TOOLS.md`](TOOLS.md).', '',
       'A link here only means that a skill mentions it. It has not been checked, and nothing here is a reason to install it.', '',
       '## Saved by hand (`links.txt`)', ''] + [f'- {("<" + u.split()[0] + ">")}{" " + " ".join(u.split()[1:]) if len(u.split()) > 1 else ""}' for u in saved]
out += ['', '## Git repositories in the skills', '', '| Repository | Skills that use or mention it |', '|---|---|']
out += [f'| [{names[k]}](https://github.com/{names[k]}) | {used_by(v)} |' for k, v in sorted(repos.items())]
out += ['', '## MCP servers mentioned in the skills', '', 'The ones set up here are in [`TOOLS.md`](TOOLS.md#mcp-servers). The rest are examples inside skills.', '', '| Address | Skills |', '|---|---|']
out += [f'| `{k}` | {used_by(v)} |' for k, v in sorted(servers.items())]
open(os.path.join(root, 'docs', 'LINKS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print(len(saved), 'saved links,', len(repos), 'repositories,', len(servers), 'MCP servers')
