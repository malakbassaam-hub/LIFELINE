<#
.SYNOPSIS
List models available to the supplied Gemini key.

.NOTES
For the complete live integration check, use .\scripts\run_gemini_live_test.ps1.
#>

$ErrorActionPreference = "Stop"
$secureKey = $null
$bstr = [IntPtr]::Zero
$apiKey = $null
$exitCode = 1
$previous = [Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "Process")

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
    & $pythonExe @pythonPrefix (Join-Path $PSScriptRoot "gemini_diagnose.py")
    $exitCode = $LASTEXITCODE
} catch {
    Write-Host "Gemini model diagnostic blocked: $($_.Exception.Message)" -ForegroundColor Red
    $exitCode = 1
} finally {
    if ($bstr -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
    if ($secureKey) {
        $secureKey.Dispose()
    }
    $apiKey = $null
    [Environment]::SetEnvironmentVariable("GEMINI_API_KEY", $previous, "Process")
}

exit $exitCode
