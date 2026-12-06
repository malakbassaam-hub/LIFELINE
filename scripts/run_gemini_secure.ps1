<#
.SYNOPSIS
Legacy secure entry point. Delegates to run_gemini_live_test.ps1 (one implementation).

.NOTES
Recommended command:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_gemini_live_test.ps1
#>
& (Join-Path $PSScriptRoot "run_gemini_live_test.ps1") @args
exit $LASTEXITCODE
