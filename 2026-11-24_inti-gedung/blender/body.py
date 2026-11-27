# ======================================================================= BODY: Inti gedung
L=lambda n:B(n)-A(n)
fq=lambda n,x:A(n)+int(x*L(n))
Y=(1.0,0.82,0.15); R_=(1.0,0.22,0.15); G=(0.3,1.0,0.45); C=(0.35,0.85,1.0); O_=(1.0,0.55,0.12)
bg.inputs[0].default_value=(0.10,0.13,0.23,1)
M_floor=mat('floor',(0.78,0.82,0.9),0.6)
M_col=mat('col',(0.30,0.45,0.85),0.5,metal=0.3)
M_core=mat('core',(0.95,0.5,0.15),0.6,emit=(1.0,0.45,0.1),es=0.3)
M_core2=mat('core2',(0.85,0.42,0.12),0.6,emit=(0.9,0.38,0.08),es=0.2)
M_glass=ghost('glass',(0.55,0.8,1.0),0.12)
M_cghost=ghost('cghost',(1.0,0.5,0.15),0.22)
M_conc=mat('conc',(0.60,0.60,0.64),0.9)
M_steel=mat('steel',(0.75,0.78,0.85),0.3,metal=0.7)
M_ground=mat('ground',(0.07,0.08,0.12),0.9)
M_lift=mat('lift',(0.95,0.95,1.0),0.3,emit=(0.9,0.95,1.0),es=0.5)
M_stair=mat('stair',(0.8,0.8,0.85),0.5)
M_crack=emat('crack',R_,3.0)
M_rebar=emat('rebar',Y,2.5)
M_beam=ghost('beam',(1.0,0.55,0.12),0.28)
M_beamr=ghost('beamr',(1.0,0.2,0.12),0.45)
M_slabhl=ghost('slabhl',(0.35,0.85,1.0),0.7)
M_plate=ghost('plate',(0.45,0.65,1.0),0.55)
M_grid=emat('grid',(0.6,0.8,1.0),0.8)
M_fw=ghost('fw',(0.4,0.65,1.0),0.35)
sun=light('sun','SUN',(0,0,40),3.2,(1.0,0.95,0.88),1,rot=(0.8,0.3,0.6),shadow=False)
fill=light('fill','AREA',(0,-40,25),9000,(0.8,0.9,1.0),30,shadow=False); aim(fill,(0,0,8))
box('ground',(900,900,0.2),(0,0,-0.6),M_ground,bev=0)
def slab(name,w,d,h,loc,m,parent): return box(name,(w,d,h),loc,m,parent,bev=0)
def building(root,nf,colh):
    for k in range(1,nf+1): ink(slab('fl%d'%k,8,8,0.14,(0,0,k),M_floor,root),0.03)
    xs=(-3.8,-1.27,1.27,3.8)
    for x in xs:
        for y in xs:
            if abs(x)>3 or abs(y)>3: ink(box('col_%s_%s'%(x,y),(0.3,0.3,colh),(x,y,colh/2),M_col,root,bev=0.02),0.03)
# ------------------------------------------------------------------ main tower (origin)
BLD=empty('BLD'); building(BLD,20,20)
foot=ink(box('foot',(11,11,0.6),(0,0,-0.3),M_conc,BLD,bev=0.02),0.04)
for sx,sy,w,d in ((0,4.0,8.1,0.05),(0,-4.0,8.1,0.05),(4.0,0,0.05,8.1),(-4.0,0,0.05,8.1)):
    box('gl%s%s'%(sx,sy),(w,d,20.4) if True else None,(sx,sy,10.2),M_glass,BLD,bev=0) if w>1 else box('gl%s%s'%(sx,sy),(w,d,20.4),(sx,sy,10.2),M_glass,BLD,bev=0)
COREG=empty('COREG',(0,0,0),BLD)
ink(box('c_back',(3.2,0.35,21.2),(0,1.425,10.6),M_core,COREG,bev=0.02),0.03)
ink(box('c_left',(0.35,3.2,21.2),(-1.425,0,10.6),M_core,COREG,bev=0.02),0.03)
ink(box('c_right',(0.35,3.2,21.2),(1.425,0,10.6),M_core,COREG,bev=0.02),0.03)
box('c_front',(3.2,0.35,21.2),(0,-1.425,10.6),M_cghost,COREG,bev=0)
LA=box('liftA',(0.8,0.8,1.1),(-0.7,0.1,1.5),M_lift,BLD,bev=0.05)
LB=box('liftB',(0.8,0.8,1.1),(0.1,0.1,18.5),M_lift,BLD,bev=0.05)
LIN(True)
for i,f in enumerate(range(0,NF+60,60)):
    key(LA,f,loc=(-0.7,0.1,1.5 if i%2==0 else 18.5)); key(LB,f,loc=(0.1,0.1,18.5 if i%2==0 else 1.5))
