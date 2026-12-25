#Requires -Version 5.1
<#
.SYNOPSIS
Sets up this whole workspace on a new Windows computer, or checks an existing one.

.DESCRIPTION
  .\start-from-zero.ps1 -Check     only looks, changes nothing, and lists what is missing
  .\start-from-zero.ps1            installs what is missing, then runs both setup scripts and the check
  .\start-from-zero.ps1 -Extras    also installs Blender, Craft Anything and Earshot's listening models (about 2 GB)

It never deletes anything and skips what is already there, so it is safe to run again.
Keys and sign-ins are never in this repository: the check names the ones still missing.
#>
[CmdletBinding()]
param([switch]$Check, [switch]$Extras)

$ErrorActionPreference = 'Stop'
$workspace = $PSScriptRoot
$userHome = $env:USERPROFILE
$python = Join-Path $userHome '.local\bin\python.exe'
$craftVersion = '0.7.0'
$craftHash = 'f42ee5bd9b52049579d666de43592305c8a1978a7155a8ea653c0d745f038bf8'
$craftDir = Join-Path $env:LOCALAPPDATA "Programs\craft-anything-$craftVersion"

function Test-Tool([string]$name) { [bool](Get-Command $name -ErrorAction SilentlyContinue) }
function Find-Blender {
    if ($env:BLENDER_EXE -and (Test-Path $env:BLENDER_EXE)) { return $true }
    (Test-Tool 'blender') -or (Test-Path "$env:ProgramFiles\Blender Foundation\Blender *\blender.exe")
}

# Order matters: npm needs Node, Earshot needs uv and Git.
$programs = @(
    @{ Name = 'Git'; Test = { Test-Tool 'git' }; Winget = 'Git.Git' }
    @{ Name = 'Node.js'; Test = { Test-Tool 'node' }; Winget = 'OpenJS.NodeJS.LTS' }
    @{ Name = 'uv'; Test = { Test-Tool 'uv' }; Winget = 'astral-sh.uv' }
    @{ Name = 'FFmpeg'; Test = { Test-Tool 'ffmpeg' }; Winget = 'Gyan.FFmpeg' }
    @{ Name = 'GitHub CLI'; Test = { Test-Tool 'gh' }; Winget = 'GitHub.cli' }
    @{ Name = 'Render CLI'; Test = { Test-Tool 'render' }; Winget = 'Render.CLI' }
    @{ Name = 'PowerShell 7'; Test = { Test-Tool 'pwsh' }; Winget = 'Microsoft.PowerShell' }
    @{ Name = 'Microsoft Edge'; Test = { Test-Path "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" }; Winget = 'Microsoft.Edge' }
    @{ Name = 'Python 3.12'; Test = { Test-Path $python }; Run = { uv python install 3.12 --default }; Text = 'uv python install 3.12 --default' }
    @{ Name = 'Claude Code'; Test = { Test-Tool 'claude' }; Run = { Invoke-RestMethod 'https://claude.ai/install.ps1' | Invoke-Expression }; Text = 'irm https://claude.ai/install.ps1 | iex' }
    @{ Name = 'OpenCode 2'; Test = { Test-Tool 'opencode' }; Run = { npm install -g '@opencode/cli@2' }; Text = 'npm install -g @opencode/cli@2' }
    @{ Name = 'agent-browser'; Test = { Test-Tool 'agent-browser' }; Run = { npm install -g agent-browser }; Text = 'npm install -g agent-browser' }
    @{ Name = 'Vercel CLI'; Test = { Test-Tool 'vercel' }; Run = { npm install -g vercel }; Text = 'npm install -g vercel' }
    @{ Name = 'Earshot'; Test = { Test-Tool 'earshot' }; Text = 'uv tool install --python 3.12 "earshot[listen,mcp,measure,images] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5"'
        Run = { uv tool install --python 3.12 'earshot[listen,mcp,measure,images] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5' } }
)
$extraPrograms = @(
    @{ Name = 'Blender'; Test = { Find-Blender }; Winget = 'BlenderFoundation.Blender' }
    @{ Name = "Craft Anything $craftVersion"; Test = { Test-Path "$craftDir\craft-anything-cli.exe" }; Run = { Install-CraftAnything }; Text = '.\start-from-zero.ps1 -Extras' }
    @{ Name = "Earshot's listening models"; Test = { Test-Path "$userHome\.cache\earshot\*" }; Run = { earshot doctor --fetch }; Text = 'earshot doctor --fetch' }
)

