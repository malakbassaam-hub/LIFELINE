<#
.SYNOPSIS
Securely runs the end-to-end live Gemini integration check.

.DESCRIPTION
Prompts for the API key with masked input, passes it to Python through this
process's environment only, and restores the original environment afterward.
#>

$ErrorActionPreference = "Stop"
$secureKey = $null
$bstr = [IntPtr]::Zero
$apiKey = $null
$exitCode = 1
$variableNames = @("GEMINI_API_KEY", "GEMINI_MODEL", "LIFELINE_EXTRACTOR")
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

    $env:GEMINI_API_KEY = $apiKey
    $env:GEMINI_MODEL = "gemini-3.5-flash-lite"
    $env:LIFELINE_EXTRACTOR = "gemini"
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
