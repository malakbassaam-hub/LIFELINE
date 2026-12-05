<# 
.SYNOPSIS
Diagnose Gemini API connectivity and list available models.

.DESCRIPTION
Securely prompts for Gemini API key, then runs diagnostic to list available models
and test generateContent endpoint. Key is never echoed, logged, or written to disk.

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

# Set environment variable for this process only
$env:GEMINI_API_KEY = $apiKey

# Clear the plaintext variable immediately after use
$apiKey = $null

# Define the Python executable path
$pythonExe = "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe"

# Verify Python exists
if (-not (Test-Path $pythonExe)) {
    Write-Error "Python not found at $pythonExe"
    exit 1
}

# Run the diagnostic
Write-Host "`nRunning Gemini API diagnostic..." -ForegroundColor Green
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"
& $pythonExe scripts/gemini_diagnose.py

# Clear environment variable
$env:GEMINI_API_KEY = $null

Write-Host "`nDone. Environment variable cleared." -ForegroundColor Cyan