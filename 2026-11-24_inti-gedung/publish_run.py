import subprocess, sys, os, json, time
D  = r"C:\Videos\FaktaUnik\2026-11-24_inti-gedung"
cw = r"C:\Videos\FaktaUnik\skills\clipwize\scripts\clipwize.py"
log = open(os.path.join(D, "publish.log"), "w", encoding="utf-8")
def w(m):
    log.write("%s %s\n" % (time.strftime("%H:%M:%S"), m)); log.flush()
def run(args, timeout=900):
    p = subprocess.run([sys.executable, cw] + args, capture_output=True, text=True, timeout=timeout, cwd=D)
    w("CMD %s -> rc=%d" % (" ".join(args[:3]), p.returncode))
    w("OUT " + (p.stdout or "").strip()[-1200:])
    if p.stderr: w("ERR " + p.stderr.strip()[-600:])
    return p
# 1) import
p = run(["import", os.path.join(D, "video.mp4"), "--meta", os.path.join(D, "metadata.json")], timeout=1800)
clip = None
for line in (p.stdout or "").splitlines():
    line = line.strip()
    if line.startswith("{"):
        try:
            j = json.loads(line)
            if j.get("clip_id"): clip = j["clip_id"]
        except Exception: pass
if not clip:
    w("GAGAL: clip_id tidak ditemukan"); open(os.path.join(D,"publish.done"),"w").write("fail"); log.close(); sys.exit(1)
w("CLIP_ID=%d" % clip)
open(os.path.join(D, "import_log.txt"), "w").write(json.dumps({"clip_id": clip}))
# 2) language + localizations
run(["clip-lang", str(clip), "--meta", os.path.join(D, "metadata.json")], timeout=300)
# 3) cover ClipWize template 13 (dibuat 1x)
body = json.dumps({"cover_template_id": 13,
                   "text": "TULANG PUNGGUNG GEDUNG",
                   "kicker": "CARA KERJA INTI GEDUNG",
                   "subline": "dinding inti, balok penghubung, lantai"})
run(["raw", "POST", "/clips/%d/generate-cover" % clip, "--json", body, "--yes"], timeout=600)
open(os.path.join(D, "cover.done"), "w").write("ok")
w("COVER OK — siap publish, menunggu perintah terpisah")
open(os.path.join(D, "publish.done"), "w").write(str(clip))
log.close()
