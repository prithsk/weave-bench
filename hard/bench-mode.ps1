# Switch Claude Code between Weave (routed) and Anthropic (direct) for the bench.
# Usage: .\bench-mode.ps1 routed | direct | restore
param([Parameter(Mandatory)][ValidateSet("routed","direct","restore")][string]$mode)
$path = "$HOME\.claude\settings.json"
$orig = "$HOME\.claude\settings.original.json"
if (-not (Test-Path $orig)) { Copy-Item $path $orig; Write-Host "Saved your original settings to $orig" }
if ($mode -eq "restore") { Copy-Item $orig $path -Force; Write-Host "Restored your original settings."; exit }

$s = Get-Content $orig -Raw | ConvertFrom-Json
# Turn off the truememory hooks so one run cannot recall the fix from an earlier run.
foreach ($k in @("SessionStart","SessionEnd","PreCompact")) { $s.hooks.PSObject.Properties.Remove($k) }
$s.hooks.UserPromptSubmit = @($s.hooks.UserPromptSubmit | Where-Object { ($_ | ConvertTo-Json -Depth 20) -notmatch "truememory" })
# Same effort level in both modes.
$s.effortLevel = "high"
if ($mode -eq "direct") {
    $s.env.PSObject.Properties.Remove("ANTHROPIC_BASE_URL")
    $s.env.PSObject.Properties.Remove("ANTHROPIC_CUSTOM_HEADERS")
    $s.model = "claude-opus-5-5"
}
[IO.File]::WriteAllText($path, ($s | ConvertTo-Json -Depth 20), (New-Object Text.UTF8Encoding $false))
Write-Host "Mode: $mode. model=$($s.model) base_url=$($s.env.ANTHROPIC_BASE_URL)"
