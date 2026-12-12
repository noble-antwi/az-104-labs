# Renders a .drawio file to PNG with headless Edge and the diagrams.net viewer.
# Usage: python render_drawio.py <in.drawio> <out.png> <width> <height> [background]
import json, subprocess, sys, html, os
src, out, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
bg = sys.argv[5] if len(sys.argv) > 5 else "#060D1F"
xml = open(src, encoding="utf-8").read()
cfg = {"xml": xml, "toolbar": "", "nav": False, "lightbox": False, "border": 0, "resize": False, "zoom": 1}
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:{bg};width:{w}px;height:{h}px;overflow:hidden}}</style></head>
<body><div class="mxgraph" style="width:{w}px" data-mxgraph="{html.escape(json.dumps(cfg))}"></div>
<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>"""
hp = os.path.join(os.path.dirname(out), "_render.html")
open(hp, "w", encoding="utf-8").write(page)
if os.path.exists(out):
    os.remove(out)
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
subprocess.run([edge, "--headless=new", "--user-data-dir=" + os.path.join(os.path.dirname(out), "edgeprof2"), "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                "--force-device-scale-factor=2", "--virtual-time-budget=20000", f"--screenshot={out}",
                "file:///" + hp.replace("\\", "/")], check=True)
# headless Edge can return before the PNG lands: wait for it, then tidy up
import time, shutil
for _ in range(60):
    if os.path.exists(out) and os.path.getsize(out) > 0:
        break
    time.sleep(0.5)
time.sleep(1)
for _ in range(10):
    try:
        shutil.rmtree(os.path.join(os.path.dirname(out), "edgeprof2"), ignore_errors=False)
        os.remove(hp)
        break
    except FileNotFoundError:
        break
    except OSError:
        time.sleep(1)
print("rendered", out)
