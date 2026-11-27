import json,subprocess,os
FPS=30;GAP=0.14;LEAD=0.03
N=json.load(open('narasi.json'))['shots']
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
os.makedirs('audio/trim',exist_ok=True)
t=0.0;out=[];parts=[]
for i,s in enumerate(N):
    src=s['audio_file'];dst='audio/trim/%s.wav'%s['id']
    af='silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,atempo=1.15'
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-af',af,'-ar','48000','-ac','1',dst],check=True)
    d=dur(dst); pad=LEAD if i==0 else 0
    seg=pad+d+(GAP if i<len(N)-1 else 0.6)
    st=t; en=t+seg
    sf=round(st*FPS); ef=round(en*FPS)
    out.append(dict(id=s['id'],audio=src,start=round(st,3),end=round(en,3),duration=round(seg,3),speech_start=round(st+pad,3),speech_dur=round(d,3),start_frame=sf,end_frame=ef))
    parts.append((dst,pad,seg-pad-d)); t=en
# concat
fl=[];inp=[]
for k,(p,a,b) in enumerate(parts):
    inp+=['-i',p]; fl.append(f'[{k}:a]adelay={int(a*1000)},apad=pad_dur={b:.3f}[s{k}]')
fl.append(''.join(f'[s{k}]' for k in range(len(parts)))+f'concat=n={len(parts)}:v=0:a=1[o]')
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fl),'-map','[o]','-ar','48000','audio/voice.wav'],check=True)
T=dict(shots=out,total_duration=round(t,3),total_frames=out[-1]['end_frame'],fps=FPS)
json.dump(T,open('timeline.json','w'),indent=1)
print(T['total_duration'],T['total_frames'],dur('audio/voice.wav'))
for o in out: print(o['id'],o['start'],o['duration'],o['start_frame'],o['end_frame'])
