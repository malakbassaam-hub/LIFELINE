# Records clip 12 (Live Gemini Intelligence) with a masked key.
# The key exists only in this process and the child server; it is never printed or written to disk.
$ErrorActionPreference = "Stop"
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"
$python = "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe"
if (-not (Test-Path $python)) { Write-Error "Python 3.12 not found: $python"; exit 1 }

Write-Host ""
Write-Host "LIFELINE live-Gemini clip recorder" -ForegroundColor Cyan
Write-Host "The key is read with masked input and stays in memory only." -ForegroundColor DarkGray
$secure = Read-Host "Gemini API key (hidden)" -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try { $key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
if (-not $key) { Write-Error "No key entered."; exit 1 }

$env:HOST = "127.0.0.1"
$env:PORT = "8012"
$env:LIFELINE_EXTRACTOR = "gemini"
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
$env:GEMINI_API_VERSION = "v1beta"
$env:GEMINI_API_KEY = $key
$env:REC_BASE = "http://127.0.0.1:8012/"
$env:PYTHONIOENCODING = "utf-8"

$srv = $null
try {
    $srv = Start-Process -FilePath "py" -ArgumentList @("-3", "run.py") -WorkingDirectory (Get-Location) -PassThru -WindowStyle Hidden
    $ready = $false
    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 500
        try {
            $s = Invoke-RestMethod -Uri "http://127.0.0.1:8012/api/state" -Headers @{ "X-Session" = "record-key-check" } -TimeoutSec 3
            if ($s.meta.extractor.mode -eq "gemini") { $ready = $true; break }
        } catch { }
    }
    if (-not $ready) { throw "Server did not become ready with the Gemini extractor." }

    & $python "scripts\cinematic_record.py" --only "12"
    $code = $LASTEXITCODE
    $out = "clips\FINAL\12_Live_Gemini_Intelligence.mp4"
    if (Test-Path $out) {
        $len = (Get-Item $out).Length
        Write-Host ("PASS clip 12 written: {0} ({1:N1} MB)" -f $out, ($len / 1MB)) -ForegroundColor Green
    } else {
        Write-Host "FAIL clip 12 was not written. Check the recorder output above." -ForegroundColor Red
    }
    exit $code
}
finally {
    if ($srv) { Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue }
    foreach ($k in @("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_API_VERSION", "LIFELINE_EXTRACTOR", "REC_BASE", "HOST", "PORT")) {
        Remove-Item "Env:$k" -ErrorAction SilentlyContinue
    }
}