LIN(False)
for j,fl in enumerate(range(1,20,2)):
    box('stair%d'%j,(0.5,1.6,0.08),(1.0,0.0,fl+0.5),M_stair,BLD,bev=0,rot=((0.5 if j%2==0 else -0.5),0,0))
# ------------------------------------------------------------------ shot cameras
shot(1,(9,-17,3.5),(5,-11,6),(0,0,9),(0,0,9.5),lens=28)
ekey(M_core,0,0.3); ekey(M_core,A(1)+12,0.3); ekey(M_core,A(1)+20,2.2); ekey(M_core,B(1)-1,1.0)
hud('hud_inti','INTI GEDUNG',1,-0.28,0.09,O_,A(1)+14,B(1))
shake(A(1)+15,0.05)
# 2 wind pushes, columns carry vertical load only
shot(2,(-14,-21,11),(-5,-17,10),(0,0,10),(0,0,11),lens=30)
ekey(M_core,A(2),1.0); ekey(M_core,A(2)+10,0.3)
for z in (4,8,12,16,20):
    wa=arrow('wind%d'%z,5.5,0.14,C,(-15,0,z),es=4); key(wa,A(2),loc=(-15,0,z)); key(wa,B(2)-1,loc=(-10.5,0,z)); show(wa,A(2)+2+int(z/6),B(2))
for x,y in ((3.8,-3.8),(-3.8,-3.8),(3.8,3.8),(-3.8,3.8)):
    ga=arrow('grav%s%s'%(x,y),3.2,0.1,O_,(x,y,25.5),BLD,rot=(0,math.pi/2,0),es=4); show(ga,fq(2,0.5),B(2))
for f,v in ((A(2),0),(fq(2,0.25),0.05),(fq(2,0.5),0.04),(fq(2,0.7),0.07),(B(2)-8,0.05),(B(2)-1,0.0)): key(BLD,f,rot=(0,v,0))
hud('hud_angin','ANGIN: DORONG SAMPING',2,0.62,0.06,C,A(2)+4,B(2))
hud('hud_kolom','KOLOM: BEBAN KE BAWAH',2,-0.32,0.06,O_,fq(2,0.5),B(2))
# 3 core grows from foundation to roof
shot(3,(6,-14,3),(6,-11,16),(0,0,4),(0,0,14.5),lens=32)
key(COREG,A(3)-1,scale=(1,1,1)); key(COREG,A(3),scale=(1,1,0.02)); key(COREG,fq(3,0.7),scale=(1,1,1))
ekey(M_core,A(3),1.8); ekey(M_core,B(3)-1,0.5)
hud('hud_dinding','DINDING INTI',3,0.62,0.085,O_,A(3)+3,B(3))
hud('hud_fond','DARI FONDASI KE ATAP',3,-0.30,0.06,Y,fq(3,0.3),B(3))
hud('hud_isi','ISI: LIFT + TANGGA',3,-0.42,0.06,C,fq(3,0.6),B(3))
# ------------------------------------------------------------------ wall panel with lift door
PX=40.0
PANEL=empty('PANEL',(PX,0,0))
ink(box('ped',(9,3,0.3),(0,0,-0.15),M_steel,PANEL,bev=0.02),0.03)
ink(box('pierL',(1.8,0.5,6),(-1.7,0,3),M_conc,PANEL,bev=0.03),0.02)
ink(box('pierR',(1.8,0.5,6),(1.7,0,3),M_conc,PANEL,bev=0.03),0.02)
ink(box('topblk',(1.6,0.5,1.4),(0,0,5.3),M_conc,PANEL,bev=0.03),0.02)
for sx in (-1,1): ink(box('door%d'%sx,(0.75,0.06,3.3),(sx*0.4,0.05,1.65),M_steel,PANEL,bev=0.02),0.01)
BP=ink(box('beam_plain',(1.6,0.5,1.2),(0,0,4.0),M_conc,PANEL,bev=0.03),0.02)
BH=box('beam_hl',(1.6,0.5,1.2),(0,0,4.0),M_beam,PANEL,bev=0)
BR=box('beam_red',(1.6,0.5,1.2),(0,0,4.0),M_beamr,PANEL,bev=0)
RB=[cyl('rebar%d'%i,0.045,2.0,(0,0,4.0),M_rebar,PANEL,rot=(0,sg*0.927,0),seg=10) for i,sg in enumerate((1,-1))]
CK=[]
for sg in (-1,1):
    for k,(da,ln) in enumerate(((0.785,0.9),(0.35,0.6),(1.2,0.55))):
        c=box('ck%d_%d'%(sg,k),(ln,0.03,0.07),(sg*(0.8+0.28*ln/0.9),-0.27,3.4+0.28*ln/0.9),M_crack,PANEL,bev=0,rot=(0,sg*da,0)); CK.append(c)
