# Runs the bench tasks one by one with no typing: reset, headless Claude Code, check, one results.csv row per task.
param(
    [Parameter(Mandatory)][ValidateSet("routed","direct")][string]$Mode,
    [string]$Tasks = "E1,E2,E3,E4,M1,M2,M3,M4,H1,H2,H3,H4",
    [int]$MaxTurns = 40
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$runs = Join-Path (Split-Path $PSScriptRoot -Parent) "runs"
New-Item -ItemType Directory -Force $runs | Out-Null
$md = Get-Content TASKS.md -Raw
function Get-Prompt($id) {
    $m = [regex]::Match($md, "(?ms)^## $id \(.*?\)\s*\r?\n(.*?)\r?\nCheck:")
    if (-not $m.Success) { throw "no prompt for $id in TASKS.md" }
    return $m.Groups[1].Value.Trim()
}
$s = Get-Content "$HOME\.claude\settings.json" -Raw | ConvertFrom-Json
$routedNow = [bool]$s.env.ANTHROPIC_BASE_URL
if (($Mode -eq "routed") -ne $routedNow) { throw "settings.json is not in $Mode mode. Run bench-mode.ps1 $Mode first." }
foreach ($id in ($Tasks -split "," | ForEach-Object { $_.Trim().ToUpper() } | Where-Object { $_ })) {
    powershell -ExecutionPolicy Bypass -File .\reset.ps1 | Out-Null
    $prompt = (Get-Prompt $id) + "`n`nRun python check.py $id and keep going until it prints PASS. Do not edit results.csv."
    Write-Host "running $id ($Mode)..."
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $raw = $prompt | claude -p --output-format json --max-turns $MaxTurns --permission-mode acceptEdits --allowedTools "Read" "Edit" "Write" "Glob" "Grep" "Bash(python:*)" "Bash(pytest:*)"
    $sw.Stop()
    $raw | Set-Content -Encoding utf8 (Join-Path $runs "$id-$Mode.json")
    try { $j = ($raw | Out-String) | ConvertFrom-Json } catch { $j = $null }
    python check.py $id | Out-Null
    $pass = [int]($LASTEXITCODE -eq 0)
    $secs = [int]$sw.Elapsed.TotalSeconds
    $turns = ""; $cc = ""; $tok = ""
    if ($j) {
        $turns = $j.num_turns
        $cc = "{0:F4}" -f [double]$j.total_cost_usd
        if ($j.usage) { $tok = [int64]$j.usage.input_tokens + [int64]$j.usage.output_tokens + [int64]$j.usage.cache_creation_input_tokens + [int64]$j.usage.cache_read_input_tokens }
    }
    if ($Mode -eq "direct") {
        $row = "$id,direct,$pass,$secs,$cc,$turns,opus,auto run; cost from claude -p; turns are agent turns; tokens $tok"
    } else {
        $row = "$id,routed,$pass,$secs,,$turns,ling-3.0-flash+mimo-v2.6-flash,auto run; claude -p priced it at $cc as if opus; tokens $tok; real cost from dashboard"
    }
    Add-Content results.csv $row
    Write-Host "  $id pass=$pass ${secs}s agent turns=$turns"
}
Write-Host "done. Rows are in results.csv and raw replies in $runs"
