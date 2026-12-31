# Run with: BU_NAME=ctxcon browser-harness < video/capture.py   (from the repo root; needs docs/index.html built)
# Captures the raw frames (slides, report sections, Meko portal) into video/build/raw/.
import base64, json, os, time
from pathlib import Path
ROOT = Path(os.environ.get("DEJAFIX_ROOT", ".")).resolve()
RAW = ROOT / "video/build/raw"; RAW.mkdir(parents=True, exist_ok=True)
R = json.loads((ROOT / "video/build/results.json").read_text())
def vp():
    cdp("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
def shot(name):
    time.sleep(0.8)
    d = cdp("Page.captureScreenshot", format="png")["data"]
    (RAW / f"{name}.png").write_bytes(base64.b64decode(d)); print("raw", name)
new_tab("about:blank"); vp()
for s in ["title", "problem", "team", "test", "close"]:
    goto_url(f"file://{ROOT}/video/slides.html?s={s}"); wait_for_load(); vp(); shot(f"slide-{s}")
goto_url(f"file://{ROOT}/docs/index.html"); wait_for_load(); vp(); time.sleep(1.5)
def at(sel, name, pre=""):
    js(pre + f"(()=>{{const e=document.querySelector('{sel}');const h=e.closest('.card,.tiles,.explorer')||e;let p=h.previousElementSibling;while(p&&p.tagName!=='H2'&&p.tagName!=='H1')p=p.previousElementSibling;window.scrollTo(0,(p||h).getBoundingClientRect().top+scrollY-30)}})()")
    shot(name)
js("window.scrollTo(0,0)"); shot("page-tiles")
at("#perTicket", "page-chart"); at("#tbl", "page-table"); at("#learn", "page-learn")
ex = R["example_index"]
js(f"document.querySelectorAll('.li')[{ex}].click()")
at("#modeSeg", "page-explorer")
print("done")
