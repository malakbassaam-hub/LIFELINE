#!/usr/bin/env python3
"""
LIFELINE V3 Automated Demo Recording
Records 9 clips using Playwright + FFmpeg.
Run from C:/Users/user/LIFELINE/LIFELINE_V3
"""
import asyncio
import os
import subprocess
import sys
import shutil
from pathlib import Path

# Configuration
PROJECT_DIR = Path("C:/Users/user/LIFELINE/LIFELINE_V3")
CLIPS_DIR = PROJECT_DIR / "clips"
SERVER_URL = "http://127.0.0.1:8000"
PYTHON_EXE = "C:/Users/user/AppData/Local/Programs/Python/Python312/python.exe"
FFMPEG_EXE = "C:/Users/user/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
WIDTH = 1920
HEIGHT = 1080
FPS = 30

CLIPS_DIR.mkdir(exist_ok=True)

def check_ffmpeg():
    """Check if FFmpeg is available."""
    return Path(FFMPEG_EXE).exists()

async def record_clip(page, clip_name, script_fn, duration_seconds=20):
    """Record a single clip."""
    print(f"Recording {clip_name}...")
    
    try:
        await script_fn(page)
        await page.wait_for_timeout(1500)
    except Exception as e:
        print(f"  Error during {clip_name}: {e}")
        return False
    
    # Find the recorded video file
    webm_files = list(CLIPS_DIR.glob("*.webm"))
    if not webm_files:
        print(f"  No video file found for {clip_name}")
        return False
    
    latest_webm = max(webm_files, key=lambda f: f.stat().st_mtime)
    target_mp4 = CLIPS_DIR / f"{clip_name}.mp4"
    
    # Convert WebM to MP4
    try:
        subprocess.run([
            FFMPEG_EXE, "-y", "-i", str(latest_webm),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "128k",
            str(target_mp4)
        ], check=True, capture_output=True, timeout=60)
    except subprocess.CalledProcessError as e:
        print(f"  FFmpeg conversion failed: {e}")
        return False
    except FileNotFoundError:
        print("  FFmpeg not found")
        return False
    
    # Clean up WebM
    latest_webm.unlink(missing_ok=True)
    
    size_mb = target_mp4.stat().st_size / (1024 * 1024)
    print(f"  {clip_name} recorded: {target_mp4} ({size_mb:.1f} MB)")
    return True

