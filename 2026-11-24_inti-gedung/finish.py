import os, sys, time, subprocess, glob
D = r"C:\Videos\FaktaUnik\2026-11-24_inti-gedung"
B = os.path.join(D, "blender"); R = os.path.join(D, "render")
log = open(os.path.join(D, "finish.log"), "w", encoding="utf-8")
def w(m):
    log.write("%s %s\n" % (time.strftime("%H:%M:%S"), m)); log.flush()
NF = 1404
t0 = time.time()
while time.time() - t0 < 4.5 * 3600:
    d1 = os.path.exists(os.path.join(B, "worker1.done"))
    d2 = os.path.exists(os.path.join(B, "worker2.done"))
    good = 0
    for f in os.listdir(R):
        if f.startswith("f_") and f.endswith(".png"):
            try:
                if os.path.getsize(os.path.join(R, f)) > 0: good += 1
            except Exception: pass
    if good >= NF or (d1 and d2):
        w("render stop: good=%d done=%s,%s" % (good, d1, d2)); break
    time.sleep(20)
good = sorted(int(f[2:6]) for f in os.listdir(R) if f.startswith("f_") and f.endswith(".png") and os.path.getsize(os.path.join(R, f)) > 0)
miss = [i for i in range(NF) if i not in set(good)]
w("frames ok=%d missing=%d %s" % (len(good), len(miss), miss[:20]))
if miss:
    w("ABORT: frame kurang"); log.close(); sys.exit(1)
w("compose start")
p = subprocess.run([sys.executable, os.path.join(D, "compose.py")], capture_output=True, text=True, cwd=D, creationflags=0x08000000)
w("compose rc=%d %s" % (p.returncode, (p.stderr or "")[-400:]))
v = os.path.join(D, "video.mp4")
w("video exists=%s bytes=%d" % (os.path.exists(v), os.path.getsize(v) if os.path.exists(v) else 0))
open(os.path.join(D, "finish.done"), "w").write("done")
log.close()
