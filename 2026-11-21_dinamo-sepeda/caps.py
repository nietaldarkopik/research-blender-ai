import json
from PIL import Image, ImageDraw, ImageFont
TL=json.load(open('timeline.json')); NA=json.load(open('narasi.json'))['shots']
F='blender/Poppins-Bold.ttf'; W,H=1080,1920
KEY=['lampu','baterai','listrik','putaran','roda','magnet','kumparan','berputar','tembaga','pelan','kecil','ban','puluhan','cepat','bergerigi','menggigit','selip','diayunkan','ringan','terang','berhenti','padam','lahir']
def wrap(d,txt,f,maxw):
    words=txt.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def cap(txt,path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,58)
    lines=wrap(d,txt,f,960); y0=int(H*0.77)
    for k,l in enumerate(lines):
        x=(W-d.textlength(l,font=f))/2; y=y0+k*76
        for w in l.split(' '):
            ww=w+' '; hl=any((kk.lower()==w.lower().strip('.,?!')) if len(kk)<3 else (kk.lower() in w.lower()) for kk in KEY)
            d.text((x,y),ww,font=f,fill=(255,214,40) if hl else (255,255,255),stroke_width=7,stroke_fill=(0,0,0))
            x+=d.textlength(ww,font=f)
    im.save('overlay/'+path)
def split(txt):
    # split long sentence into <=2 chunks at comma near the middle, each chunk max 2 lines
    if len(txt)<=60: return [txt]
    parts=[p.strip() for p in txt.split(',')]
    best=None
    for i in range(1,len(parts)):
        a=', '.join(parts[:i])+','; b=', '.join(parts[i:])
        sc=abs(len(a)-len(b))
        if best is None or sc<best[0]: best=(sc,a,b)
    return [best[1],best[2]] if best else [txt]
caps=[]; srt=[]
for i,(s,n) in enumerate(zip(TL['shots'],NA)):
    ch=split(n['text']); a=s['start']; b=s['end']; ss=s['speech_start']; sd=s['speech_dur']
    tot=sum(len(c) for c in ch); t=a
    for k,c in enumerate(ch):
        nm='cap_%s%s.png'%(n['id'],'' if len(ch)==1 else 'ab'[k])
        e=b if k==len(ch)-1 else ss+sd*sum(len(x) for x in ch[:k+1])/tot
        cap(c,nm); caps.append([nm,t,e]); t=e
    srt.append((ss,ss+sd,n['text']))
json.dump(caps,open('overlay/captions.json','w'),indent=1)
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return '%02d:%02d:%06.3f'%(h,m,s)
open('subtitle.srt','w').write('\n'.join('%d\n%s --> %s\n%s\n'%(i+1,ts(a).replace('.',','),ts(b).replace('.',','),t) for i,(a,b,t) in enumerate(srt)))
# hook overlay (frame 0, top third under watermark zone)
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
for txt,y,sz,col in (('TANPA BATERAI,',235,112,(255,255,255)),('KOK MENYALA?',385,120,(255,214,40))):
    f=ImageFont.truetype(F,sz); x=(W-d.textlength(txt,font=f))/2
    d.text((x,y),txt,font=f,fill=col,stroke_width=14,stroke_fill=(0,0,0))
im.save('overlay/hook2.png'); print(len(caps),'caps')
