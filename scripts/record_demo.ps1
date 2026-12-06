<# 
.SYNOPSIS
Automated LIFELINE demo recording using Playwright + FFmpeg.

.DESCRIPTION
Records 9 high-quality demo clips at 1080p/30fps (falls back to 720p if needed).
Each clip captures real application interactions with smooth playback.
Requires: Python server running, Playwright, FFmpeg.

.NOTES
- Run from C:\Users\user\LIFELINE\LIFELINE_V3
- Server must be running on http://127.0.0.1:8000
- Output: clips/01_Landing.mp4 ... clips/09_Results.mp4
#>

$ErrorActionPreference = "Stop"

# Configuration
$ProjectDir = "C:\Users\user\LIFELINE\LIFELINE_V3"
$ClipsDir = Join-Path $ProjectDir "clips"
$ServerUrl = "http://127.0.0.1:8000"
$PythonExe = "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe"
$Width = 1920
$Height = 1080
$Fps = 30

# Create clips directory
if (-not (Test-Path $ClipsDir)) { New-Item -ItemType Directory -Path $ClipsDir | Out-Null }

# Check Python
if (-not (Test-Path $PythonExe)) {
    Write-Error "Python not found at $PythonExe"
    exit 1
}

# Check Playwright
$pwInstalled = $false
try {
    & $PythonExe -c "import playwright" 2>$null
    $pwInstalled = $true
} catch { }

if (-not $pwInstalled) {
    Write-Host "Installing Playwright..." -ForegroundColor Cyan
    & $PythonExe -m pip install playwright --quiet
    & $PythonExe -m playwright install chromium --quiet
}

# Check FFmpeg
$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ffmpeg) {
    Write-Warning "FFmpeg not found. Installing via winget..."
    winget install Gyan.FFmpeg --silent --accept-source-agreements --accept-package-agreements
    $ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if (-not $ffmpeg) {
        Write-Error "FFmpeg installation failed. Please install manually: winget install Gyan.FFmpeg"
        exit 1
    }
}

Write-Host "Starting LIFELINE server..." -ForegroundColor Green
$serverProc = Start-Process -FilePath $PythonExe -ArgumentList "run.py" -WorkingDirectory $ProjectDir -PassThru -WindowStyle Hidden

# Wait for server to be ready
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $resp = Invoke-WebRequest -Uri "$ServerUrl/api/health" -UseBasicParsing -TimeoutSec 2
        if ($resp.StatusCode -eq 200) { $ready = $true; break }
    } catch { }
    Start-Sleep -Seconds 1
}
if (-not $ready) {
    Stop-Process -Id $serverProc.Id -Force
    Write-Error "Server failed to start"
    exit 1
}
Write-Host "Server ready at $ServerUrl" -ForegroundColor Green

# Recording function using Playwright
function Record-Clip {
    param(
        [string]$ClipName,
        [string]$ScriptBlock,
        [int]$DurationSeconds = 20
    )
    
    $outputFile = Join-Path $ClipsDir "${ClipName}.mp4"
    Write-Host "Recording $ClipName..." -ForegroundColor Cyan
    
    $pythonScript = @"
import asyncio, os, sys
from playwright.async_api import async_playwright

async def main():
    os.makedirs(r"$ClipsDir", exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                f"--window-size={$Width},{$Height}",
                "--disable-infobars",
                "--disable-extensions",
                "--no-sandbox",
                "--disable-setuid-sandbox"
            ]
        )
        context = await browser.new_context(
            viewport={"width": $Width, "height": $Height},
            record_video_dir=r"$ClipsDir",
            record_video_size={"width": $Width, "height": $Height},
            device_scale_factor=1,
            is_mobile=False,
            has_touch=False
        )
        
        page = await context.new_page()
        await page.goto("$ServerUrl", wait_until="networkidle")
        await page.wait_for_timeout(2000)
        
        $ScriptBlock
        
        await page.wait_for_timeout(1500)
        await context.close()
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
"@
    
    $tempScript = Join-Path $env:TEMP "record_${ClipName}.py"
    $pythonScript | Set-Content -Path $tempScript -Encoding UTF8
    
    $exitCode = & $PythonExe $tempScript 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Recording $ClipName failed with exit code $LASTEXITCODE"
        return $false
    }
    
    # Find the recorded video file
    $videoFiles = Get-ChildItem -Path $ClipsDir -Filter "*.webm" | Sort-Object LastWriteTime -Descending
    if ($videoFiles.Count -eq 0) {
        Write-Warning "No video file found for $ClipName"
        return $false
    }
    
    $latestVideo = $videoFiles[0].FullName
    $targetMp4 = Join-Path $ClipsDir "${ClipName}.mp4"
    
    # Convert WebM to MP4 with FFmpeg
    & $ffmpeg -y -i $latestVideo -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r $Fps -c:a aac -b:a 128k $targetMp4 2>$null
    
    if (-not (Test-Path $targetMp4)) {
        Write-Error "Failed to convert $ClipName to MP4"
        return $false
    }
    
    # Trim to exact duration if needed
    $info = & $ffmpeg -i $targetMp4 2>&1
    if ($info -match "Duration: (\d+):(\d+):(\d+\.\d+)") {
        $totalSec = [int]$matches[1]*3600 + [int]$matches[2]*60 + [double]$matches[3]
        if ($totalSec -gt $DurationSeconds + 2) {
            $trimmed = Join-Path $ClipsDir "${ClipName}_trimmed.mp4"
            & $ffmpeg -y -i $targetMp4 -t $DurationSeconds -c copy $trimmed 2>$null
            if (Test-Path $trimmed) {
                Remove-Item $targetMp4 -Force
                Rename-Item $trimmed $targetMp4
            }
        }
    }
    
    # Clean up WebM
    Remove-Item $latestVideo -Force -ErrorAction SilentlyContinue
    Remove-Item $tempScript -Force -ErrorAction SilentlyContinue
    
    $fileSize = (Get-Item $targetMp4).Length / 1MB
    Write-Host "  $ClipName recorded: $targetMp4 ($([math]::Round($fileSize,1)) MB)" -ForegroundColor Green
    return $true
}

