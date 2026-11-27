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
for s in SH[1:]: add(max(0,s['start']-0.12),whoosh(),0.5)
add(0.0,hit(),0.8); add(0.0,zap(0.3),0.4)
# dynamo whirr (pitch follows wheel speed)
hum(0.0,A(3),lambda x:180,0.06)
hum(A(5),A(5)+L_(5),lambda x:60,0.04)
hum(A(6)+28/fps,A(7),lambda x:170,0.06)
hum(A(7),A(8),lambda x:40,0.04)
hum(A(8)+0.42*L_(8),A(9)+1.0,lambda x:170,0.06)
hum(A(10),A(11),lambda x:90+130*min(1,x/(0.8*L_(10))),0.07)
hum(A(11),A(11)+0.45*L_(11),lambda x:180*max(0,1-max(0,x-0.12*L_(11))/(0.33*L_(11))),0.07)
hum(A(11)+0.9*L_(11),A(11)+L_(11),lambda x:150,0.05)
tick(A(2),A(3),6,0.15)
add(A(3)+40/fps,zap(),0.5)
add(A(4)+34/fps,zap(),0.5)
add(A(6)+28/fps,click(),1.2); add(A(6)+28/fps,hit(),0.4)
for k in range(4): add(A(8)+0.05*L_(8)+k*0.25,squeal(0.3),0.4)     # slipping
add(A(8)+0.42*L_(8),click(),1.0)
add(A(9)+30/fps,click(),1.0)
add(A(10)+56/fps,hit(),0.5)
add(A(11)+0.45*L_(11),hit(),0.6)
pops=[(1,8),(2,6),(2,10),(2,70),(3,6),(3,20),(3,40),(4,2),(4,12),(4,36),(4,60),(5,10),(5,50),(6,8),(6,30),(7,2),(7,10),(7,40),(7,44),(9,6),(9,46),(10,6),(10,56)]
for sh,fr in pops: add(A(sh)+fr/fps,pop(),0.7)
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
