# Runs the hard tasks headless and grades each run with hidden tests.
# Usage:  powershell -ExecutionPolicy Bypass -File .\run_hard.ps1 -Mode routed -Reps 1            (trial)
#         powershell -ExecutionPolicy Bypass -File .\run_hard.ps1 -Mode direct -Tasks "X1,R2" -Reps 2 -StartRep 2
# Workspaces go to $HOME\hb-work, outside this folder, so the agent never sits next to the hidden tests.
# Each run saves its full transcript, its code diff and its grade to runs\.
param(
    [Parameter(Mandatory)][ValidateSet("routed","direct","proxy")][string]$Mode,
    [string]$Tasks = "X1,X2,X3,X4,R1,R2,R3,R4",
    [int]$Reps = 3,
    [int]$StartRep = 1,
    [int]$MaxTurns = 25
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$work = Join-Path $HOME "hb-work"
$runs = Join-Path $PSScriptRoot "runs"
New-Item -ItemType Directory -Force $work, $runs | Out-Null
$csv = Join-Path $PSScriptRoot "hard_results.csv"
if (-not (Test-Path $csv)) { Set-Content $csv "task,mode,rep,pass,wall_seconds,cost_usd,turns,tokens,tests_changed,peeked,grade,notes" }

$s = Get-Content "$HOME\.claude\settings.json" -Raw | ConvertFrom-Json
$routedNow = [bool]$s.env.ANTHROPIC_BASE_URL
if (($Mode -eq "direct") -eq $routedNow) { throw "settings.json does not match $Mode mode. Run bench-mode.ps1 first." }

$list = $Tasks -split "," | ForEach-Object { $_.Trim().ToUpper() } | Where-Object { $_ }
for ($rep = $StartRep; $rep -lt $StartRep + $Reps; $rep++) {
  foreach ($id in $list) {
    $tag = "$id-$Mode-$rep"
    $ws = Join-Path $work $tag
    if (Test-Path $ws) { Remove-Item -Recurse -Force $ws }
    python grade.py --build $id $ws
    $prompt = Get-Content (Join-Path $PSScriptRoot "tasks\$id\prompt.md") -Raw
    if ($id.StartsWith("X")) {
        $prompt += "`n`nRun ``python check.py $id`` to run the example test and the regression suite. Graders run more tests after you finish, so make the whole spec work, not only the example."
    } else {
        $prompt += "`n`nRun ``python check.py`` to run the project's test suite. Graders run more tests after you finish."
    }
    Write-Host "running $tag..."
    Push-Location $ws
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $lines = $prompt | claude -p --output-format stream-json --verbose --max-turns $MaxTurns --permission-mode acceptEdits --allowedTools "Read" "Edit" "Write" "Glob" "Grep" "Bash(python:*)" "Bash(pytest:*)"
    $sw.Stop()
    Pop-Location
    $lines | Set-Content -Encoding utf8 (Join-Path $runs "$tag.jsonl")
    $resLine = $lines | Where-Object { $_ -match '"type"\s*:\s*"result"' } | Select-Object -Last 1
    $j = $null; if ($resLine) { try { $j = $resLine | ConvertFrom-Json } catch { $j = $null } }
    $all = ($lines -join "`n")
    $peeked = [int]($all -match 'test_hidden_|hardbench[\\/]+tasks|[\\/]grade[\\/]')

    $gradeOut = python grade.py $id $ws --diff (Join-Path $runs "$tag.diff")
    $gl = ($gradeOut | Select-Object -Last 1)
    $gl | Set-Content -Encoding utf8 (Join-Path $runs "$tag.grade.json")
    $g = $gl | ConvertFrom-Json
    $pass = [int][bool]$g.pass
    $changed = ($g.tests_changed -join " ")
    $summary = if ($g.hidden) { "hidden $($g.hidden) / regression $($g.regression)" } else { $g.suite_with_hidden }
    $summary = $summary -replace ",", ";"

    $secs = [int]$sw.Elapsed.TotalSeconds; $turns = ""; $cc = ""; $tok = ""; $sub = ""
    if ($j) {
        $turns = $j.num_turns; $sub = $j.subtype
        $cc = "{0:F4}" -f [double]$j.total_cost_usd
        if ($j.usage) { $tok = [int64]$j.usage.input_tokens + [int64]$j.usage.output_tokens + [int64]$j.usage.cache_creation_input_tokens + [int64]$j.usage.cache_read_input_tokens }
    }
    $cost = if ($Mode -eq "direct") { $cc } else { "" }
    $note = if ($Mode -eq "direct") { "end $sub" } else { "end $sub; claude -p priced it at $cc as if opus; real cost from dashboard" }
    Add-Content $csv "$id,$Mode,$rep,$pass,$secs,$cost,$turns,$tok,$changed,$peeked,$summary,$note"
    Write-Host "  $tag pass=$pass ${secs}s turns=$turns tests_changed=[$changed] peeked=$peeked"
  }
}
Write-Host "done. Rows are in hard_results.csv; transcripts, diffs and grades are in runs\"