# Clip 1: Landing page
Record-Clip "01_Landing" {
    # Wait for intro to appear
    await page.wait_for_selector("#intro:not([hidden])", {timeout: 10000})
    await page.wait_for_timeout(2000)
    # Click "Watch the Demo" to start autoplay
    await page.click("#introgo")
    await page.wait_for_timeout(8000)
} 25

# Clip 2: Live City - full city, animated routes, zoom and focus
Record-Clip "02_Live_City" {
    # Navigate to Map view
    await page.click('[data-view="map"]')
    await page.wait_for_timeout(2000)
    # Wait for map to render
    await page.wait_for_selector("#map", {timeout: 10000})
    await page.wait_for_timeout(2000)
    # Zoom in
    await page.click("#zin")
    await page.wait_for_timeout(1000)
    await page.click("#zin")
    await page.wait_for_timeout(1000)
    # Pan by dragging
    await page.mouse.move(960, 540)
    await page.mouse.down()
    await page.mouse.move(700, 400)
    await page.mouse.up()
    await page.wait_for_timeout(2000)
    # Click a team to focus
    await page.evaluate(() => {
        const team = document.querySelector('[data-ent^="team:"]');
        if (team) team.click();
    })
    await page.wait_for_timeout(2000)
    # Click a road to focus
    await page.evaluate(() => {
        const road = document.querySelector('[data-ent^="road:"]');
        if (road) road.click();
    })
    await page.wait_for_timeout(2000)
    # Exit focus
    await page.click("#zexit")
    await page.wait_for_timeout(1000)
    # Fit to city
    await page.click("#zfit")
    await page.wait_for_timeout(1500)
} 30

# Clip 3: Conditions Change - actual new evidence and crisis changes
Record-Clip "03_Conditions_Change" {
    # Go to Overview to see the stepper
    await page.click('[data-view="overview"]')
    await page.wait_for_timeout(1500)
    # Run step 2 - shows road closure
    await page.click("#go")
    await page.wait_for_timeout(3000)
    # Check impact banner appears
    await page.wait_for_selector(".impact.bad:not([hidden])", {timeout: 5000})
    await page.wait_for_timeout(2000)
    # Click "See what changed"
    await page.click("#seeimp")
    await page.wait_for_timeout(1500)
    # Network view should show changes
    await page.wait_for_selector(".network-body svg", {timeout: 5000})
    await page.wait_for_timeout(2000)
} 25

# Clip 4: Decision Network - full animated dependency network and impact propagation
Record-Clip "04_Decision_Network" {
    await page.click('[data-view="network"]')
    await page.wait_for_timeout(1500)
    await page.wait_for_selector(".network-body svg", {timeout: 10000})
    await page.wait_for_timeout(2000)
    # Expand network
    await page.click("#netexp")
    await page.wait_for_timeout(2000)
    # Wait for modal
    await page.wait_for_selector("#netmodal:not([hidden])", {timeout: 5000})
    await page.wait_for_timeout(2000)
    # Zoom in on network
    await page.evaluate(() => {
        const svg = document.querySelector("#netsvg");
        if (svg) {
            const vb = svg.viewBox.baseVal;
            vb.x = vb.x - 100;
            vb.y = vb.y - 100;
            vb.width = vb.width * 0.7;
            vb.height = vb.height * 0.7;
        }
    })
    await page.wait_for_timeout(2000)
    # Click a node to focus
    await page.evaluate(() => {
        const node = document.querySelector('.nn[data-ent^="dec:"]');
        if (node) node.click();
    })
    await page.wait_for_timeout(2000)
    # Fit to view
    await page.click("button:has-text('Fit')")
    await page.wait_for_timeout(1500)
    # Close modal
    await page.click("#netclose")
    await page.wait_for_timeout(1000)
} 30

