import json, numpy as np, wave, subprocess, re, math
SR=48000; TL=json.load(open('timeline.json')); D=TL['total_duration']; N=int(D*SR)+SR
SH=TL['shots']; t=np.arange(N)/SR; fps=30
A=lambda n:SH[n-1]['start_frame']/fps
L_=lambda n:(SH[n-1]['end_frame']-SH[n-1]['start_frame'])/fps
def wr(p,x):
    x=np.clip(x,-1,1); y=(x*32767).astype('<i2')
    if y.ndim==1: y=np.stack([y,y],1)
    w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
rng=np.random.default_rng(7)
# BGM: low ambient drone pad only (no piano/melody/arpeggio)
mus=0.08*(np.sin(2*np.pi*49*t)+0.7*np.sin(2*np.pi*73.4*t)+0.4*np.sin(2*np.pi*98.1*t))*(0.65+0.35*np.sin(2*np.pi*t/10))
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
def click():
    L=int(0.06*SR); tt=np.arange(L)/SR; return np.exp(-tt*80)*(np.sin(2*np.pi*1800*tt)+0.6*np.sin(2*np.pi*3100*tt))
def zap(L=0.4):
    tt=np.arange(int(L*SR))/SR; return 0.4*np.sign(np.sin(2*np.pi*(220+600*tt)*tt))*np.exp(-tt*6)*np.minimum(1,tt/0.01)
def squeal(L=0.6):
    tt=np.arange(int(L*SR))/SR; return 0.25*np.sin(2*np.pi*(2600+300*np.sin(2*np.pi*9*tt))*tt)*np.exp(-tt*3)*np.minimum(1,tt/0.02)
def hum(a,b,fn,g):
    i,j=int(a*SR),int(b*SR); tt=np.arange(j-i)/SR; fr=np.array([fn(x) for x in tt]); ph=2*np.pi*np.cumsum(fr)/SR
    env=np.minimum(1,tt/0.15)*np.minimum(1,(tt[-1]-tt)/0.15)
    sfx[i:j]+=g*env*(np.sin(ph)+0.3*np.sin(2*ph)+0.1*rng.standard_normal(j-i))
def tick(a,b,rate,g):   # tyre/spoke ticking
    k=a
    while k<b: add(k,click(),g); k+=1/rate
def boing(L=0.5,f0=140):
    tt=np.arange(int(L*SR))/SR; return 0.5*np.sin(2*np.pi*(f0+60*np.sin(2*np.pi*7*tt))*tt)*np.exp(-tt*5)
def hiss(L=0.6,c=60):
    n=rng.standard_normal(int(L*SR)); n=n-np.convolve(n,np.ones(c)/c,'same'); tt=np.arange(len(n))/SR
    return 0.35*n*np.minimum(1,tt/0.05)*np.minimum(1,(L-tt)/0.1)
def thud(g=1.0):
    L=int(0.35*SR); tt=np.arange(L)/SR; return g*(np.exp(-tt*14)*np.sin(2*np.pi*(45+60*np.exp(-tt*25))*tt)+0.3*np.exp(-tt*40)*rng.standard_normal(L))
for s in SH[1:]: add(max(0,s['start']-0.12),whoosh(),0.5)
add(0.0,whoosh(0.25),0.4)
fp=1/fps
def F(n,x): return A(n)+x*L_(n)
add(A(1)+15*fp,thud(0.9),0.7)
add(A(2)+0.1,hiss(L_(2)-0.3,300),0.22); add(F(2,0.5),thud(0.6),0.5)
hum(A(3),A(3)+0.7*L_(3),lambda t:38+55*t,0.35); add(A(3)+0.1,thud(1.0),0.7)
for k in range(3): add(F(4,0.45)+k*5*fp,click(),0.9); add(F(4,0.45)+k*5*fp+0.03,thud(0.4),0.4)
add(F(4,0.4),hiss(0.5,12),0.2)
add(A(5)+0.05,pop(),0.9); add(F(5,0.35),click(),1.0); add(F(5,0.5),click(),1.0)
hum(A(6),A(6)+L_(6)-0.4,lambda t:32+8*math.sin(2*math.pi*5*t),0.55)
for k in range(8): add(A(6)+0.15+k*0.38,thud(0.5),0.35)
for k in range(3): add(F(6,0.3)+k*4*fp,click(),1.0); add(F(6,0.3)+k*4*fp,thud(0.6),0.5)
add(F(6,0.65),pop(),0.9)
add(A(7)+0.1,hiss(L_(7)*0.5,300),0.2); add(F(7,0.3),pop(),0.9); add(F(7,0.45),whoosh(0.4),0.5)
add(F(8,0.55),squeal(0.45),0.2); add(F(8,0.55),thud(0.8),0.6); add(F(8,0.7),thud(0.5),0.4)
add(A(9)+8*fp,whoosh(0.4),0.5); add(A(9)+30*fp,thud(0.7),0.6); add(A(9)+30*fp,pop(),0.7)
for fr in (0.02,0.35,0.68): add(F(10,fr),thud(1.0),0.8)
for fr in (0.25,0.58): 
    add(F(10,fr),hiss(0.5,10),0.25); tick(F(10,fr),F(10,fr)+0.35,16,0.5)
add(F(11,0.4),thud(0.8),0.7); add(F(11,0.4),pop(),0.5)
pops=[(1,14),(2,4),(2,35),(3,3),(3,40),(3,70),(4,3),(4,40),(5,3),(5,40),(6,2),(6,40),(6,85),(7,3),(7,34),(7,60),(8,3),(8,60),(9,2),(9,30),(10,3),(10,30),(11,4),(11,50)]
for sh,fr in pops: add(A(sh)+fr/fps,pop(),0.5)
wr('audio/sfx.wav',sfx*0.7)
FF='ffmpeg'
def lufs(p):
    r=subprocess.run([FF,'-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,errors='replace')
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r.stderr)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS',r.stderr)[-1])
v,m,s='audio/voice.wav','audio/music.wav','audio/sfx.wav'
Iv,Pv=lufs(v); Im,Pm=lufs(m); Is,Ps=lufs(s)
gm=Iv-22.0-Im; gs=Iv-12.0-Is; gs=min(gs,(Pv+20*math.log10(0.7))-Ps)
subprocess.run([FF,'-y','-v','error','-i',v,'-i',m,'-i',s,'-filter_complex',f'[0:a]aformat=channel_layouts=stereo[a0];[1:a]volume={gm:.2f}dB[a1];[2:a]volume={gs:.2f}dB[a2];[a0][a1][a2]amix=inputs=3:normalize=0:duration=longest,atrim=0:{D:.3f}[o]','-map','[o]','-ar','48000','audio/mix_pre.wav'],check=True)
Ip,_=lufs('audio/mix_pre.wav'); g=-14.0-Ip
subprocess.run([FF,'-y','-v','error','-i','audio/mix_pre.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.89:level=false','-ar','48000','audio/mix.wav'],check=True)
print('voice',Iv,'music gain',gm,'(-22 dB)','sfx gain',gs,'final',lufs('audio/mix.wav'))
