import subprocess, sys, os, json, time
D  = r"C:\Videos\FaktaUnik\2026-11-24_inti-gedung"
cw = r"C:\Videos\FaktaUnik\skills\clipwize\scripts\clipwize.py"
log = open(os.path.join(D, "publish.log"), "a", encoding="utf-8")
def w(m): log.write("%s %s\n" % (time.strftime("%H:%M:%S"), m)); log.flush()
def run(args, timeout=900):
    p = subprocess.run([sys.executable, cw] + args, capture_output=True, text=True, timeout=timeout, cwd=D)
    w("CMD %s -> rc=%d" % (" ".join(args[:3]), p.returncode)); w("OUT " + (p.stdout or "").strip()[-1500:])
    if p.stderr: w("ERR " + p.stderr.strip()[-600:])
    return p
imp = os.path.join(D, "import_log.txt")
clip = None
if os.path.exists(imp):
    clip = json.load(open(imp)).get("clip_id"); w("import sudah ada clip=%s" % clip)
else:
    p = run(["import", os.path.join(D, "video.mp4"), "--meta", os.path.join(D, "metadata.json")], timeout=1800)
    for line in (p.stdout or "").splitlines():
        line=line.strip()
        if line.startswith("{"):
            try:
                j=json.loads(line)
                if j.get("clip_id"): clip=j["clip_id"]
            except Exception: pass
    if not clip: w("GAGAL import"); open(os.path.join(D,"pub_go.done"),"w").write("fail"); sys.exit(1)
    open(imp,"w").write(json.dumps({"clip_id": clip}))
w("CLIP_ID=%s" % clip)
m = json.load(open(os.path.join(D,"metadata.json"), encoding="utf-8"))
run(["raw","PATCH","/clips/%s"%clip,"--json",json.dumps({"default_language":m["default_language"],"localizations":m["localizations"]},ensure_ascii=False),"--yes"],timeout=300)
if not os.path.exists(os.path.join(D,"cover.done")):
    run(["raw","GET","/cover-templates"],timeout=120)
    body=json.dumps({"cover_template_id":13,"text":"TULANG PUNGGUNG GEDUNG","kicker":"CARA KERJA INTI GEDUNG","subline":"dinding inti, balok penghubung, lantai"})
    run(["raw","POST","/clips/%s/generate-cover"%clip,"--json",body,"--yes"],timeout=600)
    open(os.path.join(D,"cover.done"),"w").write("ok")
time.sleep(60)
if not os.path.exists(os.path.join(D,"publish_cmd.done")):
    open(os.path.join(D,"publish_cmd.done"),"w").write("started")
    try:
        run(["publish",str(clip),"--account","10","--expect-account","Ternyata Begini","--yes"],timeout=1800)
    except Exception as e:
        w("EXC publish %r -- status TIDAK diketahui, cek posts jangan publish ulang" % (e,))
run(["posts","--account","10","--per-page","5"],timeout=300)
open(os.path.join(D,"pub_go.done"),"w").write(str(clip))
log.close()
