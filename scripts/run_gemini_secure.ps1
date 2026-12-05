<# 
.SYNOPSIS
Securely prompts for Gemini API key and runs the smoke test. Key is never echoed, logged, or written to disk.

.DESCRIPTION
Uses Read-Host -AsSecureString to mask input, converts to plaintext only in memory,
sets environment variables for the current process, runs the smoke test, then clears the variable.

.NOTES
- Run from the LIFELINE_V3 directory
- Requires GEMINI_API_KEY from Google AI Studio (https://aistudio.google.com)
- Uses the correct Python 3.12 executable path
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

# Run the smoke test
Write-Host "`nRunning Gemini smoke test..." -ForegroundColor Green
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"
& $pythonExe scripts/gemini_smoke.py

# Clear environment variables
$env:GEMINI_API_KEY = $null
$env:LIFELINE_EXTRACTOR = $null
$env:GEMINI_MODEL = $null

Write-Host "`nDone. Environment variables cleared." -ForegroundColor Cyan