function Update-Path {
    # A program installed a moment ago is on the saved PATH, not yet on this window's PATH.
    $saved = @([Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User'))
    $env:Path = (@($env:Path) + $saved + @("$userHome\.local\bin", "$env:APPDATA\npm") | Where-Object { $_ }) -join ';'
}

function Install-CraftAnything {
    $name = "craft-anything-$craftVersion-windows-x64-portable"
    $work = Join-Path ([IO.Path]::GetTempPath()) ("craft-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory $work | Out-Null
    $zip = Join-Path $work "$name.zip"
    $oldProgress = $ProgressPreference; $ProgressPreference = 'SilentlyContinue'   # the progress bar slows PowerShell 5.1 a lot
    try { Invoke-WebRequest "https://github.com/storytold/craft-anything/releases/download/v$craftVersion/$name.zip" -OutFile $zip -UseBasicParsing }
    finally { $ProgressPreference = $oldProgress }
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $craftHash) { throw 'The Craft Anything download does not match the checked version. Nothing was installed.' }
    Expand-Archive $zip (Join-Path $work 'x')
    $exe = Get-ChildItem (Join-Path $work 'x') -Recurse -Filter 'craft-anything-cli.exe' | Select-Object -First 1
    if ((Get-AuthenticodeSignature $exe.FullName).Status -ne 'Valid') { throw 'The Craft Anything program is not correctly signed. Nothing was installed.' }
    New-Item -ItemType Directory -Force (Split-Path $craftDir) | Out-Null
    Copy-Item $exe.Directory.FullName $craftDir -Recurse
}

function Install-Missing($list) {
    foreach ($p in $list) {
        if (& $p.Test) { continue }
        Write-Host "Installing $($p.Name)..."
        try {
            $global:LASTEXITCODE = 0
            if ($p.Winget) { winget install --id $p.Winget -e --source winget --accept-package-agreements --accept-source-agreements | Out-Host }
            else { & $p.Run | Out-Host }
        } catch { Write-Warning "$($p.Name): $($_.Exception.Message)" }
        Update-Path
        if (-not (& $p.Test)) { Write-Warning "$($p.Name) still isn't found. Open a new PowerShell window and run this script again." }
    }
}

function Show-Check {
    $script:missing = 0
    function Say([bool]$ok, [string]$what, [string]$fix, [switch]$Optional) {
        if ($ok) { Write-Host "  ok        $what"; return }
        if ($Optional) { Write-Host "  optional  $what  ->  $fix" -ForegroundColor DarkYellow; return }
        $script:missing++; Write-Host "  MISSING   $what  ->  $fix" -ForegroundColor Red
    }
    function Same([string]$a, [string]$b) {
        (Test-Path $a) -and (Test-Path $b) -and (((Get-Content $a -Raw) -replace "`r", '').TrimEnd() -eq ((Get-Content $b -Raw) -replace "`r", '').TrimEnd())
    }
    $open = Join-Path $userHome '.config\opencode'; $claude = Join-Path $userHome '.claude'
    $runOpen = 'run .\setup-opencode.ps1'; $runClaude = 'run .\setup-claude-code.ps1'

    Write-Host "`nPrograms"
    foreach ($p in $programs) { Say (& $p.Test) $p.Name $(if ($p.Winget) { "winget install --id $($p.Winget) -e" } else { $p.Text }) }
    foreach ($p in $extraPrograms) { Say (& $p.Test) $p.Name $(if ($p.Winget) { "winget install --id $($p.Winget) -e" } else { $p.Text }) -Optional }

    Write-Host "`nSkill sources"
    foreach ($s in 'addyosmani-agent-skills', 'anthropic-skills', 'mlflow-skills', 'openagents-repo') {
        $dir = Join-Path $workspace $s
        Say (Test-Path $dir) $s $runOpen
        if ((Test-Path $dir) -and -not (Test-Path "$dir\.git")) { Say $false "$s can be updated" 'it works, but has no Git history: see Updating in the README' -Optional }
    }

    Write-Host "`nOpenCode"
    $config = Join-Path $open 'opencode.jsonc'
    $text = if (Test-Path $config) { Get-Content $config -Raw } else { '' }
    Say ($text -match '\.agents/skills') 'settings, with the skill folders' $runOpen
    if ($text -match 'env:OPENCODE_WORKSPACE') { Say ([bool][Environment]::GetEnvironmentVariable('OPENCODE_WORKSPACE', 'User') -or [bool]$env:OPENCODE_WORKSPACE) 'OPENCODE_WORKSPACE variable' $runOpen }
    foreach ($m in $servers) { Say ($text -match "`"$m`"\s*:") "MCP server $m" 'copy its entry from opencode.jsonc.example' }
    Say (Test-Path "$open\AGENTS.md") 'global rules (AGENTS.md)' $runOpen
    if (Test-Path "$open\AGENTS.md") { Say (Same "$open\AGENTS.md" "$workspace\AGENTS.md") 'global rules are the same as in this repository' 'compare both AGENTS.md files' -Optional }
    Say (Same "$open\plugins\ai-slop-guard.js" "$workspace\.agents\skills\ai-slop-guard\opencode\ai-slop-guard.js") 'safety guard plugin' $runOpen
    Say (Same "$open\plugins\pick-skills.js" "$workspace\.agents\skills\pick-skills\opencode\pick-skills.js") 'short skill list, and question about skills at the start' $runOpen
    Say (Test-Path "$open\agents\openagent.md") 'agents and commands' $runOpen

    Write-Host "`nClaude Code"
    $links = @(Get-ChildItem "$claude\skills" -Force -ErrorAction SilentlyContinue | Where-Object LinkType -eq 'Junction')
    $wanted = @(Get-ChildItem "$workspace\.agents\skills" -Directory | Where-Object { $_.Name -ne 'code-review' -and (Test-Path "$($_.FullName)\SKILL.md") })
    $absent = @($wanted | Where-Object { -not (Test-Path "$claude\skills\$($_.Name)\SKILL.md") })
    Say ($absent.Count -eq 0) "skills linked ($($links.Count) links)" "$runClaude ($($absent.Count) not linked)"
    $settings = if (Test-Path "$claude\settings.json") { Get-Content "$claude\settings.json" -Raw } else { '' }
    Say ($settings -match 'slop_scan\.py') 'safety guard hook' $runClaude
    Say ($settings -match '"attribution"') 'no AI credit in commits' $runClaude
    Say ($settings -match 'pick_skills\.py') 'question about skills at the start' $runClaude
    foreach ($m in $plugins) { Say ($settings -match [regex]::Escape($m)) "plugin $m" $runClaude }
    Say ((Test-Path "$claude\CLAUDE.md") -and ((Get-Content "$claude\CLAUDE.md" -Raw) -match 'opencode/AGENTS\.md')) 'global rules (CLAUDE.md)' $runClaude
    $state = if (Test-Path "$userHome\.claude.json") { Get-Content "$userHome\.claude.json" -Raw } else { '' }
    foreach ($m in $servers) { Say ($state -match "`"$m`"\s*:\s*\{\s*`"(type|command|url)") "MCP server $m" $runClaude }

    Write-Host "`nKeys and files that are never in this repository"
    foreach ($k in 'STITCH_API_KEY', 'HF_TOKEN') { Say ([bool][Environment]::GetEnvironmentVariable($k, 'User') -or [bool](Get-Item "env:$k" -ErrorAction SilentlyContinue)) $k 'see docs\TOOLS.md, Keys' -Optional }
    Say (Test-Path 'D:\Sounds\CC0-Library\catalog.csv') 'sound library' "see the README's sound section" -Optional

    if ($script:missing) { Write-Host "`n$($script:missing) missing. Run .\start-from-zero.ps1 to add them." -ForegroundColor Red }
    else { Write-Host "`nEverything needed is here. Sign-ins aren't checked: claude, opencode auth login, gh auth login, vercel login, render login, and /mcp for Figma and Hugging Face." -ForegroundColor Green }
}

$servers = 'skill-issue', 'context7', 'figma', 'huggingface', 'chrome-devtools', 'earshot', 'stitch'
$plugins = 'superpowers@claude-plugins-official', 'vercel@claude-plugins-official'

if (-not $Check) {
    if (-not (Test-Tool 'winget')) { throw 'winget is missing. Install "App Installer" from the Microsoft Store, then run this again.' }
    Update-Path
    Install-Missing $programs
    if ($Extras) { Install-Missing $extraPrograms }
    # With no OpenCode settings yet there is nothing to replace, so its questions can be skipped.
    & "$workspace\setup-opencode.ps1" -Yes:(-not (Test-Path "$userHome\.config\opencode\opencode.jsonc"))
    & "$workspace\setup-claude-code.ps1"
}
Show-Check
exit [int]($script:missing -gt 0)
