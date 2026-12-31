# Run with: BU_NAME=ctxcon browser-harness < video/captions.py   (from the repo root, after build.py prep)
import base64, json, os, time, urllib.parse
from pathlib import Path
ROOT = Path(os.environ.get("DEJAFIX_ROOT", ".")).resolve()
B = ROOT / "video/build"; F = B / "frames"; F.mkdir(exist_ok=True)
lines = json.loads((B / "lines.json").read_text())
new_tab("about:blank")
for i, l in enumerate(lines):
    img = f"file://{B}/raw/{l['raw']}.png"
    goto_url(f"file://{ROOT}/video/caption.html?img={urllib.parse.quote(img)}&t={urllib.parse.quote(l['text'])}")
    wait_for_load()
    cdp("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
    time.sleep(0.6)
    (F / f"{i:03d}.png").write_bytes(base64.b64decode(cdp("Page.captureScreenshot", format="png")["data"]))
print("frames", len(lines))
