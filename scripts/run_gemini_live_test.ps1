<# 
.SYNOPSIS
Complete Gemini live test: connectivity, extraction, briefing, injection quarantine.

.DESCRIPTION
Securely prompts for Gemini API key, then runs comprehensive live test including:
1. Model connectivity (generateContent)
2. Live extraction with validation
3. Live briefing generation
4. Injection quarantine verification

Key is never echoed, logged, or written to disk.

.NOTES
- Run from the LIFELINE_V3 directory
- Requires GEMINI_API_KEY from Google AI Studio (https://aistudio.google.com)
- Uses the correct Python 3.12 executable path
- Uses gemini-3.5-flash-lite as primary model
#>

# Prompt for API key with masked input
Write-Host "Enter your Gemini API key (input is masked):" -ForegroundColor Cyan
$secureKey = Read-Host -AsSecureString

# Convert SecureString to plaintext only in memory
$bstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
$apiKey = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
[System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)

if (-not $apiKey -or $apiKey.Trim() -eq "") {
    Write-Error "No API key entered. Aborting."
    exit 1
}

# Set environment variables for this process only
$env:GEMINI_API_KEY = $apiKey
$env:LIFELINE_EXTRACTOR = "gemini"
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"

# Clear the plaintext variable immediately after use
$apiKey = $null

# Define the Python executable path
$pythonExe = "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe"

# Verify Python exists
if (-not (Test-Path $pythonExe)) {
    Write-Error "Python not found at $pythonExe"
    exit 1
}

# Run the comprehensive live test
Write-Host "`nRunning complete Gemini live test..." -ForegroundColor Green
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"
$exitCode = & $pythonExe scripts/gemini_live_test.py

# Clear environment variables
$env:GEMINI_API_KEY = $null
$env:LIFELINE_EXTRACTOR = $null
$env:GEMINI_MODEL = $null

if ($exitCode -eq 0) {
    Write-Host "`nLIVE GEMINI INTEGRATION VERIFIED" -ForegroundColor Green
} else {
    Write-Host "`nLIVE GEMINI TEST FAILED" -ForegroundColor Red
}
Write-Host "Environment variables cleared." -ForegroundColor Cyan
exit $exitCode