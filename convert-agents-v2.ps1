#Requires -Version 5.1
<#
.SYNOPSIS
Rewrites OpenAgents agent files so OpenCode 2.x loads them and they can't skip the "ask before changing" rules.

.DESCRIPTION
OpenCode 2.x reads any agent file with a `permissions:` key as the new (V2) format, which must be a list of
action/resource/effect rules. The OpenAgents files use the old map style (`permissions: bash: {...}`), so
OpenCode drops those agents without an error. Files that only have an old `tools:` map are translated by
OpenCode, but `tools: edit: true` becomes an agent-level "allow", which beats the global "ask".

For each such file this script writes a V2 `permissions:` list:
  - tools set to false become deny rules (bash -> shell, edit/write/patch -> edit, task -> subagent, ...);
  - the old bash/edit pattern maps become shell/edit rules, catch-all patterns first (V2 is last-match-wins);
  - an agent-level "allow" for shell or edit becomes "ask", so the global policy (opencode.jsonc) still asks;
  - "deny" and "ask" rules are kept.
`tools:` and `temperature:` stay in the file: OpenCode 2.x ignores them (with a log warning), and
setup-claude-code.ps1 reads `tools:` to choose Claude Code tools. Files already in V2 form are left alone.

.PARAMETER AgentsDir
The agents folder to convert, e.g. "$env:USERPROFILE\.config\opencode\agents".

.PARAMETER DryRun
Print what each file would get, without writing anything.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$AgentsDir,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

$toolAction = @{
    bash = 'shell'; edit = 'edit'; write = 'edit'; patch = 'edit'; task = 'subagent'
    read = 'read'; grep = 'grep'; glob = 'glob'; list = 'list'; webfetch = 'webfetch'
}
# Tools whose old "true" turns into an agent-level allow that would beat the global ask.
$overridingTools = @('bash', 'edit', 'write', 'patch')

function Convert-Pattern([string]$action, [string]$pattern) {
    if ($action -eq 'edit') {
        # V2 "*" already matches "/", and resources are project-relative paths.
        if ($pattern.StartsWith('**/')) {
            $rest = $pattern.Substring(3)
            $pattern = if ($rest.StartsWith('*')) { $rest } else { '*' + $rest }
        }
        $pattern = $pattern.Replace('/**/', '/').Replace('**', '*')
    } elseif ($action -eq 'shell' -and $pattern.StartsWith('>')) {
        # A shell resource is the whole command text, so a redirect rule must not be anchored at the start.
        $pattern = '*' + $pattern
    }
    return $pattern
}