CB=[box('cb%d'%k,(0.55,0.03,0.06),(-0.5+k*0.5,-0.27,3.75+0.35*(k%2)),M_crack,PANEL,bev=0,rot=(0,(0.8 if k%2 else -0.8),0)) for k in range(3)]
# shot 4: door is the weak point
shot(4,(PX+0.5,-12,3.3),(PX+0.3,-9,3.4),(PX,0,3.3),(PX,0,3.5),lens=32)
FA=arrow('force',1.0,0.1,C,(PX-3.8,0,5.3),es=4); show(FA,A(4)+2,B(4)); key(FA,A(4),loc=(PX-3.9,0,5.3)); key(FA,fq(4,0.4),loc=(PX-3.4,0,5.3))
for c in CK: show(c,fq(4,0.45)+random.randint(0,6),B(4))
for f,v in ((A(4),0),(fq(4,0.45),0.03),(B(4)-1,0.025)): key(PANEL,f,rot=(0,v,0))
key(PANEL,B(4),rot=(0,0,0))
hud('hud_lub','LUBANG PINTU LIFT',4,0.62,0.07,C,A(4)+3,B(4))
hud('hud_lemah','TITIK LEMAH!',4,-0.30,0.1,R_,fq(4,0.4),B(4))
# shot 5: coupling beam + diagonal rebar
key(BP,A(5)-1,scale=(1,1,1)); key(BP,A(5),scale=(0.0001,)*3)
show(BH,A(5)); show(RB[0],fq(5,0.35)); show(RB[1],fq(5,0.5)); key(BH,B(5)-1,scale=(1,1,1)); key(BH,B(5),scale=(0.0001,)*3)
for c in CK: key(c,A(5)-1,scale=(0.0001,)*3)
shot(5,(PX+1.8,-7,4.2),(PX+0.5,-5,4.0),(PX,0,4.0),(PX,0,4.0),lens=34)
hud('hud_balok','BALOK PENGHUBUNG',5,0.62,0.07,O_,A(5)+3,B(5))
hud('hud_tul','TULANGAN MENYILANG',5,-0.30,0.06,Y,fq(5,0.4),B(5))
# shot 6: quake, beam cracks first
shot(6,(PX-1.5,-8,3.5),(PX+0.6,-7,4),(PX,0,3.5),(PX,0,4),lens=32)
show(BR,fq(6,0.3)); 
for c in CB: show(c,fq(6,0.3)+random.randint(0,5),B(6))
for sg in (0,1): key(RB[sg],fq(6,0.3)-1,scale=(1,1,1)); key(RB[sg],fq(6,0.3),scale=(0.0001,)*3)
for k in range(3): key(CB[k],A(6)-1,scale=(0.0001,)*3)
for f in range(A(6),B(6)):
    t=(f-A(6))/30.0; u_=(f-A(6))/L(6); amp=0.16*min(1,u_/0.06)*math.exp(-1.6*u_)
    key(PANEL,f,loc=(PX+amp*math.sin(2*math.pi*4.2*t),0,0),rot=(0,0.018*amp/0.16*math.sin(2*math.pi*4.2*t+1),0))
