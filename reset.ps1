# Put the repo back to the untouched starting point before each run. results.csv is kept.
git checkout -- .
git clean -fdq -e results.csv
Write-Host "Reset to the starting point."