async def main():
    if not check_ffmpeg():
        print("FFmpeg not found. Install with: winget install Gyan.FFmpeg")
        return 1
    
    # Start server
    print("Starting LIFELINE server...")
    server_proc = subprocess.Popen([PYTHON_EXE, "run.py"], cwd=PROJECT_DIR)
    
    # Wait for server
    import urllib.request
    ready = False
    for _ in range(30):
        try:
            with urllib.request.urlopen(f"{SERVER_URL}/api/health", timeout=2) as resp:
                if resp.status == 200:
                    ready = True
                    break
        except:
            pass
        await asyncio.sleep(1)
    
    if not ready:
        server_proc.terminate()
        print("Server failed to start")
        return 1
    
    print("Server ready")
    
    # Launch Playwright
    from playwright.async_api import async_playwright
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--headless=True",
                f"--window-size={WIDTH},{HEIGHT}",
                "--disable-infobars",
                "--disable-extensions",
                "--no-sandbox",
                "--disable-setuid-sandbox"
            ]
        )
        
        # Define clip recording functions as async functions
        async def clip_01_landing(pg):
            # Wait for intro to appear (may already be dismissed)
            try:
                await pg.wait_for_selector("#intro:not([hidden])", timeout=3000)
                await pg.wait_for_timeout(2000)
                # Click "Watch the Demo" to start autoplay
                await pg.click("#introgo")
                await pg.wait_for_timeout(8000)
            except:
                # Intro already dismissed, continue
                pass
        
        async def clip_02_live_city(pg):
            # Navigate to Map view
            await pg.evaluate("() => { window.setView('map'); }")
            await pg.wait_for_selector('#view-map:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(2000)
            # Wait for map to render
            await pg.wait_for_selector("#map", timeout=10000)
            await pg.wait_for_timeout(2000)
            # Zoom in
            await pg.click("#zin")
            await pg.wait_for_timeout(1000)
            await pg.click("#zin")
            await pg.wait_for_timeout(1000)
            # Pan by dragging
            await pg.mouse.move(960, 540)
            await pg.mouse.down()
            await pg.mouse.move(700, 400)
            await pg.mouse.up()
            await pg.wait_for_timeout(2000)
            # Click a team to focus
            await pg.evaluate("() => { const t = document.querySelector('[data-ent^=\"team:\"]'); if (t) t.click(); }")
            await pg.wait_for_timeout(2000)
            # Click a road to focus
            await pg.evaluate("() => { const r = document.querySelector('[data-ent^=\"road:\"]'); if (r) r.click(); }")
            await pg.wait_for_timeout(2000)
            # Exit focus if active
            try:
                await pg.click("#zexit", timeout=2000)
                await pg.wait_for_timeout(1000)
            except:
                pass
            # Fit to city
            await pg.click("#zfit")
            await pg.wait_for_timeout(1500)
        
        async def clip_03_conditions_change(pg):
            # Go to Overview to see the stepper
            await pg.evaluate("() => { window.setView('overview'); }")
            await pg.wait_for_selector('#view-overview:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1500)
            # Run step 2 - shows road closure
            await pg.click("#go")
            await pg.wait_for_timeout(3000)
            # Check impact banner appears
            await pg.wait_for_selector(".impact.bad:not([hidden])", timeout=5000)
            await pg.wait_for_timeout(2000)
            # Click "See what changed"
            await pg.click("#seeimp")
            await pg.wait_for_timeout(1500)
            # Network view should show changes
            await pg.wait_for_selector(".network-body svg", timeout=5000)
            await pg.wait_for_timeout(2000)
        
        async def clip_04_decision_network(pg):
            await pg.evaluate("() => { window.setView('network'); }")
            await pg.wait_for_selector('#view-network:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1500)
            await pg.wait_for_selector(".network-body svg", timeout=10000)
            await pg.wait_for_timeout(2000)
            # Expand network
            await pg.click("#netexp")
            await pg.wait_for_timeout(2000)
            # Wait for modal
            await pg.wait_for_selector("#netmodal:not([hidden])", timeout=5000)
            await pg.wait_for_timeout(2000)
            # Zoom in on network
            await pg.evaluate("() => { const svg = document.querySelector('#netsvg'); if (svg) { const vb = svg.viewBox.baseVal; vb.x -= 100; vb.y -= 100; vb.width *= 0.7; vb.height *= 0.7; } }")
            await pg.wait_for_timeout(2000)
            # Click a node to focus
            await pg.evaluate("() => { const n = document.querySelector('.nn[data-ent^=\"dec:\"]'); if (n) n.click(); }")
            await pg.wait_for_timeout(2000)
            # Fit to view
            await pg.click("button:has-text('Fit')")
            await pg.wait_for_timeout(1500)
            # Close modal
            await pg.click("#netclose")
        
        async def clip_05_adaptive_replanning(pg):
            await pg.evaluate("() => { window.setView('plans'); }")
            await pg.wait_for_selector('#view-plans:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1500)
            await pg.wait_for_selector(".mis", timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { const m = document.querySelector('[data-sel]'); if (m) m.click(); }")
            await pg.wait_for_timeout(2000)
            await pg.click('[data-tab="deps"]')
            await pg.wait_for_timeout(1500)
            await pg.click('[data-tab="compare"]')
            await pg.wait_for_timeout(1500)
            await pg.click('[data-tab="verify"]')
            await pg.wait_for_timeout(1500)
            await pg.click('[data-tab="plan"]')
            await pg.wait_for_timeout(1000)
        
        async def clip_06_human_approval(pg):
            await pg.evaluate("() => { window.setView('plans'); }")
            await pg.wait_for_selector('#view-plans:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { const a = document.querySelector('#approve'); if (a) a.scrollIntoViewIfNeeded(); }")
            await pg.wait_for_timeout(1500)
            await pg.click("details.apchecks > summary")
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { const ack = document.querySelector('#ack'); if (ack && !ack.checked) ack.click(); }")
            await pg.wait_for_timeout(1000)
            await pg.click("#ap:not([disabled])")
            await pg.wait_for_timeout(3000)
            await pg.wait_for_selector(".caption:not([hidden])", timeout=5000)
            await pg.wait_for_timeout(3000)
        
        async def clip_07_ai_intelligence(pg):
            await pg.evaluate("() => { window.setView('agents'); }")
            await pg.wait_for_selector('#view-agents:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1500)
            await pg.wait_for_selector("#agents-status", timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { window.setView('intel'); }")
            await pg.wait_for_selector('#view-intel:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.wait_for_selector("#feed", timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { window.setView('overview'); }")
            await pg.wait_for_selector('#view-overview:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { const g = document.querySelector('#gembr:not([disabled])'); if (g) g.click(); }")
            await pg.wait_for_timeout(5000)
            await pg.evaluate("() => { const m = document.querySelector('#brmore'); if (m) m.click(); }")
            await pg.wait_for_timeout(1000)
        
        async def clip_08_audit_history(pg):
            await pg.evaluate("() => { window.setView('audit'); }")
            await pg.wait_for_selector('#view-audit:not([hidden])', timeout=5000)
            await pg.wait_for_timeout(1500)
            await pg.wait_for_selector("#audit-ledger", timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.click("#verifyledger")
            await pg.wait_for_timeout(1000)
            await pg.click('[data-mode="hist"]')
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { const s = document.querySelector('#tl'); if (s) { s.value = Math.floor(s.max / 2); s.dispatchEvent(new Event('input', {bubbles:true})); } }")
            await pg.wait_for_timeout(2000)
            await pg.click("#live")
            await pg.wait_for_timeout(1500)
        
        async def clip_09_results(pg):
            await pg.click('[data-view="overview"]')
            await pg.wait_for_timeout(1000)
            await pg.wait_for_selector("#kpis", timeout=5000)
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
            await pg.wait_for_timeout(2000)
            await pg.evaluate("() => window.scrollTo({top: 0, behavior: 'smooth'})")
            await pg.wait_for_timeout(1500)
        
        clips = [
            ("01_Landing", clip_01_landing, 25),
            ("02_Live_City", clip_02_live_city, 30),
            ("03_Conditions_Change", clip_03_conditions_change, 25),
            ("04_Decision_Network", clip_04_decision_network, 30),
            ("05_Adaptive_Replanning", clip_05_adaptive_replanning, 25),
            ("06_Human_Approval", clip_06_human_approval, 25),
            ("07_AI_Intelligence", clip_07_ai_intelligence, 30),
            ("08_Audit_History", clip_08_audit_history, 25),
            ("09_Results", clip_09_results, 20),
        ]
        
        # Create a single context for all clips
        context = await browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            record_video_dir=str(CLIPS_DIR),
            record_video_size={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1
        )
        
        for clip_name, script_fn, duration in clips:
            page = await context.new_page()
            await page.goto(SERVER_URL, wait_until="networkidle")
            await page.wait_for_timeout(2000)
            await record_clip(page, clip_name, script_fn, duration)
            # No context close here - close after all clips
        
        await context.close()
        await browser.close()
    
    server_proc.terminate()
    
    print("\nAll clips recorded!")
    print(f"Output directory: {CLIPS_DIR}")
    for mp4 in sorted(CLIPS_DIR.glob("*.mp4")):
        size = mp4.stat().st_size / (1024 * 1024)
        print(f"  {mp4.name} - {size:.1f} MB")
    
    return 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))