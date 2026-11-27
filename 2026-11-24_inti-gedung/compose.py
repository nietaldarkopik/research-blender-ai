import json, subprocess, os, shutil
D0=r'C:\Videos\FaktaUnik\2026-11-24_inti-gedung'; os.chdir(D0)
FF=shutil.which('ffmpeg') or 'ffmpeg'
TL=json.load(open('timeline.json')); CAPS=json.load(open('overlay/captions.json'))
D=TL['total_duration']; hookend=TL['shots'][0]['end']; SF=[s['start_frame'] for s in TL['shots']]
d1=(SF[0]+15)/30; d6=(SF[5]+int(0.3*(SF[6]-SF[5])))/30; d11=(SF[10]+int(0.4*(TL['total_frames']-SF[10])))/30
ovs=[('hook2.png',0.0,hookend)]+[(c,a,b) for c,a,b in CAPS]
cmd=[FF,'-y','-v','error','-framerate','30','-i','render/f_%04d.png']
for p,a,b in ovs: cmd+=['-loop','1','-framerate','30','-t',f'{D:.3f}','-i','overlay/'+p]
cmd+=['-i','audio/mix.wav']
Z=f"1+0.05*lt(t,{d1:.3f})*t/{d1:.3f}+0.10*gte(t,{d1:.3f})*exp(-9*(t-{d1:.3f}))+0.08*gte(t,{d6:.3f})*exp(-9*(t-{d6:.3f}))+0.08*gte(t,{d11:.3f})*exp(-9*(t-{d11:.3f}))"
fl=f"eq=brightness='0.4*(between(t,{d1:.3f},{d1+0.1:.3f})+between(t,{d6:.3f},{d6+0.1:.3f})+between(t,{d11:.3f},{d11+0.1:.3f}))':eval=frame"
fc=[f"[0:v]scale=w='trunc(1080*({Z})/2)*2':h='trunc(1920*({Z})/2)*2':eval=frame:flags=lanczos,crop=1080:1920,{fl},format=yuv420p[v0]"]
for i,(p,a,b) in enumerate(ovs):
    fc.append(f"[v{i}][{i+1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':format=auto[v{i+1}]")
fc.append(f'[v{len(ovs)}]format=yuv420p[vout]')
cmd+=['-filter_complex',';'.join(fc),'-map','[vout]','-map',f'{len(ovs)+1}:a','-c:v','libx264','-preset','medium','-crf','19','-r','30','-g','30','-c:a','aac','-b:a','192k','-ar','48000','-t',f'{D:.3f}','-movflags','+faststart','video.mp4']
r=subprocess.run(cmd,capture_output=True,text=True,creationflags=0x08000000)
open('compose.log','w').write(r.stderr+'\nRC=%d'%r.returncode)
