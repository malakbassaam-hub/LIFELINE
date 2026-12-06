#!/usr/bin/env python3
"""LIFELINE cinematic recorder.

Silent 1920x1080 Playwright recordings of real interactions. Each clip gets its own
browser context and video file; raw WebM is preserved and an H.264 MP4 is produced.

Usage:
  python scripts/cinematic_record.py --list
  python scripts/cinematic_record.py --only 01,03,06
  python scripts/cinematic_record.py --only p0
  python scripts/cinematic_record.py            # all clips

Requires the app server at REC_BASE (default http://127.0.0.1:8010/).
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(r"C:\Users\user\LIFELINE\LIFELINE_V3")
OUT = ROOT / "clips" / "FINAL"
RAW = OUT / "raw"
BASE = os.environ.get("REC_BASE", "http://127.0.0.1:8010/").rstrip("/") + "/"
FFMPEG = os.environ.get(
    "FFMPEG",
    r"C:\Users\user\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe",
)
FFPROBE = str(Path(FFMPEG).with_name("ffprobe.exe"))
W, H = 1920, 1080
FPS = 30
OUT.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)

REPORT = "Ardenmere control: Lowfield Road near the river is under water. 20 people are trapped with three children, and the Millbrook shelter has no free places left."


# ------------------------------------------------------------------ camera / input
class Cam:
    def __init__(self):
        self.x, self.y = W * 0.5, H * 0.52

    def to(self, pg, x, y, steps=22, delay=0.011):
        x0, y0 = self.x, self.y
        for i in range(1, steps + 1):
            t = i / steps
            pg.mouse.move(x0 + (x - x0) * t, y0 + (y - y0) * t)
            pg.wait_for_timeout(int(delay * 1000))
        self.x, self.y = x, y

    def center(self, pg, loc, hold=260):
        loc.scroll_into_view_if_needed(timeout=15000)
        pg.wait_for_timeout(350)
        bb = loc.bounding_box()
        if not bb:
            return False
        x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
        self.to(pg, x, y)
        pg.wait_for_timeout(hold)
        return True


def settle(pg, ms=900):
    pg.wait_for_timeout(ms)


def hover_click(pg, cam, sel_or_loc, hold=260):
    loc = sel_or_loc if hasattr(sel_or_loc, "bounding_box") else pg.locator(sel_or_loc).first
    try:
        loc.scroll_into_view_if_needed(timeout=8000)
    except Exception:
        pass
    loc.wait_for(state="visible", timeout=20000)
    if not cam.center(pg, loc, hold):
        loc.click()
        return loc
    bb = loc.bounding_box()
    pg.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
    pg.wait_for_timeout(180)
    return loc


def state(pg):
    return pg.evaluate("() => window.LIFELINE_TEST.state()")


def next_id(pg):
    nx = state(pg)["meta"]["next"]
    return None if nx is None else nx["id"]


def boot(pg, cam, nointro=True, wait=1100):
    pg.goto(BASE + ("?nointro" if nointro else ""), wait_until="load")
    pg.wait_for_function("() => window.LIFELINE_TEST && window.LIFELINE_TEST.state()", timeout=30000)
    pg.wait_for_selector("#go", timeout=30000)
    settle(pg, wait)


def nav(pg, cam, view, wait=900):
    hover_click(pg, cam, f'#mainnav [data-view="{view}"]')
    pg.wait_for_function("(v) => window.LIFELINE_TEST.view() === v", arg=view, timeout=20000)
    settle(pg, wait)


def step(pg, cam):
    old = next_id(pg)
    hover_click(pg, cam, "#go")
    pg.wait_for_function(
        "(o) => { const n = window.LIFELINE_TEST.state().meta.next; return n === null || n.id !== o; }",
        arg=old,
        timeout=240000,
    )
    settle(pg, 1500)


def accept_draft(pg, cam):
    v = state(pg)["plan"]["version"]
    hover_click(pg, cam, "#doreplan")
    pg.wait_for_function("(v) => window.LIFELINE_TEST.state().plan.version > v", arg=v, timeout=90000)
    settle(pg, 1600)


def approve(pg, cam):
    nav(pg, cam, "plans", 700)
    ack = pg.locator("#ack")
    if ack.count():
        hover_click(pg, cam, "#ack", 220)
        settle(pg, 500)
    hover_click(pg, cam, "#ap")
    pg.wait_for_function("() => window.LIFELINE_TEST.state().approval.state === 'approved'", timeout=90000)
    settle(pg, 1400)


def map_zoom(pg, cam, times=3, up=True, gap=260):
    cam.to(pg, W * 0.52, H * 0.46, 16, 0.01)
    for _ in range(times):
        pg.mouse.wheel(0, -480 if up else 480)
        pg.wait_for_timeout(gap)


def map_pan(pg, cam, dx, dy, steps=18):
    x, y = W * 0.5, H * 0.5
    cam.to(pg, x, y, 12, 0.01)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(x + dx * i / steps, y + dy * i / steps)
        pg.wait_for_timeout(22)
    pg.mouse.up()
    settle(pg, 500)


def focus_map(pg, cam, selector, hold=3000, clear=False):
    loc = pg.locator(selector).first
    loc.wait_for(state="visible", timeout=20000)
    hover_click(pg, cam, loc, 300)
    settle(pg, hold)
    if clear:
        pg.keyboard.press("Escape")
        settle(pg, 1200)


def open_controls(pg, cam):
    nav(pg, cam, "map", 700)
    det = pg.locator("#controls")
    if det.count() and not det.evaluate("d => d.open"):
        hover_click(pg, cam, "#controls summary", 220)
        settle(pg, 700)


def send_report(pg, cam, text=REPORT):
    open_controls(pg, cam)
    ta = pg.locator("#rt")
    if not ta.count():
        return
    hover_click(pg, cam, "#rt", 200)
    pg.keyboard.type(text, delay=14)
    settle(pg, 500)
    hover_click(pg, cam, "#addrep")
    settle(pg, 1800)


def conflict(pg, cam, road="R5"):
    open_controls(pg, cam)
    sel = pg.locator("#roadsel")
    if sel.count():
        sel.select_option(road)
    settle(pg, 400)
    hover_click(pg, cam, "#conf")
    settle(pg, 2200)


# ------------------------------------------------------------------ clips
def clip_01(pg, cam):
    pg.goto(BASE, wait_until="load")
    pg.wait_for_selector("#intro:visible", timeout=30000)
    settle(pg, 3600)
    cam.to(pg, W * 0.74, H * 0.42, 34, 0.022)
    settle(pg, 900)
    pg.locator("#introgo").hover()
    settle(pg, 1200)
    pg.locator("#introskip").hover()
    settle(pg, 1200)
    hover_click(pg, cam, "#introskip", 300)
    settle(pg, 3200)
    cam.to(pg, W * 0.44, H * 0.62, 28, 0.02)
    settle(pg, 2200)


def clip_02(pg, cam):
    boot(pg, cam)
    settle(pg, 1800)
    cam.to(pg, W * 0.5, H * 0.35, 26, 0.018)
    settle(pg, 1400)
    step(pg, cam)
    nav(pg, cam, "overview", 900)
    settle(pg, 1800)
    cam.to(pg, W * 0.42, H * 0.70, 24, 0.018)
    settle(pg, 2000)
    pg.locator("#ov-next").hover()
    settle(pg, 1600)
    cam.to(pg, W * 0.62, H * 0.32, 24, 0.018)
    settle(pg, 1400)
    hover_click(pg, cam, "#ov-map2")
    settle(pg, 2200)


def clip_03(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    nav(pg, cam, "map", 1400)
    hover_click(pg, cam, "#tlplay")
    settle(pg, 4200)
    map_zoom(pg, cam, 3, True)
    settle(pg, 1200)
    map_pan(pg, cam, 260, 90)
    settle(pg, 1200)
    map_zoom(pg, cam, 2, True)
    settle(pg, 1800)
    map_zoom(pg, cam, 4, False)
    settle(pg, 1400)
    hover_click(pg, cam, "#zreset")
    settle(pg, 3200)


def clip_04(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    nav(pg, cam, "map", 1600)
    hover_click(pg, cam, "#tlplay")
    settle(pg, 2600)
    step(pg, cam)
    settle(pg, 2200)
    open_controls(pg, cam)
    sel = pg.locator("#shsel")
    if sel.count():
        sel.select_option("S3")
    num = pg.locator("#shn")
    if num.count():
        num.fill("0")
    settle(pg, 400)
    hover_click(pg, cam, "#shgo")
    settle(pg, 2200)
    step(pg, cam)
    settle(pg, 2600)
    cam.to(pg, W * 0.5, H * 0.45, 26, 0.018)
    settle(pg, 2200)


def clip_05(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    nav(pg, cam, "map", 1400)
    focus_map(pg, cam, '#map [data-ent="road:R5"]', 3200)
    focus_map(pg, cam, '#map [data-ent="shelter:S1"]', 3200)
    focus_map(pg, cam, '#g4 .unit[data-team="T2"] text', 3200)
    focus_map(pg, cam, '#map [data-ent="zone:Z5"]', 3200)
    pg.keyboard.press("Escape")
    settle(pg, 2200)


def clip_06(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    nav(pg, cam, "network", 1600)
    settle(pg, 1200)
    pg.evaluate("() => { if (typeof openNet === 'function') openNet(); }")
    pg.wait_for_selector("#netmodal:not([hidden])", timeout=15000)
    settle(pg, 2400)
    cam.to(pg, W * 0.50, H * 0.48, 26, 0.014)
    settle(pg, 1800)
    cam.to(pg, W * 0.28, H * 0.34, 26, 0.014)
    settle(pg, 2400)
    cam.to(pg, W * 0.70, H * 0.37, 26, 0.014)
    settle(pg, 2400)
    cam.to(pg, W * 0.44, H * 0.62, 26, 0.014)
    settle(pg, 2800)
    pg.evaluate("() => { const m = document.querySelector('#netmodal'); if (m) m.hidden = true; }")
    settle(pg, 2400)


def clip_07(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    nav(pg, cam, "network", 1500)
    hover_click(pg, cam, "#netexpand")
    settle(pg, 2200)
    S = state(pg)
    decs = S["plan"]["decisions"]
    rep = S["reports"][0]["id"]
    subj = decs[0]["deps"][0]["subject"]
    ents = [f"rep:{rep}", subj, f"dec:{decs[0]['id']}", f"dec:{decs[len(decs) // 2]['id']}", f"team:{decs[0]['team']}"]
    for ent in ents:
        loc = pg.locator(f'#netbody .nn[data-ent="{ent}"]').first
        if not loc.count():
            continue
        hover_click(pg, cam, loc, 320)
        settle(pg, 3400)
    close = pg.locator("#netclose")
    if close.count():
        hover_click(pg, cam, close)
        settle(pg, 1200)
    pg.keyboard.press("Escape")
    settle(pg, 2400)


def clip_08(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    nav(pg, cam, "network", 1600)
    settle(pg, 2400)
    step(pg, cam)
    settle(pg, 2200)
    det = pg.locator("#network-changes")
    if det.count() and not det.evaluate("d => d.open"):
        hover_click(pg, cam, "#network-changes summary", 240)
        settle(pg, 2000)
    loc = pg.locator("#network-body .nn.n-dec").first
    if loc.count():
        hover_click(pg, cam, loc, 320)
        settle(pg, 3200)
        pg.keyboard.press("Escape")
        settle(pg, 1600)
    cam.to(pg, W * 0.55, H * 0.42, 24, 0.016)
    settle(pg, 2200)


def clip_09(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    nav(pg, cam, "plans", 1400)
    settle(pg, 2400)
    pg.mouse.wheel(0, 420)
    settle(pg, 1500)
    accept_draft(pg, cam)
    nav(pg, cam, "plans", 900)
    settle(pg, 3400)
    hover_click(pg, cam, '#tabs [data-tab="plan"]')
    settle(pg, 2200)
    loc = pg.locator("#tabbody .mis").first
    if loc.count():
        hover_click(pg, cam, loc, 300)
        settle(pg, 2800)
    pg.mouse.wheel(0, 520)
    settle(pg, 1800)


def clip_10(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    nav(pg, cam, "plans", 1200)
    hover_click(pg, cam, '#tabs [data-tab="verify"]')
    settle(pg, 3000)
    cam.to(pg, W * 0.76, H * 0.55, 24, 0.016)
    settle(pg, 900)
    det = pg.locator("#approve .apchecks summary")
    if det.count():
        hover_click(pg, cam, det)
        settle(pg, 3200)
    cam.to(pg, W * 0.78, H * 0.62, 22, 0.016)
    settle(pg, 2200)


def clip_11(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    accept_draft(pg, cam)
    nav(pg, cam, "plans", 1000)
    settle(pg, 2200)
    approve(pg, cam)
    settle(pg, 3600)
    nav(pg, cam, "map", 1200)
    settle(pg, 4200)


def clip_12(pg, cam):
    boot(pg, cam)
    nav(pg, cam, "intel", 1000)
    before = len(state(pg)["reports"])
    send_report(pg, cam)
    try:
        pg.wait_for_function("(n) => window.LIFELINE_TEST.state().reports.length > n", arg=before, timeout=90000)
    except Exception:
        pass
    nav(pg, cam, "intel", 1400)
    settle(pg, 3200)
    loc = pg.locator("#feed .rep").first
    if loc.count():
        hover_click(pg, cam, loc, 300)
        settle(pg, 3800)
        pg.keyboard.press("Escape")
        settle(pg, 900)
    nav(pg, cam, "overview", 1000)
    settle(pg, 1800)
    gem = pg.locator("#gembr")
    if gem.count() and gem.is_enabled():
        hover_click(pg, cam, "#gembr")
        try:
            pg.wait_for_function("() => window.LIFELINE_TEST.state().brief.mode !== 'template'", timeout=90000)
        except Exception:
            pass
        settle(pg, 4500)
    cam.to(pg, W * 0.76, H * 0.58, 24, 0.016)
    settle(pg, 2600)


def clip_13(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    conflict(pg, cam, "R5")
    nav(pg, cam, "intel", 1200)
    settle(pg, 3000)
    nav(pg, cam, "network", 1200)
    settle(pg, 2400)
    loc = pg.locator("#network-body .nn.n-key").first
    if loc.count():
        hover_click(pg, cam, loc, 320)
        settle(pg, 3200)
    settle(pg, 2200)


def clip_14(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    nav(pg, cam, "agents", 1400)
    settle(pg, 2600)
    for name in ("Collector", "Critic", "Planner"):
        loc = pg.locator(f'#agents-rail [data-agent="{name}"]')
        if loc.count():
            hover_click(pg, cam, loc, 260)
            settle(pg, 2200)
            pg.keyboard.press("Escape")
            settle(pg, 700)
    cam.to(pg, W * 0.64, H * 0.58, 24, 0.016)
    settle(pg, 2200)


def clip_15(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    step(pg, cam)
    accept_draft(pg, cam)
    approve(pg, cam)
    nav(pg, cam, "audit", 1400)
    settle(pg, 2800)
    pg.mouse.wheel(0, 480)
    settle(pg, 1800)
    ver = pg.locator("#verifyledger")
    if ver.count():
        hover_click(pg, cam, ver)
        settle(pg, 2400)
    hist = pg.locator('#timeline [data-mode="hist"]')
    if hist.count():
        hover_click(pg, cam, hist)
        settle(pg, 1400)
        sl = pg.locator("#tl")
        if sl.count():
            sl.fill("40")
            settle(pg, 1800)
    settle(pg, 2600)
    live = pg.locator("#audit-live")
    if live.count():
        hover_click(pg, cam, live)
        settle(pg, 2000)


def clip_16(pg, cam):
    page = ROOT / "reports" / "benchmark_view.html"
    pg.goto(page.as_uri(), wait_until="load")
    settle(pg, 3400)
    cam.to(pg, W * 0.5, H * 0.34, 28, 0.016)
    settle(pg, 1600)
    for _ in range(2):
        pg.mouse.wheel(0, 520)
        settle(pg, 1400)
    pg.mouse.wheel(0, -520)
    settle(pg, 1600)
    cam.to(pg, W * 0.42, H * 0.62, 22, 0.016)
    settle(pg, 2400)


def clip_17(pg, cam):
    svg = ROOT / "docs" / "architecture.svg"
    pg.goto(svg.as_uri(), wait_until="load")
    settle(pg, 3000)
    cam.to(pg, W * 0.5, H * 0.5, 30, 0.016)
    settle(pg, 1600)
    for _ in range(2):
        pg.mouse.wheel(0, 480)
        settle(pg, 1100)
    pg.mouse.wheel(0, -700)
    settle(pg, 1600)
    settle(pg, 2400)


def clip_18(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    nav(pg, cam, "overview", 900)
    for w, h in ((1920, 1080), (1366, 768), (1024, 768), (768, 1024), (390, 844)):
        pg.set_viewport_size({"width": w, "height": h})
        settle(pg, 1900)
    pg.set_viewport_size({"width": 1920, "height": 1080})
    settle(pg, 1500)


def clip_19(pg, cam):
    pg.goto(BASE, wait_until="load")
    pg.wait_for_selector("#intro:visible", timeout=30000)
    settle(pg, 1800)
    hover_click(pg, cam, "#introskip")
    settle(pg, 1600)
    step(pg, cam)
    nav(pg, cam, "map", 1300)
    settle(pg, 2000)
    step(pg, cam)
    settle(pg, 1800)
    nav(pg, cam, "intel", 1200)
    settle(pg, 2200)
    nav(pg, cam, "network", 1200)
    settle(pg, 1800)
    for sel in ("#network-body .nn.n-rep", "#network-body .nn.n-key", "#network-body .nn.n-dec"):
        loc = pg.locator(sel).first
        if loc.count():
            hover_click(pg, cam, loc, 260)
            settle(pg, 2000)
            pg.keyboard.press("Escape")
            settle(pg, 600)
    nav(pg, cam, "plans", 1200)
    settle(pg, 1800)
    accept_draft(pg, cam)
    hover_click(pg, cam, '#tabs [data-tab="verify"]')
    settle(pg, 1800)
    approve(pg, cam)
    settle(pg, 2600)
    nav(pg, cam, "map", 1000)
    settle(pg, 3200)
    nav(pg, cam, "agents", 1200)
    settle(pg, 2200)
    nav(pg, cam, "audit", 1200)
    settle(pg, 2000)
    hist = pg.locator('#timeline [data-mode="hist"]')
    if hist.count():
        hover_click(pg, cam, hist)
        settle(pg, 1200)
        sl = pg.locator("#tl")
        if sl.count():
            sl.fill("30")
            settle(pg, 2200)
    settle(pg, 2400)


def clip_20(pg, cam):
    boot(pg, cam)
    step(pg, cam)
    nav(pg, cam, "map", 1200)
    hover_click(pg, cam, "#tlplay")
    settle(pg, 3200)
    map_zoom(pg, cam, 2, True)
    settle(pg, 1200)
    map_zoom(pg, cam, 3, False)
    settle(pg, 2000)
    hover_click(pg, cam, "#zreset")
    settle(pg, 2600)
    cam.to(pg, W * 0.5, H * 0.30, 30, 0.02)
    settle(pg, 3000)
    nav(pg, cam, "overview", 1400)
    settle(pg, 3000)


CLIPS = {
    "01": ("01_Landing", clip_01, "P0"),
    "02": ("02_Command_Center", clip_02, "P1"),
    "03": ("03_Living_Digital_Twin", clip_03, "P0"),
    "04": ("04_Crisis_Evolution", clip_04, "P0"),
    "05": ("05_Intelligent_Focus", clip_05, "P0"),
    "06": ("06_Decision_Network", clip_06, "P0"),
    "07": ("07_Decision_Network_Interaction", clip_07, "P0"),
    "08": ("08_Cascading_Impact", clip_08, "P0"),
    "09": ("09_Adaptive_Replanning", clip_09, "P0"),
    "10": ("10_Independent_Verification", clip_10, "P0"),
    "11": ("11_Human_Approval", clip_11, "P0"),
    "12": ("12_Live_Gemini_Intelligence", clip_12, "P0"),
    "13": ("13_Conflicting_Evidence", clip_13, "P1"),
    "14": ("14_AI_Agents", clip_14, "P1"),
    "15": ("15_Audit_History", clip_15, "P0"),
    "16": ("16_Benchmark_Results", clip_16, "P0"),
    "17": ("17_System_Architecture", clip_17, "P1"),
    "18": ("18_Responsive_Experience", clip_18, "P1"),
    "19": ("19_Complete_User_Journey", clip_19, "P1"),
    "20": ("20_Cinematic_Closing", clip_20, "P1"),
}
ORDER = list(CLIPS)


def make_benchmark_view():
    md = (ROOT / "reports" / "benchmark.md").read_text(encoding="utf-8")
    body = html.escape(md)
    page = f"""<!doctype html><meta charset="utf-8"><title>LIFELINE benchmark</title>
