from PIL import Image, ImageDraw, ImageFont, ImageEnhance
im=Image.open('render/f_0050.png').convert('RGB').resize((1080,1920),Image.LANCZOS)
im=ImageEnhance.Contrast(im).enhance(1.15); im=ImageEnhance.Color(im).enhance(1.2)
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(0,700): d.line([(0,y),(1080,y)],fill=(0,0,0,int(170*(1-y/700))))
im=Image.alpha_composite(im.convert('RGBA'),ov); d=ImageDraw.Draw(im)
F='blender/Poppins-Bold.ttf'
for txt,y,sz,col in (('TULANG PUNGGUNG',230,92,(255,255,255)),('GEDUNG ITU INI',360,100,(255,214,40)),('inti gedung / core wall',1640,60,(255,255,255))):
    f=ImageFont.truetype(F,sz); x=(1080-d.textlength(txt,font=f))/2
    d.text((x,y),txt,font=f,fill=col,stroke_width=12 if sz>80 else 7,stroke_fill=(0,0,0))
im.convert('RGB').save('thumbnail.jpg',quality=90); print('ok')
