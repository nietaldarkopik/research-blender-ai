import subprocess, sys, os
D = r"C:\Videos\FaktaUnik\2026-11-24_inti-gedung"
cw = r"C:\Videos\FaktaUnik\skills\clipwize\scripts\clipwize.py"
log = open(os.path.join(D, "tts.log"), "w", encoding="utf-8")
for i in range(1, 12):
    sid = "SHOT_%03d" % i
    tf = os.path.join(D, "audio", sid + ".txt")
    out = os.path.join(D, "audio", sid + ".mp3")
    if os.path.exists(out) and os.path.getsize(out) > 2000:
        log.write(sid + " skip\n"); log.flush(); continue
    try:
        p = subprocess.run([sys.executable, cw, "tts", tf, out], capture_output=True, text=True, timeout=180)
        log.write("%s rc=%d %s | %s\n" % (sid, p.returncode, (p.stdout or "").strip()[-200:], (p.stderr or "").strip()[-300:]))
    except Exception as e:
        log.write("%s EXC %r\n" % (sid, e))
    log.flush()
log.write("ALLDONE\n"); log.close()
