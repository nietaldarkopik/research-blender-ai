import subprocess, sys, os, json
D = r"C:\Videos\FaktaUnik\2026-11-24_inti-gedung"
cw = r"C:\Videos\FaktaUnik\skills\clipwize\scripts\clipwize.py"
p = subprocess.run([sys.executable, cw, "post", "4897"], capture_output=True, text=True, timeout=200, cwd=D)
try:
    j = json.loads(p.stdout); d = j.get("data", j)
    out = {k: d.get(k) for k in ("id","status","post_url","thumbnail_status","thumbnail_error","published_at")}
except Exception as e:
    out = {"err": repr(e), "raw": (p.stdout or "")[-400:]}
open(os.path.join(D, "chk.json"), "w").write(json.dumps(out))