function Convert-AgentText([string]$text) {
    $nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
    $m = [regex]::Match($text, '(?s)\A---\r?\n(.*?)\r?\n---(\r?\n|\z)(.*)\z')
    if (-not $m.Success) { return $null }
    $lines = $m.Groups[1].Value -split '\r?\n'
    $body = $m.Groups[3].Value

    $tools = [ordered]@{}
    $maps = [ordered]@{}          # old permission maps: tool -> list of @(pattern, effect)
    $kept = New-Object System.Collections.Generic.List[string]
    $section = $null; $mapTool = $null; $isV2 = $false; $hasOldMap = $false; $pluralKey = $false

    foreach ($line in $lines) {
        if ($line -match '^(permissions?):\s*$') { $section = 'perm'; $mapTool = $null; $pluralKey = ($Matches[1] -eq 'permissions'); continue }
        if ($line -match '^tools:\s*$') { $section = 'tools'; $kept.Add($line); continue }
        if ($line -match '^\S') { $section = $null; $kept.Add($line); continue }
        if ($section -eq 'tools') {
            if ($line -match '^\s+(\w+):\s*(true|false)\s*$') { $tools[$Matches[1].ToLower()] = ($Matches[2] -eq 'true') }
            $kept.Add($line); continue
        }
        if ($section -eq 'perm') {
            if ($line -match '^\s+-\s') { $isV2 = $true; break }
            if ($line -match '^\s{2}(\w+):\s*$') { $mapTool = $Matches[1].ToLower(); $maps[$mapTool] = New-Object System.Collections.ArrayList; $hasOldMap = $true; continue }
            if ($line -match '^\s{2}(\w+):\s*"?(allow|ask|deny)"?\s*$') {
                $t = $Matches[1].ToLower(); $maps[$t] = New-Object System.Collections.ArrayList
                [void]$maps[$t].Add(@('*', $Matches[2])); $hasOldMap = $true; $mapTool = $null; continue
            }
            if ($mapTool -and $line -match '^\s{4,}"(.+)":\s*"?(allow|ask|deny)"?\s*$') { [void]$maps[$mapTool].Add(@($Matches[1], $Matches[2])); continue }
            if ($line -match '^\s*$') { continue }
            throw "Unrecognised permission line: '$line'"
        }
        $kept.Add($line)
    }
    if ($isV2) { return $null }
    # Convert only what OpenCode 2.x drops (an old map under the V2 key `permissions:`) or what would beat the
    # global ask (an old `tools: edit/bash: true`, or an old map allowing shell/edit). Other old files load fine.
    $allowsChange = @($maps.Keys | Where-Object { $_ -in $overridingTools } | ForEach-Object { @($maps[$_]) } | Where-Object { $_[1] -eq 'allow' }).Count -gt 0
    $needs = ($hasOldMap -and $pluralKey) -or $allowsChange -or (@($overridingTools | Where-Object { $tools[$_] -eq $true }).Count -gt 0)
    if (-not $needs) { return $null }

    $rules = New-Object System.Collections.ArrayList
    foreach ($tool in $tools.Keys) {
        if ($tools[$tool] -eq $false -and $toolAction.Contains($tool)) {
            $rule = @($toolAction[$tool], '*', 'deny')
            if (-not ($rules | Where-Object { $_[0] -eq $rule[0] -and $_[1] -eq '*' -and $_[2] -eq 'deny' })) { [void]$rules.Add($rule) }
        }
    }
    foreach ($tool in $maps.Keys) {
        if (-not $toolAction.Contains($tool)) { throw "Unknown permission tool '$tool'" }
        $action = $toolAction[$tool]
        $entries = @($maps[$tool])
        $catchAll = @($entries | Where-Object { $_[0] -in @('*', '**', '**/*') })
        $specific = @($entries | Where-Object { $_[0] -notin @('*', '**', '**/*') })
        foreach ($e in @($catchAll + $specific)) {
            $effect = $e[1]
            if ($effect -eq 'allow' -and $action -in @('shell', 'edit')) { $effect = 'ask' }
            $rule = @($action, (Convert-Pattern $action $e[0]), $effect)
            if (-not ($rules | Where-Object { $_[0] -eq $rule[0] -and $_[1] -eq $rule[1] -and $_[2] -eq $rule[2] })) { [void]$rules.Add($rule) }
        }
    }

    $out = New-Object System.Collections.Generic.List[string]
    foreach ($l in $kept) { $out.Add($l) }
    if ($rules.Count -gt 0) {
        $out.Add('permissions:')
        foreach ($r in $rules) {
            $out.Add("  - action: $($r[0])"); $out.Add("    resource: `"$($r[1])`""); $out.Add("    effect: $($r[2])")
        }
    } else {
        # Every tool inherits the global policy; an empty list still marks the file as V2 so no "allow" is derived.
        $out.Add('permissions: []')
    }
    return @{ Text = "---$nl" + ($out -join $nl) + "$nl---$nl" + $body; Rules = $rules }
}

if (-not (Test-Path $AgentsDir)) { throw "Agents folder not found: $AgentsDir" }
$changed = 0
foreach ($file in Get-ChildItem -Path $AgentsDir -Filter '*.md' -Recurse -File) {
    $raw = [System.IO.File]::ReadAllText($file.FullName)
    $result = Convert-AgentText $raw
    if (-not $result) { continue }
    $changed++
    $relative = $file.FullName.Substring((Resolve-Path $AgentsDir).Path.Length).TrimStart('\', '/')
    $summary = ($result.Rules | ForEach-Object { "$($_[0]) $($_[1]) $($_[2])" }) -join '; '
    if (-not $summary) { $summary = '(inherits the global policy)' }
    Write-Host "$relative -> $summary"
    if (-not $DryRun) { [System.IO.File]::WriteAllText($file.FullName, $result.Text, [System.Text.UTF8Encoding]::new($false)) }
}
Write-Host ("{0} agent file(s) {1}." -f $changed, $(if ($DryRun) { 'would be converted' } else { 'converted' }))
