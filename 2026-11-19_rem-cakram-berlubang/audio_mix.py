import json, numpy as np, wave, subprocess, re, math
SR=48000; TL=json.load(open('timeline.json')); D=TL['total_duration']; N=int(D*SR)+SR
SH=TL['shots']; t=np.arange(N)/SR; fps=30
A=lambda n:SH[n-1]['start_frame']/fps
def wr(p,x):
    x=np.clip(x,-1,1); y=(x*32767).astype('<i2')
    if y.ndim==1: y=np.stack([y,y],1)
    w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
rng=np.random.default_rng(5)
# BGM: ambient drone pad only (no piano/melody/arpeggio), slow swell
mus=0.08*(np.sin(2*np.pi*55*t)+0.7*np.sin(2*np.pi*82.4*t)+0.4*np.sin(2*np.pi*110.3*t))*(0.65+0.35*np.sin(2*np.pi*t/9))
nz=np.convolve(rng.standard_normal(N),np.ones(400)/400,'same')*0.4; mus+=nz*(0.5+0.5*np.sin(2*np.pi*t/13))
mus*=np.minimum(1,t/0.2); mus*=np.clip((D+0.4-t)/1.2,0,1)
wr('audio/music.wav',mus*0.6)
sfx=np.zeros(N)
def add(at,x,g=1.0):
    i=int(at*SR); j=min(N,i+len(x)); sfx[i:j]+=g*x[:j-i]
def whoosh(L=0.35):
    n=rng.standard_normal(int(L*SR)); tt=np.arange(len(n))/SR; return np.convolve(n,np.ones(30)/30,'same')*np.sin(np.pi*tt/L)**2*1.5
def hit():
    L=int(0.5*SR); tt=np.arange(L)/SR; return np.exp(-tt*8)*np.sin(2*np.pi*(50+80*np.exp(-tt*20))*tt)*1.2
def pop():
    L=int(0.08*SR); tt=np.arange(L)/SR; return np.exp(-tt*50)*np.sin(2*np.pi*(600+9000*tt)*tt)*0.6
def grind(L=1.2):
    n=rng.standard_normal(int(L*SR)); tt=np.arange(len(n))/SR
    sq=0.25*np.sin(2*np.pi*(2400+200*np.sin(2*np.pi*6*tt))*tt)
    return (np.convolve(n,np.ones(6)/6,'same')*0.5+sq)*np.exp(-tt*2.2)*np.minimum(1,tt/0.02)
def pssh(L=0.6):
    n=rng.standard_normal(int(L*SR)); tt=np.arange(len(n))/SR; return np.diff(n,prepend=0)*0.3*np.exp(-tt*5)
def clunk():
    L=int(0.25*SR); tt=np.arange(L)/SR; return np.exp(-tt*25)*(np.sin(2*np.pi*180*tt)+0.5*np.sin(2*np.pi*420*tt))
for s in SH[1:]: add(max(0,s['start']-0.12),whoosh(),0.5)
add(0.0,hit(),0.8)
for f in (SH[0]['start_frame']+14,SH[2]['start_frame']+97,SH[10]['start_frame']+72): add(f/fps,hit(),0.6); add(f/fps,grind(),0.7)
add(SH[6]['start_frame']/fps+0.15,grind(2.5),0.35)
add(A(3)+25/fps,clunk(),0.8); add(A(3)+55/fps,clunk(),0.9)
add(A(4)+16/fps,clunk(),0.5)
add(A(5)+30/fps,pssh(),0.9); add(A(5)+82/fps,clunk(),0.8)
add(A(6)+30/fps,hit(),0.9)
for sh,fr in ((2,50),(3,16),(3,70),(4,20),(5,5),(5,30),(5,60),(5,80),(6,5),(7,8),(7,40),(8,30),(8,60),(8,75),(9,25),(9,60),(10,50),(10,80),(11,8),(11,75)):
    add(A(sh)+fr/fps,pop(),0.7)
for k in range(36): add(A(10)+(6+int(k*1.3))/fps,pop()[:int(0.04*SR)],0.35)
# heat hiss shots 7-8
a=A(7); b=A(9); i,j=int(a*SR),int(b*SR); h=np.convolve(rng.standard_normal(j-i),np.ones(5)/5,'same')*0.06*np.minimum(1,np.arange(j-i)/SR/1.5); sfx[i:j]+=h
# gas escape fizz shot 10
a=A(10)+55/fps; i=int(a*SR); L=int(2.5*SR); add(a,np.diff(rng.standard_normal(L),prepend=0)*0.12*np.sin(np.pi*np.arange(L)/L),1.0)
wr('audio/sfx.wav',sfx*0.7)
FF='ffmpeg'
def lufs(p):
    r=subprocess.run([FF,'-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,errors='replace')
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r.stderr)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS',r.stderr)[-1])
v,m,s='audio/voice.wav','audio/music.wav','audio/sfx.wav'
Iv,Pv=lufs(v); Im,Pm=lufs(m); Is,Ps=lufs(s)
gm=Iv-22.0-Im; gs=Iv-6.0-Is; gs=min(gs,(Pv+20*math.log10(0.7))-Ps)
subprocess.run([FF,'-y','-v','error','-i',v,'-i',m,'-i',s,'-filter_complex',f'[0:a]aformat=channel_layouts=stereo[a0];[1:a]volume={gm:.2f}dB[a1];[2:a]volume={gs:.2f}dB[a2];[a0][a1][a2]amix=inputs=3:normalize=0:duration=longest,atrim=0:{D:.3f}[o]','-map','[o]','-ar','48000','audio/mix_pre.wav'],check=True)
Ip,_=lufs('audio/mix_pre.wav'); g=-14.0-Ip
subprocess.run([FF,'-y','-v','error','-i','audio/mix_pre.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.89:level=false','-ar','48000','audio/mix.wav'],check=True)
print('voice',Iv,'music gain',gm,'(-22 dB)','sfx gain',gs,'final',lufs('audio/mix.wav'))
