# Performance (measured in the build sandbox; indicative only)
Software-rendered headless Chromium at 1920x1080 during mission playback with the full isometric city (no GPU). A real Windows 11 laptop with a GPU should be at least as smooth; this was NOT measured there.
| Measure | Value |
|---|---:|
| Frames per second during playback | 48.6 |
| JS heap | 10 MB |
| DOM nodes (whole page) | 2003 |
| SVG elements on the map | 1063 |
| Static city scene elements (built once) | 685 |
Why it is light: the city (about 685 elements) is generated once and never re-rendered; only roads, routes, pins and 4 team units update; units move by changing one `transform` per frame. **Lite** removes shadows, trees and details (tested: fewer scene elements); **Reduce motion** stops all animation (tested). Server: stdlib only, in-memory sessions, engine step about 1-3 ms (see benchmark).
