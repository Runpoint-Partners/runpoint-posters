"""render.py sheet out.jpg | render.py all : stills (print and screen) and seamless loops into out/.  uv run --with playwright==1.66.1 python render.py ..."""
import sys, base64, subprocess, functools, http.server, threading, pathlib
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).parent
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(here)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/posters.html"
NAMES = {"rewire": "Rewire", "track": "Lap", "nest": "Within", "field": "Field", "marble": "Marble Run", "town": "Town"}
STILL = {"rewire": 0, "track": 0, "nest": .08, "field": .3, "marble": 0, "town": 0}
def page(pw, p):
    b = pw.chromium.launch(channel="chrome"); g = b.new_page()
    for tries in range(4): # Chrome sometimes drops a font request when several start at once
        g.goto(f"{URL}?p={p}")
        if g.evaluate("ready.then(()=>true,()=>false)"): return b, g
    raise SystemExit(f"{p}: fonts or pictures didn't load")
def one(p):
    with sync_playwright() as pw:
        b, g = page(pw, p); out = here / "out"
        ev = lambda f, *a: base64.b64decode(g.evaluate(f"([p,t,px])=>{f}(p,t,px)", [p, *a]))
        n = f"{NAMES[p]}, Runpoint"
        (out / f"{n}.jpg").write_bytes(ev("jpeg", STILL[p], 1350))
        (out / f"{n} 18x24 print.png").write_bytes(ev("png", STILL[p], 3504 if p in ("marble", "town") else 5400))
        secs = g.evaluate("p=>posters[p].secs", p)
        if secs:
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(out / f"{n}.mp4")], stdin=subprocess.PIPE)
            for k in range(secs * 30): ff.stdin.write(ev("jpeg", k / (secs * 30), 1080))
            ff.stdin.close(); ff.wait()
        b.close()
    return f"{n} {secs}s"
if sys.argv[1] == "sheet":
    with sync_playwright() as pw:
        tiles = []
        for p in NAMES:
            b, g = page(pw, p); f = f"/tmp/_{p}.jpg" if False else str(here / "out" / f"_{p}.jpg")
            pathlib.Path(f).write_bytes(base64.b64decode(g.evaluate("([p,t])=>jpeg(p,t,600)", [p, STILL[p]]))); tiles.append(f); b.close()
    ins = sum([["-i", t] for t in tiles], [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "".join(f"[{i}]pad=620:820:10:10:0x8b5a35[t{i}];" for i in range(6)) + "[t0][t1][t2]hstack=3[a];[t3][t4][t5]hstack=3[b];[a][b]vstack", "-frames:v", "1", sys.argv[2]])
    for t in tiles: pathlib.Path(t).unlink()
else:
    todo = sys.argv[2:] or list(NAMES)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, todo): print(r)
