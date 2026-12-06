<#
.SYNOPSIS
Securely runs the end-to-end live Gemini integration check.

.DESCRIPTION
Prompts for the API key with masked input (Read-Host -AsSecureString), passes it to Python only
through this process's environment, and restores the original environment afterward. The key is
never echoed, written to disk, or placed in a URL.

Runs scripts/gemini_live_test.py, which makes real generateContent calls, validates extraction and
briefing, checks prompt-injection quarantine, and starts the actual application to prove it uses
live Gemini.

.PARAMETER Model
Preferred model id. On a 404 the adapter resolves a working generateContent model automatically.

.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_gemini_live_test.ps1
#>
param([string]$Model = "gemini-3.5-flash-lite")

$ErrorActionPreference = "Stop"
$secureKey = $null
$bstr = [IntPtr]::Zero
$apiKey = $null
$exitCode = 1
$variableNames = @("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_API_VERSION", "GEMINI_MODELS_URL",
                   "GEMINI_ENDPOINT", "LIFELINE_EXTRACTOR")
$previous = @{}
foreach ($name in $variableNames) {
    $previous[$name] = [Environment]::GetEnvironmentVariable($name, "Process")
}

try {
    $secureKey = Read-Host "Gemini API key (input is masked)" -AsSecureString
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
    $apiKey = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr).Trim()
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    $bstr = [IntPtr]::Zero
    $secureKey.Dispose()
    $secureKey = $null

    if ([string]::IsNullOrWhiteSpace($apiKey)) {
        throw "No API key entered."
    }

    # Never inherit a stale endpoint override from the caller: talk to the real Google API.
    $env:GEMINI_API_KEY = $apiKey
    $env:GEMINI_MODEL = $Model
    $env:GEMINI_API_VERSION = "v1beta"
    $env:LIFELINE_EXTRACTOR = "gemini"
    Remove-Item Env:GEMINI_ENDPOINT -ErrorAction SilentlyContinue
    Remove-Item Env:GEMINI_MODELS_URL -ErrorAction SilentlyContinue
    $apiKey = $null

    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        $pythonExe = $launcher.Source
        $pythonPrefix = @("-3")
    } else {
        $launcher = Get-Command python.exe -ErrorAction SilentlyContinue
        if (-not $launcher) {
            throw "Python launcher not found. Install Python 3.10+ and the Python launcher."
        }
        $pythonExe = $launcher.Source
        $pythonPrefix = @()
    }

    & $pythonExe @pythonPrefix --version
    if ($LASTEXITCODE -ne 0) {
        throw "Python launcher failed; install Python 3.10+ or repair the Python launcher."
    }

    Set-Location (Split-Path $PSScriptRoot)
    $testScript = Join-Path $PSScriptRoot "gemini_live_test.py"
    & $pythonExe @pythonPrefix $testScript
    $exitCode = $LASTEXITCODE
    if ($exitCode -eq 0) {
        Write-Host "LIVE GEMINI INTEGRATION VERIFIED" -ForegroundColor Green
    } else {
        Write-Host "LIVE GEMINI INTEGRATION NOT VERIFIED (exit $exitCode)." -ForegroundColor Red
    }
} catch {
    Write-Host "LIVE GEMINI INTEGRATION BLOCKED: $($_.Exception.Message)" -ForegroundColor Red
    $exitCode = 1
} finally {
    if ($bstr -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
    if ($secureKey) {
        $secureKey.Dispose()
    }
    $apiKey = $null
    foreach ($name in $variableNames) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name], "Process")
    }
}

exit $exitCode
