import os, sys, subprocess
BL=r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
D=r"C:\Videos\FaktaUnik\2026-11-19_rem-cakram-berlubang"
R=os.path.join(D,'render'); B=os.path.join(D,'blender')
a,b,wid=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
log=open(os.path.join(B,'worker%s.log'%wid),'a')
for attempt in range(5):
    for f in os.listdir(R):
        p=os.path.join(R,f)
        try:
            if f.startswith('f_') and os.path.getsize(p)==0: os.remove(p)
        except Exception: pass
    have=set(int(f[2:6]) for f in os.listdir(R) if f.startswith('f_') and f.endswith('.png'))
    miss=[i for i in range(a,b+1) if i not in have]
    log.write(f"attempt {attempt} miss {len(miss)}\n"); log.flush()
    if not miss: break
    i=0
    while i<len(miss):
        ch=miss[i:i+25]; i+=25
        s,e=ch[0],ch[-1]
        cmd=[BL,'-b',os.path.join(B,'project.blend'),'--python',os.path.join(B,'rset.py'),'-o',os.path.join(R,'f_####'),'-s',str(s),'-e',str(e),'-a']
        try:
            subprocess.run(cmd,timeout=60+8*(e-s+1),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000)
            log.write(f"ok {s}-{e}\n")
        except subprocess.TimeoutExpired:
            log.write(f"timeout {s}-{e}\n")
        log.flush()
open(os.path.join(B,'worker%s.done'%wid),'w').write('done')
