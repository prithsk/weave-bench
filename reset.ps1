# Put the repo back to the untouched starting point before each run. results.csv is kept.
Copy-Item results.csv "$env:TEMP\wb-results.csv" -Force
git checkout -- .
git clean -fdq
Copy-Item "$env:TEMP\wb-results.csv" results.csv -Force
Write-Host "Reset to the starting point. results.csv kept."