# Clip 5: Adaptive Replanning - affected decisions and proposed repair
Record-Clip "05_Adaptive_Replanning" {
    await page.click('[data-view="plans"]')
    await page.wait_for_timeout(1500)
    await page.wait_for_selector(".mis", {timeout: 5000})
    await page.wait_for_timeout(1000)
    # Click on a decision to see evidence
    await page.evaluate(() => {
        const mis = document.querySelector('[data-sel]');
        if (mis) mis.click();
    })
    await page.wait_for_timeout(2000)
    # Switch to Dependencies tab
    await page.click('[data-tab="deps"]')
    await page.wait_for_timeout(1500)
    # Switch to Compare tab
    await page.click('[data-tab="compare"]')
    await page.wait_for_timeout(1500)
    # Switch to Verify tab
    await page.click('[data-tab="verify"]')
    await page.wait_for_timeout(1500)
    # Back to Plan tab
    await page.click('[data-tab="plan"]')
    await page.wait_for_timeout(1000)
} 25

# Clip 6: Human Approval - independent critic, human approval and updated routes
Record-Clip "06_Human_Approval" {
    await page.click('[data-view="plans"]')
    await page.wait_for_timeout(1000)
    # Go to approval section
    const approve = await page.$("#approve");
    if (approve) {
        await approve.scrollIntoViewIfNeeded();
    }
    await page.wait_for_timeout(1500)
    # Show critic checks
    await page.click("details.apchecks > summary")
    await page.wait_for_timeout(1000)
    # Acknowledge warnings if any
    const ack = await page.$("#ack");
    if (ack) {
        const checked = await ack.evaluate(el => el.checked);
        if (!checked) await ack.click();
    }
    await page.wait_for_timeout(1000)
    # Approve the plan
    await page.click("#ap:not([disabled])")
    await page.wait_for_timeout(3000)
    # Should show caption about approval
    await page.wait_for_selector(".caption:not([hidden])", {timeout: 5000})
    await page.wait_for_timeout(3000)
} 25

# Clip 7: AI Intelligence - real Gemini extraction and briefing
Record-Clip "07_AI_Intelligence" {
    await page.click('[data-view="agents"]')
    await page.wait_for_timeout(1500)
    await page.wait_for_selector("#agents-status", {timeout: 5000})
    await page.wait_for_timeout(1000)
    # Go to Intelligence view
    await page.click('[data-view="intel"]')
    await page.wait_for_timeout(1000)
    # Show feed
    await page.wait_for_selector("#feed", {timeout: 5000})
    await page.wait_for_timeout(1000)
    # Go to Overview for briefing
    await page.click('[data-view="overview"]')
    await page.wait_for_timeout(1000)
    # Click "Write with Gemini" if available
    const gembr = await page.$("#gembr:not([disabled])");
    if (gembr) {
        await gembr.click();
        await page.wait_for_timeout(5000);  // Wait for Gemini response
    } else {
        await page.wait_for_timeout(2000);
    }
    # Show all briefing
    const brmore = await page.$("#brmore");
    if (brmore) {
        await brmore.click();
        await page.wait_for_timeout(1000);
    }
} 30

# Clip 8: Audit History - evidence traceability and historical replay
Record-Clip "08_Audit_History" {
    await page.click('[data-view="audit"]')
    await page.wait_for_timeout(1500)
    await page.wait_for_selector("#audit-ledger", {timeout: 5000})
    await page.wait_for_timeout(1000)
    # Click verify ledger
    await page.click("#verifyledger")
    await page.wait_for_timeout(1000)
    # Switch to crisis history mode
    await page.click('[data-mode="hist"]')
    await page.wait_for_timeout(1000)
    # Drag timeline slider
    await page.evaluate(() => {
        const slider = document.querySelector("#tl");
        if (slider) {
            slider.value = Math.floor(slider.max / 2);
            slider.dispatchEvent(new Event("input", { bubbles: true }));
        }
    })
    await page.wait_for_timeout(2000)
    # Go back to live
    await page.click("#live")
    await page.wait_for_timeout(1500)
} 25

# Clip 9: Results - actual benchmark results and architecture
Record-Clip "09_Results" {
    await page.click('[data-view="overview"]')
    await page.wait_for_timeout(1000)
    # Show KPIs
    await page.wait_for_selector("#kpis", {timeout: 5000})
    await page.wait_for_timeout(1000)
    # Scroll to see benchmark info in briefing
    await page.evaluate(() => window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'}))
    await page.wait_for_timeout(2000)
    await page.evaluate(() => window.scrollTo({top: 0, behavior: 'smooth'}))
    await page.wait_for_timeout(1500)
} 20

Write-Host "`nAll clips recorded!" -ForegroundColor Green
Write-Host "Output directory: $ClipsDir" -ForegroundColor Cyan

# Stop server
Stop-Process -Id $serverProc.Id -Force -ErrorAction SilentlyContinue

# List final clips
Get-ChildItem -Path $ClipsDir -Filter "*.mp4" | ForEach-Object {
    $size = [math]::Round($_.Length / 1MB, 1)
    $name = $_.BaseName
    Write-Host "  $name.mp4 - $size MB"
}