key(PANEL,B(6),loc=(PX,0,0),rot=(0,0,0))
shake(A(6)+2,0.04,10)
hud('hud_gempa','GEMPA!',6,0.62,0.11,R_,A(6)+2,B(6))
hud('hud_retak','BALOK RETAK DULUAN',6,-0.28,0.065,O_,fq(6,0.3),B(6))
hud('hud_selamat','DINDING SELAMAT',6,-0.42,0.065,G,fq(6,0.65),B(6))
# 7 floor slab diaphragm -> core
shot(7,(8,-10,14.5),(3.5,-7,13),(0,0,12),(0,0,12.1),lens=32)
DIA=box('dia',(8.02,8.02,0.17),(0,0,12),M_slabhl,BLD,bev=0); show(DIA,fq(7,0.3),B(7))
for y in (-2.2,0,2.2):
    wa=arrow('wi%s'%y,3.2,0.12,C,(-9.5,y,12.3),es=4); key(wa,A(7),loc=(-9.5,y,12.3)); key(wa,fq(7,0.35),loc=(-6.5,y,12.3)); show(wa,A(7)+2,fq(7,0.45))
    ia=arrow('wj%s'%y,2.0,0.09,O_,(-3.7,y,12.3),BLD,es=4); show(ia,fq(7,0.45)+int(abs(y)),B(7))
hud('hud_angin2','ANGIN KENA LANTAI',7,0.62,0.07,C,A(7)+3,B(7))
hud('hud_pelat','PELAT LANTAI',7,-0.28,0.08,Y,fq(7,0.3),B(7))
hud('hud_ke','LALU KE DINDING INTI',7,-0.42,0.06,O_,fq(7,0.55),B(7))
# ------------------------------------------------------------------ torsion set (plan view)
TX=-40.0
cx,cy=TX+2.4,1.6
PIV=empty('PIV',(cx,cy,0)); PLT=empty('PLT',(-2.4,-1.6,0),PIV)
ink(box('plate',(8,8,0.25),(0,0,1.6),M_plate,PLT,bev=0),0.04)
for k in range(-3,4):
    box('gx%d'%k,(8,0.05,0.02),(0,k,1.74),M_grid,PLT,bev=0); box('gy%d'%k,(0.05,8,0.02),(k,0,1.74),M_grid,PLT,bev=0)
for x,y in ((-3.7,-3.7),(3.7,-3.7),(-3.7,3.7),(3.7,3.7)): box('tc_%s_%s'%(x,y),(0.3,0.3,1.5),(x,y,0.75),M_col,PLT,bev=0.02)
sphere('mid',0.22,(0,0,1.95),m=mat('midw',(1,1,1),0.3,emit=(1,1,1),es=1.0),parent=PLT)
TC=empty('TCORE',(cx,cy,0))
for nm,sz,lc in (('b',(2.4,0.3,3.2),(0,1.05,1.6)),('f',(2.4,0.3,3.2),(0,-1.05,1.6)),('l',(0.3,2.4,3.2),(-1.05,0,1.6)),('r',(0.3,2.4,3.2),(1.05,0,1.6))):
    ink(box('tcore_'+nm,sz,lc,M_core,TC,bev=0.02),0.03)
