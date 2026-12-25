#Requires -Version 5.1
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

# Mirrors the OpenCode setup (opencode.jsonc + OpenAgents files) into the user's
# global Claude Code config (~/.claude). Never deletes; skips anything that exists.

$workspace = (Resolve-Path $PSScriptRoot).Path
$claudeHome = Join-Path $env:USERPROFILE '.claude'
$opencodeHome = Join-Path $env:USERPROFILE '.config\opencode'

Write-Host "Workspace: $workspace"
Write-Host "Global Claude Code config: $claudeHome"

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
    throw 'The claude CLI was not found on PATH.'
}

# Same sources as the "skills" array in opencode.jsonc.example.
$skillSources = @(
    '.agents\skills',
    'addyosmani-agent-skills\skills',
    'mlflow-skills',
    'anthropic-skills\skills'
)
# Already provided to the account as synced anthropic-skills:* skills.
$skipSkills = @('claude-api', 'docx', 'pdf', 'pptx', 'xlsx', 'skill-creator')
# Would shadow Claude Code built-ins (/code-review).
$builtinSkillNames = @('code-review')

$summary = [ordered]@{ Linked = @(); Present = @(); Skipped = @() }

# --- Backup -------------------------------------------------------------------
$backup = Join-Path $claudeHome ("backups\openCODE-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force $backup | Out-Null
foreach ($path in @(
        (Join-Path $claudeHome 'settings.json'),
        (Join-Path $env:USERPROFILE '.claude.json'),
        (Join-Path $claudeHome 'CLAUDE.md'),
        (Join-Path $claudeHome 'agents'),
        (Join-Path $claudeHome 'commands'))) {
    if (Test-Path $path) {
        Copy-Item -Path $path -Destination (Join-Path $backup (Split-Path $path -Leaf)) -Recurse -Force
    }
}
Write-Host "Backups saved to: $backup"

# --- Skills (junctions back into this workspace) ------------------------------
$skillsDir = Join-Path $claudeHome 'skills'
New-Item -ItemType Directory -Force $skillsDir | Out-Null

foreach ($source in $skillSources) {
    $sourceDir = Join-Path $workspace $source
    if (-not (Test-Path $sourceDir)) {
        Write-Warning "Skill source missing, skipped: $sourceDir (run setup-opencode.ps1 to clone it)"
        continue
    }
    foreach ($dir in Get-ChildItem -Path $sourceDir -Directory) {
        if (-not (Test-Path (Join-Path $dir.FullName 'SKILL.md'))) { continue }
        if ($skipSkills -contains $dir.Name -and $source -eq 'anthropic-skills\skills') {
            $summary.Skipped += "skill $($dir.Name) (already synced as anthropic-skills:$($dir.Name))"
            continue
        }
        if ($builtinSkillNames -contains $dir.Name) {
            $summary.Skipped += "skill $($dir.Name) from $source (would shadow the built-in /$($dir.Name))"
            continue
        }
        $target = Join-Path $skillsDir $dir.Name
        if (Test-Path $target) {
            $item = Get-Item $target -Force
            if ($item.LinkType -eq 'Junction' -and ($item.Target -replace '\\$', '') -eq $dir.FullName) {
                $summary.Present += "skill $($dir.Name)"
            } else {
                $summary.Skipped += "skill $($dir.Name) (target already exists and is not this junction)"
            }
            continue
        }
        New-Item -ItemType Junction -Path $target -Target $dir.FullName | Out-Null
        $summary.Linked += "skill $($dir.Name)"
    }
}

# --- Global rules (CLAUDE.md imports the OpenCode AGENTS.md) ------------------
$agentsMd = Join-Path $opencodeHome 'AGENTS.md'
$claudeMd = Join-Path $claudeHome 'CLAUDE.md'
$importLine = '@' + $agentsMd.Replace('\', '/')
if (-not (Test-Path $agentsMd)) {
    $summary.Skipped += "CLAUDE.md ($agentsMd not found)"
} elseif ((Test-Path $claudeMd) -and ((Get-Content -Path $claudeMd -Raw) -match [regex]::Escape($importLine))) {
    $summary.Present += 'CLAUDE.md import'
} else {
    $block = "# Global engineering rules (shared with OpenCode)`n$importLine`n"
    if (Test-Path $claudeMd) {
        Add-Content -Path $claudeMd -Value "`n$block" -Encoding UTF8
    } else {
        [System.IO.File]::WriteAllText($claudeMd, $block, [System.Text.UTF8Encoding]::new($false))
    }
    $summary.Linked += 'CLAUDE.md import'
}

# --- OpenAgents agents -> Claude Code subagents --------------------------------
# OpenCode frontmatter (mode/temperature/tools map/permissions) is converted to
# Claude's name/description/tools; permission rules have no per-agent equivalent.
$toolMap = @{
    read = 'Read'; write = 'Write'; edit = 'Edit'; patch = 'Edit'; grep = 'Grep'
    glob = 'Glob'; bash = 'Bash'; task = 'Agent'; webfetch = 'WebFetch'
}

function Convert-OpenCodeAgent([string]$text, [string]$name) {
    $match = [regex]::Match($text, '(?s)\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\z')
    if (-not $match.Success) { return $null }
    $frontmatter = $match.Groups[1].Value -split '\r?\n'
    $body = $match.Groups[2].Value

    $description = $null
    $tools = @()
    $inTools = $false
    foreach ($line in $frontmatter) {
        if ($line -match '^description:\s*(.+)$') { $description = $Matches[1].Trim(); $inTools = $false; continue }
        if ($line -match '^tools:\s*$') { $inTools = $true; continue }
        if ($line -match '^\S') { $inTools = $false; continue }
        if ($inTools -and $line -match '^\s+(\w+):\s*true\s*$') {
            $mapped = $toolMap[$Matches[1].ToLower()]
            if ($mapped -and $tools -notcontains $mapped) { $tools += $mapped }
        }
    }
    if (-not $description) { return $null }

    $out = "---`nname: $name`ndescription: $description`n"
    if ($tools.Count -gt 0) { $out += "tools: $($tools -join ', ')`n" }
    $out += "---`n`n<!-- Converted from OpenCode by setup-claude-code.ps1. OpenCode mode/temperature/permission rules are not enforced here. -->`n`n"
    return $out + $body.TrimStart("`r", "`n")
}

$agentsSrc = Join-Path $opencodeHome 'agents'
$agentsDst = Join-Path $claudeHome 'agents'
if (Test-Path $agentsSrc) {
    New-Item -ItemType Directory -Force $agentsDst | Out-Null
    foreach ($file in Get-ChildItem -Path $agentsSrc -Filter '*.md' -Recurse -File) {
        if ($file.Name -eq 'AGENT.md') { continue }  # readme, not an agent
        $name = $file.BaseName
        $target = Join-Path $agentsDst $file.Name
        if (Test-Path $target) { $summary.Present += "agent $name"; continue }
        $converted = Convert-OpenCodeAgent (Get-Content -Path $file.FullName -Raw) $name
        if (-not $converted) { $summary.Skipped += "agent $name (no parsable frontmatter)"; continue }
        [System.IO.File]::WriteAllText($target, $converted, [System.Text.UTF8Encoding]::new($false))
        $summary.Linked += "agent $name"
    }
} else {
    $summary.Skipped += "agents ($agentsSrc not found)"
}

# --- OpenAgents commands -------------------------------------------------------
# Copied as-is; context.md is renamed because /context is a Claude Code built-in.
$commandRenames = @{ 'context.md' = 'oa-context.md' }
$commandsSrc = Join-Path $opencodeHome 'commands'
$commandsDst = Join-Path $claudeHome 'commands'
if (Test-Path $commandsSrc) {
    foreach ($file in Get-ChildItem -Path $commandsSrc -Filter '*.md' -Recurse -File) {
        $relative = $file.FullName.Substring($commandsSrc.Length + 1)
        if ($relative -notmatch '\\' -and $commandRenames.ContainsKey($file.Name)) { $relative = $commandRenames[$file.Name] }
        $target = Join-Path $commandsDst $relative
        if (Test-Path $target) { $summary.Present += "command $relative"; continue }
        New-Item -ItemType Directory -Force (Split-Path $target -Parent) | Out-Null
        Copy-Item -Path $file.FullName -Destination $target
        $summary.Linked += "command $relative"
    }
} else {
    $summary.Skipped += "commands ($commandsSrc not found)"
}

# --- MCP servers (same as opencode.jsonc "mcp.servers") -----------------------
# Windows PowerShell 5.1 turns a program's error text into a script error as soon as it is
# redirected, so "no such server" would stop the setup. Only the exit code matters here.
function Test-McpServer([string]$name) {
    $ErrorActionPreference = 'Continue'
    & claude mcp get $name *> $null
    $LASTEXITCODE -eq 0
}
$mcpServers = [ordered]@{
    'skill-issue' = 'https://skill-issue.in/api/mcp'
    'context7'    = 'https://mcp.context7.com/mcp'
    'figma'       = 'https://mcp.figma.com/mcp'
    'huggingface' = 'https://huggingface.co/mcp?login'
}
foreach ($name in $mcpServers.Keys) {
    if (Test-McpServer $name) { $summary.Present += "mcp $name"; continue }
    & claude mcp add --scope user --transport http $name $mcpServers[$name]
    if ($LASTEXITCODE -ne 0) { throw "claude mcp add failed for $name" }
    $summary.Linked += "mcp $name"
}
# Local (stdio) MCP servers. On Windows, npx must run through cmd /c.
$stdioServers = [ordered]@{
    'chrome-devtools' = @('cmd', '/c', 'npx', '-y', 'chrome-devtools-mcp@latest')
}
foreach ($name in $stdioServers.Keys) {
    if (Test-McpServer $name) { $summary.Present += "mcp $name"; continue }
    & claude mcp add --scope user $name -- @($stdioServers[$name])
    if ($LASTEXITCODE -ne 0) { throw "claude mcp add failed for $name" }
    $summary.Linked += "mcp $name"
}
# earshot (sound analysis): a stdio server from the uv tool install, see the README's sound-design section.
if (-not (Get-Command earshot -ErrorAction SilentlyContinue)) {
    $summary.Skipped += 'mcp earshot (earshot not on PATH; install it first, see the README sound-design section)'
} else {
    if (Test-McpServer 'earshot') {
        $summary.Present += 'mcp earshot'
    } else {
        & claude mcp add --scope user earshot -e EARSHOT_THREADS=3 -- earshot mcp
        if ($LASTEXITCODE -ne 0) { throw 'claude mcp add failed for earshot' }
        $summary.Linked += 'mcp earshot'
    }
}
# Remote MCP servers that authenticate with an API-key header. The header stores a
# ${VAR} reference (single-quoted, so PowerShell does not expand it); Claude Code reads
# the variable when it connects, so the key never lands in ~/.claude.json or this repo.
$headerServers = [ordered]@{
    'stitch' = @{ Url = 'https://stitch.googleapis.com/mcp'; Header = 'X-Goog-Api-Key: ${STITCH_API_KEY}'; Var = 'STITCH_API_KEY' }
}
foreach ($name in $headerServers.Keys) {
    $server = $headerServers[$name]
    if (Test-McpServer $name) { $summary.Present += "mcp $name"; continue }
    & claude mcp add --scope user --transport http $name $server.Url --header $server.Header
    if ($LASTEXITCODE -ne 0) { throw "claude mcp add failed for $name" }
    $summary.Linked += "mcp $name"
    if (-not [Environment]::GetEnvironmentVariable($server.Var, 'User')) {
        $summary.Skipped += "mcp $name needs the $($server.Var) user environment variable (see the README's Stitch MCP section)"
    }
}

# --- Plugins (same as opencode.jsonc "plugins") --------------------------------
$installed = (& claude plugin list) -join "`n"
foreach ($plugin in 'superpowers@claude-plugins-official', 'vercel@claude-plugins-official') {
    if ($installed -match [regex]::Escape($plugin)) { $summary.Present += "plugin $plugin"; continue }
    & claude plugin install $plugin --scope user
    if ($LASTEXITCODE -ne 0) { throw "claude plugin install failed for $plugin" }
    $summary.Linked += "plugin $plugin"
}

# --- Settings: the safety guard, and no AI credit in commits and pull requests --
# Only adds what is missing. The guard blocks every shell command when it can't run,
# so it is switched on only after it has answered once here.
$python = Join-Path $env:USERPROFILE '.local\bin\python.exe'
$guard = Join-Path $skillsDir 'ai-slop-guard\scripts\slop_scan.py'
$guardWorks = $false
if ((Test-Path $python) -and (Test-Path $guard)) {
    & $python -I $guard --cmd 'git status' | Out-Null
    $guardWorks = $LASTEXITCODE -eq 0
}
if (-not $guardWorks) {
    $summary.Skipped += 'safety guard and commit settings (needs Python: uv python install 3.12 --default, then run this again)'
} else {
    $addSettings = @'
import json, os, sys
path, python, guard = (a.replace(os.sep, '/') for a in sys.argv[1:4])
data = json.load(open(path, encoding='utf-8-sig')) if os.path.exists(path) else {}
added = []
if 'attribution' not in data:
    data['attribution'] = {'commit': '', 'pr': '', 'sessionUrl': False}
    added.append('no AI credit in commits')
hooks = data.setdefault('hooks', {}).setdefault('PreToolUse', [])
if 'slop_scan.py' not in json.dumps(hooks):
    hooks.append({'matcher': 'Bash|PowerShell', 'hooks': [{'type': 'command', 'command': python,
                  'args': ['-I', guard, '--hook'], 'timeout': 10, 'onFailure': 'block'}]})
    added.append('safety guard hook')
picker = os.path.dirname(path) + '/skills/pick-skills/scripts/pick_skills.py'
start = data['hooks'].setdefault('SessionStart', [])
if os.path.exists(picker) and 'pick_skills.py' not in json.dumps(start):
    start.append({'matcher': 'startup|clear', 'hooks': [{'type': 'command', 'command': python,
                  'args': ['-I', picker, '--hook'], 'timeout': 10}]})
    added.append('question about skills at the start')
if not start:
    del data['hooks']['SessionStart']
if added:
    with open(path + '.new', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(path + '.new', path)
print(', '.join(added))
'@
    $added = $addSettings | & $python -I - (Join-Path $claudeHome 'settings.json') $python $guard
    if ($LASTEXITCODE -ne 0) { throw 'Could not update settings.json. It was left as it was.' }
    if ($added) { $summary.Linked += "settings: $added" } else { $summary.Present += 'settings: safety guard, no AI credit, question about skills' }
}

# --- Summary -------------------------------------------------------------------
Write-Host ''
Write-Host "Added: $($summary.Linked.Count)  Already present: $($summary.Present.Count)  Skipped: $($summary.Skipped.Count)"
foreach ($entry in $summary.Skipped) { Write-Host "  skipped: $entry" }
Write-Host ''
Write-Host 'Restart Claude Code, then verify with: claude mcp list; claude plugin list; /agents; /skills'