<style>
html,body{{margin:0;background:#0b1522;color:#e8f1fb;font:20px/1.55 'Segoe UI',system-ui,sans-serif}}
.wrap{{max-width:1280px;margin:0 auto;padding:48px 56px}}
h1{{font-size:38px;margin:0 0 6px;letter-spacing:.3px}}
.sub{{color:#8ea7bf;margin:0 0 26px;font-size:17px}}
pre{{white-space:pre-wrap;background:#0d1d30;border:1px solid #223c58;border-radius:14px;padding:30px 34px;font:18px/1.6 Consolas,monospace;color:#dbe8f7;box-shadow:0 18px 50px rgba(0,0,0,.35)}}
b{{color:#43e5ca}}
</style>
<div class="wrap"><h1>Verified benchmark results</h1>
<p class="sub">Synthetic flood trials. Generated from <code>reports/benchmark.md</code>; no results were edited for recording.</p>
<pre>{body}</pre></div>"""
    (ROOT / "reports" / "benchmark_view.html").write_text(page, encoding="utf-8")


def probe(path):
    try:
        out = subprocess.run(
            [FFPROBE, "-v", "error", "-show_entries",
             "format=duration,size:stream=width,height,avg_frame_rate,codec_type",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=60,
        )
        return json.loads(out.stdout or "{}")
    except Exception as e:
        return {"error": str(e)}


def convert(webm, mp4):
    cmd = [
        FFMPEG, "-y", "-i", str(webm), "-an",
        "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    return r.returncode == 0, (r.stderr or "")[-500:]


def record(p, browser, key):
    name, fn, _ = CLIPS[key]
    tmp = RAW / f"_tmp_{key}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    ctx = browser.new_context(
        viewport={"width": W, "height": H},
        record_video_dir=str(tmp),
        record_video_size={"width": W, "height": H},
        device_scale_factor=1,
    )
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    cam = Cam()
    t0 = time.time()
    ok, err = True, ""
    try:
        fn(pg, cam)
        settle(pg, 1800)
    except Exception as e:
        ok, err = False, repr(e)
        try:
            settle(pg, 800)
        except Exception:
            pass
    video = pg.video
    try:
        ctx.close()
    except Exception:
        pass
    webm = None
    try:
        webm = Path(video.path())
    except Exception as e:
        err = err or f"video path: {e}"
    raw = RAW / f"{name}.webm"
    if webm and webm.exists() and webm.stat().st_size > 0:
        if raw.exists():
            raw.unlink()
        shutil.move(str(webm), str(raw))
    shutil.rmtree(tmp, ignore_errors=True)
    result = {"clip": key, "name": name, "ok": ok, "error": err, "seconds": round(time.time() - t0, 1), "page_errors": errors[:4]}
    if ok and raw.exists():
        mp4 = OUT / f"{name}.mp4"
        done, log = convert(raw, mp4)
        result["mp4"] = done
        result["mp4_path"] = str(mp4) if done else ""
        result["convert_log"] = "" if done else log
        result["raw_bytes"] = raw.stat().st_size
        if done:
            result["probe"] = probe(mp4)
    print(json.dumps(result, ensure_ascii=True), flush=True)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        for k in ORDER:
            print(k, CLIPS[k][0], CLIPS[k][2])
        return 0
    keys = ORDER
    if args.only:
        if args.only.lower() == "p0":
            keys = [k for k in ORDER if CLIPS[k][2] == "P0"]
        elif args.only.lower() == "p1":
            keys = [k for k in ORDER if CLIPS[k][2] == "P1"]
        else:
            keys = [k.strip() for k in args.only.split(",") if k.strip() in CLIPS]
    make_benchmark_view()
    from playwright.sync_api import sync_playwright

    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--hide-scrollbars", "--force-device-scale-factor=1"])
        for k in keys:
            try:
                results.append(record(p, browser, k))
            except Exception as e:
                results.append({"clip": k, "name": CLIPS[k][0], "ok": False, "error": repr(e)})
                print(json.dumps(results[-1], ensure_ascii=True), flush=True)
            (OUT / "recording_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
        try:
            browser.close()
        except Exception:
            pass
    good = sum(1 for r in results if r.get("ok") and r.get("mp4"))
    print(f"DONE {good}/{len(results)} clips with MP4", flush=True)
    sys.stdout.flush()
    os._exit(0 if good else 1)


if __name__ == "__main__":
    sys.exit(main())