shot(8,(TX+0.2,-5,17),(TX+0.2,-4,16),(TX,0,0),(TX,0,0),lens=35)
tw=arrow('wind_t',3.2,0.14,C,(TX-8.5,0,2.4),es=4); key(tw,A(8),loc=(TX-8.5,0,2.4)); key(tw,fq(8,0.5),loc=(TX-6.5,0,2.4)); show(tw,fq(8,0.3),B(8))
for f,v in ((A(8),0),(fq(8,0.45),0),(fq(8,0.7),0.2),(fq(8,0.85),0.16),(B(8)-1,0.22)): key(PIV,f,rot=(0,0,v))
hud('hud_tdc','INTI TIDAK DI TENGAH',8,0.62,0.065,O_,A(8)+3,B(8))
hud('hud_twist','TERPUNTIR!',8,-0.28,0.11,R_,fq(8,0.55),B(8))
# 9 core moves to center, stable
shot(9,(TX+3,-6,16),(TX-1.5,-4,17),(TX,0,0),(TX,0,0),lens=35)
key(PIV,A(9),rot=(0,0,0.22)); key(PIV,A(9)+10,rot=(0,0,0)); key(PIV,B(9),rot=(0,0,0))
key(TC,A(9),loc=(cx,cy,0)); key(TC,A(9)+4,loc=(cx,cy,0)); key(TC,A(9)+30,loc=(TX,0,0)); key(TC,B(9),loc=(TX,0,0))
tw2=arrow('wind_t2',3.2,0.14,C,(TX-6.5,0,2.4),es=4); key(tw2,A(9)+32,loc=(TX-8.5,0,2.4)); key(tw2,B(9)-1,loc=(TX-6.2,0,2.4)); show(tw2,A(9)+32,B(9))
hud('hud_sim','INTI SIMETRIS',9,0.62,0.09,G,A(9)+2,B(9))
hud('hud_stabil','STABIL',9,-0.28,0.11,G,A(9)+30,B(9))
# ------------------------------------------------------------------ climbing formwork set
CX=80.0
CT=empty('CT',(CX,0,0)); building(CT,7,7)
ink(box('cfoot',(11,11,0.6),(0,0,-0.3),M_conc,CT,bev=0.02),0.04)
SEG=[]
for i in range(7):
    sg=empty('seg%d'%i,(0,0,2*i),CT); mm=M_core if i%2==0 else M_core2
    ink(box('s%d_b'%i,(3.2,0.35,2),(0,1.425,1),mm,sg,bev=0.02),0.03); ink(box('s%d_f'%i,(3.2,0.35,2),(0,-1.425,1),mm,sg,bev=0.02),0.03)
    ink(box('s%d_l'%i,(0.35,3.2,2),(-1.425,0,1),mm,sg,bev=0.02),0.03); ink(box('s%d_r'%i,(0.35,3.2,2),(1.425,0,1),mm,sg,bev=0.02),0.03)
    SEG.append(sg)
FW=empty('FW',(0,0,8),CT)
for nm,sz,lc in (('f',(3.9,0.12,2.4),(0,-1.95,1.2)),('b',(3.9,0.12,2.4),(0,1.95,1.2)),('l',(0.12,3.9,2.4),(-1.95,0,1.2)),('r',(0.12,3.9,2.4),(1.95,0,1.2))):
    box('fw_'+nm,sz,lc,M_fw,FW,bev=0)
for x in (-2.0,2.0):
    for y in (-2.0,2.0): ink(box('fwp_%s_%s'%(x,y),(0.18,0.18,2.9),(x,y,1.3),M_steel,FW,bev=0.02),0.02)
ink(box('fwdeck',(4.8,4.8,0.1),(0,0,2.55),M_steel,FW,bev=0.02),0.03)
shot(10,(CX+9,-12,6),(CX+5,-10,12),(CX,0,8),(CX,0,11),lens=30)
for i in (4,5,6): key(SEG[i],0,scale=(1,1,0.02))
for i,(a0,a1) in zip((4,5,6),((0.02,0.25),(0.35,0.58),(0.68,0.9))):
    key(SEG[i],fq(10,a0),scale=(1,1,0.02)); key(SEG[i],fq(10,a1),scale=(1,1,1))
key(FW,A(10),loc=(0,0,8)); key(FW,fq(10,0.25),loc=(0,0,8)); key(FW,fq(10,0.35),loc=(0,0,10)); key(FW,fq(10,0.58),loc=(0,0,10)); key(FW,fq(10,0.68),loc=(0,0,12)); key(FW,B(10)-1,loc=(0,0,12))
hud('hud_dicor','INTI DICOR DULUAN',10,0.62,0.07,O_,A(10)+3,B(10))
hud('hud_naik','CETAKAN NAIK SENDIRI',10,-0.30,0.06,C,fq(10,0.3),B(10))
# 11 payoff / loop
shot(11,(4,-12,6),(9,-17,3.5),(0,0,9),(0,0,9),lens=28)
ekey(M_core,A(11),0.3); ekey(M_core,fq(11,0.4),2.2); ekey(M_core,B(11)-1,0.3)
for f,v in ((A(11),0),(fq(11,0.3),0.015),(fq(11,0.6),0.0),(B(11)-1,0.0)): key(BLD,f,rot=(0,v,0))
hud('hud_tabung','TABUNG DI TENGAH',11,0.62,0.08,O_,A(11)+4,B(11))
hud('hud_tegak','GEDUNG BERDIRI TEGAK',11,-0.30,0.06,G,fq(11,0.45),B(11))
shake(fq(11,0.4)+1,0.035)
bpy.ops.wm.save_as_mainfile(filepath=BASE+'/blender/project.blend')
print('BUILD OK')
