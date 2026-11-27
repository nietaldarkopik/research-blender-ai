# Shot builder: "Lubang di cakram rem motormu ternyata bukan hiasan" — 11 kalimat = 11 shot
import bpy, bmesh, sys, math, json, random
BASE='C:/Videos/FaktaUnik/2026-11-19_rem-cakram-berlubang'
sys.path.insert(0, BASE+'/blender')
import importlib, lib; importlib.reload(lib)
from lib import *
from mathutils import Vector
random.seed(11)
TL=json.load(open(BASE+'/timeline.json'))
S={i+1:(s['start_frame'],s['end_frame']) for i,s in enumerate(TL['shots'])}
NF=TL['total_frames']
A=lambda n:S[n][0]; B=lambda n:S[n][1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
try: sc.render.engine='BLENDER_EEVEE'
except Exception: sc.render.engine='BLENDER_EEVEE_NEXT'
sc.render.fps=30; sc.frame_start=0; sc.frame_end=NF-1
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=60
sc.eevee.taa_render_samples=8
try: sc.view_settings.view_transform='Standard'
except Exception: pass
W=bpy.data.worlds.new('world'); sc.world=W; W.use_nodes=True
bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.035,0.045,0.09,1); bg.inputs[1].default_value=1.0
PREF=bpy.context.preferences.edit

INK=mat('ink',(0,0,0),1.0,emit=(0,0,0),es=0); INK.use_backface_culling=True
def ink(o, t=0.01):
    if len(o.data.materials)==0: return o
    idx=len(o.data.materials); o.data.materials.append(INK)
    s=o.modifiers.new('ink','SOLIDIFY'); s.thickness=t; s.offset=1.0; s.use_flip_normals=True; s.material_offset=idx; s.use_rim=False
    return o
def emat(name,col,es): return mat(name,col,0.5,emit=col,es=es)
def ekey(m,f,es):
    i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value=es; i.keyframe_insert('default_value',frame=f)
MANAGED=set()
def vis(root, intervals):
    MANAGED.add(root.name)
    objs=[root]
    def walk(o):
        for c in o.children:
            if c.name in MANAGED: continue
            objs.append(c); walk(c)
    walk(root); ch=set()
    for a,b in intervals: ch.add(a); ch.add(b)
    for o in objs:
        o.hide_render = not any(a<=0<b for a,b in intervals); o.keyframe_insert('hide_render',frame=0)
        for f in sorted(ch):
            if f<=0: continue
            o.hide_render = not any(a<=f<b for a,b in intervals); o.keyframe_insert('hide_render',frame=f)
CAM=None
def face_cam(o):
    c=o.constraints.new('TRACK_TO'); c.target=CAM; c.track_axis='TRACK_Z'; c.up_axis='UP_Y'
PLATE=None
def plate_m():
    return mat('lbl_plate',(0.03,0.03,0.05),0.6)
def label(name,txt,loc,size,col,on,off,parent=None):
    r=empty(name,loc,parent); face_cam(r)
    text(name+'_t',txt,size,(0,0,0.01),rot=(0,0,0),m=emat(name+'_m',col,1.6),parent=r,extrude=size*0.08,bev=size*0.02)
    w=len(txt)*size*0.62+size*0.6
    box(name+'_pl',(w,size*1.45,size*0.05),(0,0,-size*0.04),plate_m(),r,bev=size*0.2)
    show(r,on,off,1.0); return r
LENS={}
def hud(name,txt,n,yfrac,sfrac,col,on,off,d=1.0):
    h=18.0/LENS[n]*d; r=empty(name,(0,yfrac*h,-d)); r.parent=CAM; size=sfrac*h
    text(name+'_t',txt,size,(0,0,0.002),rot=(0,0,0),m=emat(name+'_m',col,1.4),parent=r,extrude=size*0.05,bev=size*0.015)
    w=len(txt)*size*0.62+size*0.6
    box(name+'_pl',(w,size*1.45,size*0.03),(0,0,-size*0.03),plate_m(),r,bev=size*0.2)
    show(r,on,off,1.0); return r
def arrow(name,length,rad,col,loc,parent=None,rot=(0,0,0),es=3):
    r=empty(name,loc,parent); r.rotation_euler=rot; m=emat(name+'_m',col,es)
    cyl(name+'_s',rad,length,(length/2,0,0),m,r,rot=(0,math.pi/2,0),seg=12)
    me=bpy.data.meshes.new(name+'_c'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=rad*2.6,radius2=0,depth=rad*5); bm.to_mesh(me); bm.free()
    c=bpy.data.objects.new(name+'_h',me); c.location=(length+rad*2.5,0,0); c.rotation_euler=(0,math.pi/2,0); link(c,r); c.data.materials.append(m)
    return r

# ---------------------------------------------------------------- camera
cam_d=bpy.data.cameras.new('cam'); CAM=bpy.data.objects.new('cam',cam_d); link(CAM)
rig=empty('cam_rig'); CAM.parent=rig
tgt=empty('cam_tgt'); tc=CAM.constraints.new('TRACK_TO'); tc.target=tgt; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
sc.camera=CAM; cam_d.clip_start=0.02
def shot(n,p0,p1,t0,t1,lens=35,mid=None):
    a,b=S[n]
    key(CAM,a,loc=p0); key(tgt,a,loc=t0)
    if mid: key(CAM,mid[0],loc=mid[1])
    key(CAM,b-1,loc=p1); key(tgt,b-1,loc=t1)
    cam_d.lens=lens; cam_d.keyframe_insert('lens',frame=a); cam_d.keyframe_insert('lens',frame=b-1)
def shake(f,amp=0.03,n=7):
    key(rig,f-1,loc=(0,0,0))
    for i in range(n):
        d=amp*(1-i/n); key(rig,f+i,loc=(random.uniform(-d,d),random.uniform(-d,d),random.uniform(-d,d)))
    key(rig,f+n,loc=(0,0,0))

# ---------------------------------------------------------------- environment
ENV=empty('ENV')
ground=box('ground',(30,30,0.2),(0,0,-1.55),mat('ground',(0.06,0.065,0.08),0.7),ENV,bev=0)
wall=box('wall',(30,0.2,12),(0,4.5,4),mat('wall',(0.05,0.07,0.13),0.8),ENV,bev=0)
key_l=light('key','AREA',(-2.5,-3.8,3.6),420,(1,0.9,0.78),3.0); aim(key_l,(0,-0.3,0.2))
rim_l=light('rim','AREA',(2.8,2.0,2.8),500,(0.5,0.72,1.0),2.0,shadow=False); aim(rim_l,(0,0,0.3))
fill_l=light('fill','AREA',(2.6,-3.6,0.6),140,(0.85,0.9,1.0),3,shadow=False); aim(fill_l,(0,-0.3,0.2))
spot=light('cal_spot','POINT',(0.9,-1.0,0.9),40,(1,0.95,0.9),0.3,shadow=False)

# ---------------------------------------------------------------- WHEEL (axle along Y)
WROOT=empty('WHEEL_ROOT'); WROOT.rotation_euler=(math.pi/2,0,0)
SPIN=empty('SPIN',(0,0,0),WROOT)
M_tire=mat('tire',(0.04,0.04,0.045),0.85); M_rim=mat('rim',(0.12,0.12,0.14),0.35,metal=0.4); M_stripe=emat('rim_stripe',(0.95,0.15,0.1),0.6)
me=bpy.data.meshes.new('tire'); bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=8,cap_ends=False,radius1=1,radius2=1,depth=1); bm.free()
bpy.ops.mesh.primitive_torus_add(major_radius=1.27,minor_radius=0.2,major_segments=64,minor_segments=16)
tire=bpy.context.active_object; tire.name='tire'; tire.scale=(1,1,1.05); setmat(tire,M_tire); smooth(tire); tire.parent=SPIN
ink(tire,0.015)
for i in range(40):
    a=2*math.pi*i/40; box('tread%d'%i,(0.07,0.14,0.3),(1.46*math.cos(a),1.46*math.sin(a),0),M_tire,SPIN,bev=0.02,rot=(0,0,a+0.3))
bpy.ops.mesh.primitive_torus_add(major_radius=1.05,minor_radius=0.075,major_segments=64,minor_segments=12)
rim=bpy.context.active_object; rim.name='rim'; rim.scale=(1,1,1.6); setmat(rim,M_rim); smooth(rim); rim.parent=SPIN; ink(rim,0.01)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0,minor_radius=0.012,major_segments=64,minor_segments=6)
st=bpy.context.active_object; st.name='stripe'; st.location=(0,0,0.11); setmat(st,M_stripe); st.parent=SPIN
for i in range(5):
    a=2*math.pi*i/5+0.2
    ink(box('spoke%d'%i,(0.84,0.1,0.07),(0.6*math.cos(a),0.6*math.sin(a),0.0),M_rim,SPIN,bev=0.02,rot=(0,0,a)),0.008)
ink(cyl('hub',0.2,0.42,(0,0,0),M_rim,SPIN,seg=32,bev=0.02),0.008)
FORK=empty('FORK')
M_fork=mat('fork',(0.8,0.8,0.84),0.2,metal=0.8); M_forkdark=mat('forkdark',(0.1,0.1,0.12),0.4)
for yy in (-0.6,0.45):
    leg=empty('leg%.1f'%yy,(0,yy,0),FORK); leg.rotation_euler=(0,-0.42,0)
    ink(cyl('leg_low%.1f'%yy,0.1,1.0,(0,0,0.45),M_forkdark,leg,seg=24,bev=0.02),0.008)
    ink(cyl('leg_up%.1f'%yy,0.075,1.6,(0,0,1.7),M_fork,leg,seg=24),0.008)
ink(cyl('axle',0.05,1.25,(0,-0.08,0),M_fork,FORK,rot=(math.pi/2,0,0),seg=16),0.005)
fend=torus_arc('fender',1.55,0.05,0.28,loc=(0,0,0),m=mat('fender',(0.9,0.15,0.1),0.35),parent=FORK,rot=(0,0,0)); fend.rotation_euler=(0,0,0); fend.scale=(1,4.5,1)
# speed lines
SPD=empty('SPEED',(0,0,0),WROOT)
M_spd=emat('speed',(1,1,1),3)
for i in range(7):
    a=torus_arc('spd%d'%i,1.62+0.06*(i%3),0.012,0.18,m=M_spd,parent=SPD,rot=(math.pi/2,0,0)); a.rotation_euler=(math.pi/2,0,2*math.pi*i/7)
    a.location=(0,0,0.2-0.06*(i%3))

# ---------------------------------------------------------------- DISC (hero)
DISC=empty('DISC',(0,0,0.32),SPIN)   # local +Z = world -Y (front face)
M_disc=mat('disc_steel',(0.72,0.73,0.77),0.28,metal=0.75)
M_disc.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1.0,0.18,0.02,1)
M_carrier=mat('carrier',(0.95,0.62,0.12),0.3,metal=0.6)
HOLES=[]
for i in range(18):
    a=2*math.pi*i/18; HOLES.append((0.455*math.cos(a),0.455*math.sin(a)))
    a2=a+math.pi/18; HOLES.append((0.545*math.cos(a2),0.545*math.sin(a2)))
def cutter(name,specs,depth):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    for x,y,r in specs:
        g=bmesh.ops.create_cone(bm,cap_ends=True,segments=20 if r<0.1 else 64,radius1=r,radius2=r,depth=depth)
        bmesh.ops.translate(bm,verts=g['verts'],vec=(x,y,0))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o); return o
def boolify(o,cut):
    md=o.modifiers.new('b','BOOLEAN'); md.operation='DIFFERENCE'; md.object=cut; md.solver='EXACT'
    bpy.context.view_layer.update(); cut.matrix_world=o.matrix_world.copy(); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=o.evaluated_get(dg)
    nm=bpy.data.meshes.new_from_object(ev); o.modifiers.remove(md); old=o.data; o.data=nm
    open(BASE+'/blender/bool.log','a').write('BOOL %s %d -> %d\n'%(o.name,len(old.polygons),len(nm.polygons))); bpy.data.objects.remove(cut)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.z)<0.5
    return o
disc=cyl('disc_ring',0.62,0.04,(0,0,0),M_disc,DISC,seg=128)
boolify(disc,cutter('cut_disc',[(0,0,0.375)]+[(x,y,0.026) for x,y in HOLES],0.2))
car=cyl('carrier',0.39,0.035,(0,0,0.004),M_carrier,DISC,seg=96)
boolify(car,cutter('cut_car',[(0,0,0.13)]+[(0.26*math.cos(2*math.pi*k/5),0.26*math.sin(2*math.pi*k/5),0.075) for k in range(5)],0.2))
ink(car,0.006)
M_bolt=mat('bolt',(0.85,0.85,0.88),0.25,metal=1)
for k in range(10):
    a=2*math.pi*k/10+0.1; cyl('button%d'%k,0.022,0.055,(0.382*math.cos(a),0.382*math.sin(a),0.0),M_bolt,DISC,seg=12)
for k in range(5):
    a=2*math.pi*k/5+math.pi/5; cyl('bolt%d'%k,0.03,0.06,(0.17*math.cos(a),0.17*math.sin(a),0.02),M_bolt,DISC,seg=6)
PLUGS=[cyl('plug%d'%i,0.0262,0.04,(x,y,0),M_disc,DISC,seg=20) for i,(x,y) in enumerate(HOLES)]
# water droplets on disc face
M_water=mat('water',(0.3,0.65,1.0),0.05,emit=(0.2,0.5,1.0),es=0.8,alpha=0.7)
DROPS=empty('DROPS',(0,0,0),DISC)
for i in range(14):
    a=random.uniform(0,2*math.pi); r=random.uniform(0.44,0.6)
    sphere('drop%d'%i,random.uniform(0.012,0.022),(r*math.cos(a),r*math.sin(a),0.022),(1,1,0.5),M_water,DROPS,seg=10,ring=6)
# escaping particles (shot 10) from holes
ESC=empty('ESCAPE',(0,0,0),DISC); esc=[]
M_gas=mat('gas',(1,1,1),0.9,emit=(1,1,1),es=0.8,alpha=0.45); M_dirt=mat('dirt',(0.35,0.22,0.1),0.9)
for i in range(18):
    x,y=HOLES[(i*2+1)%36] if i%2 else HOLES[(i*2)%36]
    kind=i%6
    m=M_gas if kind<3 else (M_water if kind<5 else M_dirt)
    o=sphere('esc%d'%i,0.02 if kind>=3 else 0.03,(x,y,0),m=m,parent=ESC,seg=10,ring=6) if kind<5 else box('esc%d'%i,(0.03,0.03,0.03),(x,y,0),m,ESC,bev=0.005)
    esc.append((o,x,y))
# heat squiggles
HEAT=empty('HEAT',(0,-0.32,0)); M_heat=emat('heatline',(1,0.45,0.08),5); heat=[]
for i in range(7):
    cu=bpy.data.curves.new('hq%d'%i,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.008
    sp=cu.splines.new('POLY'); N=24; sp.points.add(N-1)
    for j in range(N):
        t=j/(N-1); sp.points[j].co=(0.04*math.sin(t*4*math.pi),0,0.35*t,1)
    o=bpy.data.objects.new('hq%d'%i,cu); cu.materials.append(M_heat)
    x=-0.5+i*0.17; o.location=(x,-0.02,0.62-abs(x)*0.5); link(o,HEAT); heat.append((o,x))

# ---------------------------------------------------------------- CALIPER
CAL=empty('CALIPER',(0.368,-0.32,0.368)); CAL.rotation_euler=(0,math.pi/4,0)
M_cal=mat('caliper',(0.85,0.08,0.06),0.3); M_pad=mat('pad',(0.2,0.17,0.15),0.9); M_back=mat('backplate',(0.55,0.56,0.6),0.3,metal=0.8)
CALBODY=empty('CALBODY',(0,0,0),CAL)
ink(box('cal_out',(0.38,0.09,0.27),(0,-0.11,0.02),M_cal,CALBODY,bev=0.03),0.008)
ink(box('cal_in',(0.38,0.09,0.27),(0,0.11,0.02),M_cal,CALBODY,bev=0.03),0.008)
ink(box('cal_bridge',(0.38,0.31,0.08),(0,0,0.19),M_cal,CALBODY,bev=0.025),0.008)
for xx in (-0.12,0.12): cyl('cal_bolt%.2f'%xx,0.028,0.03,(xx,-0.16,0.08),M_bolt,CALBODY,rot=(math.pi/2,0,0),seg=6)
cyl('bleeder',0.018,0.06,(0.15,-0.11,0.17),M_bolt,CALBODY,seg=8)
GHOST=box('cal_ghost',(0.38,0.31,0.27),(0,0,0.06),mat('ghost',(1,0.3,0.25),0.5,emit=(1,0.2,0.15),es=0.3,alpha=0.12),CAL,bev=0.03)
PO=empty('PAD_OUT',(0,0,0),CAL); PI=empty('PAD_IN',(0,0,0),CAL)
for P,s in ((PO,-1),(PI,1)):
    box('pad%d'%s,(0.25,0.02,0.16),(0,s*0.03,0),M_pad,P,bev=0.006)
    box('back%d'%s,(0.27,0.012,0.18),(0,s*0.046,0),M_back,P,bev=0.004)
FILM=box('gas_film',(0.25,0.006,0.16),(0,-0.0215,0),mat('film',(1,1,1),0.5,emit=(0.9,0.95,1),es=1.5,alpha=0.55),CAL,bev=0)
SPARK=empty('SPARK',(0.2,-0.025,-0.03),CAL); M_sp=emat('spark',(1,0.85,0.4),14)
for i in range(9):
    a=-0.9+i*0.22; box('spk%d'%i,(0.11,0.006,0.006),(0.07*math.cos(a),-0.01*(i%3),0.07*math.sin(a)),M_sp,SPARK,bev=0,rot=(0,-a,0))
GAS=empty('GASPUFF',(0,0,0),CAL); gas=[]
for i in range(12):
    side=random.choice((-1,1)); x=side*random.uniform(0.13,0.2); z=random.uniform(-0.07,0.07)
    o=sphere('gp%d'%i,random.uniform(0.018,0.03),(x,-0.023,z),m=M_gas,parent=GAS,seg=10,ring=6); gas.append((o,x,z,side))
# finger (shot 4)
FING=empty('FINGER',(0,-0.75,0.03),CAL)
M_skin=mat('skin2',(0.93,0.7,0.55),0.5)
ink(capsule('finger',0.075,0.46,(0,0,0),M_skin,FING,rot=(math.pi/2,0,0)),0.008)
sphere('nail',0.05,(0,0.17,0.055),(1,1.3,0.35),mat('nail',(1,0.85,0.8),0.3),FING,seg=12,ring=8)
for k in range(2): torus_arc('crease%d'%k,0.06,0.004,0.4,loc=(0,-0.02-0.06*k,0.07),m=mat('crease',(0.6,0.35,0.3),0.6),parent=FING,rot=(0,0,math.pi/2))
ARR_F=arrow('arr_finger',0.12,0.012,(1,0.85,0.15),(0,-0.62,0.18),CAL,rot=(0,0,math.pi/2))

# ---------------------------------------------------------------- HYDRAULIC schematic (shots 5-6), x ~ 5..7.6
HYD=empty('HYD')
M_glass=mat('glass',(0.8,0.9,1),0.05,alpha=0.22); M_fluid=mat('fluid',(0.15,0.5,1.0),0.2,emit=(0.15,0.5,1.0),es=1.2,alpha=0.85)
M_pist=mat('piston',(0.9,0.12,0.1),0.3); M_steel=mat('steel2',(0.7,0.72,0.76),0.25,metal=0.8)
cyl('m_glass',0.14,0.8,(5.6,0,2.4),M_glass,HYD,seg=32)
cyl('m_fluid',0.12,0.55,(5.6,0,2.28),M_fluid,HYD,seg=32)
SP=empty('SMALL_P',(0,0,0),HYD)
ink(cyl('s_piston',0.122,0.12,(5.6,0,2.72),M_pist,SP,seg=32),0.006)
ink(cyl('s_rod',0.03,0.5,(5.6,0,3.0),M_steel,SP,seg=12),0.004)
LEVP=empty('LEVER_P',(5.2,0,3.31),HYD)
ink(cyl('lever_pin',0.05,0.16,(0,0,0),M_steel,LEVP,rot=(math.pi/2,0,0),seg=16),0.004)
ink(box('lever_arm',(0.95,0.09,0.08),(0.47,0,0),mat('lever_blk',(0.12,0.12,0.14),0.4),LEVP,bev=0.03),0.006)
ink(box('lever_grip',(0.4,0.13,0.13),(0.85,0,0),mat('grip',(0.05,0.05,0.05),0.8),LEVP,bev=0.04),0.006)
FING2=empty('FINGER2',(6.0,0,3.85),HYD)
ink(capsule('finger2',0.08,0.5,(0,0,0),M_skin,FING2),0.008)
sphere('nail2',0.055,(0,-0.06,-0.17),(1,0.35,1.3),mat('nail',(1,0.85,0.8),0.3),FING2,seg=12,ring=8)
pts=[(5.6,0,1.98),(5.6,0,1.6),(5.85,0,1.32),(6.3,0,1.22),(6.45,0,1.08),(6.45,0,0.95)]
def tube(name,r,m,pts):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); link(o,HYD); cu.materials.append(m); return o
tube('hose_glass',0.075,M_glass,pts); tube('hose_fluid',0.05,M_fluid,pts)
cyl('b_glass',0.34,0.5,(6.45,0,0.7),M_glass,HYD,seg=48)
cyl('b_fluid',0.31,0.26,(6.45,0,0.8),M_fluid,HYD,seg=48)
BP=empty('BIG_P',(0,0,0),HYD)
ink(cyl('b_piston',0.315,0.16,(6.45,0,0.585),M_pist,BP,seg=48),0.006)
ink(box('b_pad',(0.52,0.42,0.07),(6.45,0,0.47),M_pad,BP,bev=0.01),0.005)
ink(box('slice',(1.2,0.55,0.05),(6.45,0,0.385),M_disc,HYD,bev=0.01),0.005)
dots=[]
M_dot=emat('pdot',(0.7,0.95,1),4)
for i in range(8): dots.append(sphere('pd%d'%i,0.03,pts[0],m=M_dot,parent=HYD,seg=10,ring=6))
ARR_S=arrow('arr_small',0.16,0.02,(1,0.85,0.15),(6.22,-0.25,4.0),HYD,rot=(0,math.pi/2,0))
ARR_B=arrow('arr_big',0.3,0.04,(1,0.25,0.12),(6.86,-0.45,1.05),HYD,rot=(0,math.pi/2,0),es=1.5)
hl1=light('hyd_key','AREA',(5.0,-4,3.5),600,(1,0.92,0.8),3); aim(hl1,(6,0,1.8))
hl2=light('hyd_rim','AREA',(7.5,2.5,2.5),500,(0.5,0.75,1),2,shadow=False); aim(hl2,(6,0,1.8))

# loose plugs falling (shot 11)
FALL=empty('FALL'); fall=[]
for i in range(8):
    o=cyl('fall%d'%i,0.0262,0.04,(0,0,0),M_disc,FALL,rot=(math.pi/2,0,0),seg=20); fall.append(o)

# ================================================================ ANIMATION
PREF.keyframe_new_interpolation_type='LINEAR'
# spin: breakpoints (frame, rad/frame)
BRK=[(0,0.16),(A(1)+14,0.16),(B(1),0.05),(A(2),0.28),(B(2),0.28),(A(3),0.14),(A(3)+95,0.14),(B(3),0.06),(A(4),0.12),(B(4),0.12),
     (A(7),0.12),(B(7),0.08),(A(8),0.05),(B(8),0.05),(A(9),0.11),(B(9),0.11),(A(10),0.035),(B(10),0.035),(A(11),0.15),(A(11)+80,0.15),(NF,0.07)]
ang=0.0; prev=None
for f,w in BRK:
    if prev is not None:
        pf,pw=prev
        if f>pf: ang+=(pw+w)/2*(f-pf) if f-pf>1 else pw
    SPIN.rotation_euler=(0,0,-ang); SPIN.keyframe_insert('rotation_euler',frame=f); prev=(f,w)
key(SPD,A(2),rot=(0,0,0)); key(SPD,B(2),rot=(0,0,-0.45*(B(2)-A(2))))
# speed lines + pressure dots + heat + gas (looping)
def pathpos(t):
    L=len(pts)-1; s=t*L; k=min(int(s),L-1); u=s-k
    return tuple(pts[k][j]*(1-u)+pts[k+1][j]*u for j in range(3))
for i,d in enumerate(dots):
    key(d,0,loc=pts[0]); f0=A(5)+40+i*5
    key(d,f0,loc=pts[0])
    for s in range(1,6): key(d,f0+s*6,loc=pathpos(s/5))
    key(d,f0+31,loc=pts[-1]); key(d,B(5),loc=pts[-1])
for i,(o,x) in enumerate(heat):
    per=24; f=A(7)+10+i*3
    while f<B(8):
        key(o,f,loc=(x,-0.02,0.5-abs(x)*0.4),scale=(1,1,0.3)); key(o,f+per-1,loc=(x,-0.02,0.95-abs(x)*0.4),scale=(1,1,1.2)); f+=per
for i,(o,x,z,side) in enumerate(gas):
    per=random.randint(22,32); f=A(8)+8+random.randint(0,20)
    while f<B(9):
        key(o,f,loc=(x*0.6,-0.023,z),scale=(0.3,0.3,0.3)); key(o,f+per-1,loc=(x+side*0.12,-0.06,z+0.04),scale=(1.4,1.4,1.4)); f+=per
for i,(o,x,y) in enumerate(esc):
    f=A(10)+55+i*4; key(o,0,loc=(x,y,0),scale=(0.0001,)*3); key(o,f-1,loc=(x,y,0),scale=(0.0001,)*3)
    key(o,f,loc=(x,y,0.0),scale=(0.5,0.5,0.5)); key(o,f+40,loc=(x*1.15,y*1.15,0.32),scale=(1.6,1.6,1.6)); key(o,f+41,scale=(0.0001,)*3)
PREF.keyframe_new_interpolation_type='BEZIER'
# plugs: hidden in shot 1 (drilled disc), present A3..shot10 then pop out sequentially
order=list(range(36)); random.shuffle(order)
for k,i in enumerate(order):
    p=PLUGS[i]; key(p,0,scale=(0.0001,)*3); key(p,A(3)-1,scale=(0.0001,)*3); key(p,A(3),scale=(1,1,1))
    f=A(10)+6+int(k*1.3); key(p,f,scale=(1,1,1),loc=(HOLES[i][0],HOLES[i][1],0)); key(p,f+3,scale=(1.3,1.3,1.3),loc=(HOLES[i][0],HOLES[i][1],0.05)); key(p,f+6,scale=(0.0001,)*3,loc=(HOLES[i][0],HOLES[i][1],0.12))
# pads clamp: open=-0.015 offset
def clamp(f,closed=True,d=4):
    for P,s in ((PO,-1),(PI,1)):
        key(P,f,loc=(0,s*0.015 if closed else 0,0)); key(P,f+d,loc=(0,0 if closed else s*0.015,0))
for P,s in ((PO,-1),(PI,1)): key(P,0,loc=(0,s*0.015,0))
clamp(A(1)+12); clamp(B(1)-1,False,1)
clamp(A(3)+95); clamp(B(3)-1,False,1)
for P,s in ((PO,-1),(PI,1)): key(P,A(4)+16,loc=(0,s*0.015,0)); key(P,A(4)+24,loc=(0,s*0.011,0)); key(P,B(4)-1,loc=(0,s*0.011,0))
for P,s in ((PO,-1),(PI,1)): key(P,A(7),loc=(0,0,0)); key(P,B(8)-1,loc=(0,0,0))
key(PO,A(9)+10,loc=(0,0,0)); key(PO,A(9)+30,loc=(0,-0.012,0)); key(PO,B(9)-1,loc=(0,-0.012,0))
key(PO,A(10),loc=(0,-0.015,0)); key(PI,A(10),loc=(0,0.015,0))
clamp(A(11)+70); 
# sparks flicker
key(SPARK,0,scale=(0.0001,)*3)
def sparks(a,b,big=1.0):
    for f in range(a,b,2): key(SPARK,f,scale=(big*random.uniform(0.7,1.3),)*3); key(SPARK,f+1,scale=(big*random.uniform(0.3,0.9),)*3)
    key(SPARK,b,scale=(0.0001,)*3)
sparks(A(1)+14,B(1)-2,1.2); sparks(A(3)+97,B(3)-2); sparks(A(7)+4,B(7)-2,0.8); sparks(A(11)+72,B(11)-2,1.0)
# disc heat glow
ekey(M_disc,0,0); ekey(M_disc,A(7)+5,0); ekey(M_disc,B(7)-5,1.2); ekey(M_disc,A(8)+6,0.45); ekey(M_disc,B(9),0.4); ekey(M_disc,A(10)+60,0.6); ekey(M_disc,A(11),0)
# disc + caliper assembly in shot 3
key(DISC,0,scale=(1,1,1)); key(DISC,A(3)-1,scale=(1,1,1)); key(DISC,A(3),scale=(0.05,0.05,0.05)); key(DISC,A(3)+12,scale=(1.1,1.1,1.1)); key(DISC,A(3)+17,scale=(1,1,1))
key(CAL,0,loc=(0.368,-0.32,0.368)); key(CAL,A(3)+30,loc=(0.368+1.2,-0.32,0.368+1.2)); key(CAL,A(3)+55,loc=(0.368,-0.32,0.368)); key(CAL,A(3)+29,loc=(0.368+1.2,-0.32,0.368+1.2))
# finger shot 4
key(FING,0,loc=(0,-0.75,0.03)); key(FING,A(4)+2,loc=(0,-0.75,0.03)); key(FING,A(4)+16,loc=(0,-0.385,0.03))
for k,f in enumerate(range(A(4)+18,B(4)-2,6)): key(FING,f,loc=(0,-0.385+(0.006 if k%2 else 0),0.03))
key(ARR_F,0,scale=(0.0001,)*3); show(ARR_F,A(4)+16,B(4)-1,1.0)
# hydraulic shot 5-6
key(LEVP,A(5),rot=(0,0,0)); key(LEVP,A(5)+28,rot=(0,0,0)); key(LEVP,A(5)+44,rot=(0,0.55,0)); key(LEVP,B(6)-1,rot=(0,0.55,0))
key(FING2,A(5),loc=(6.0,0,3.95)); key(FING2,A(5)+28,loc=(6.0,0,3.62)); key(FING2,A(5)+44,loc=(5.95,0,3.18))
key(SP,A(5)+30,loc=(0,0,0)); key(SP,A(5)+46,loc=(0,0,-0.26)); key(SP,B(6)-1,loc=(0,0,-0.26))
key(BP,0,loc=(0,0,0.03)); key(BP,A(5)+70,loc=(0,0,0.03)); key(BP,A(5)+82,loc=(0,0,0.0)); key(BP,B(6),loc=(0,0,0.0))
key(ARR_S,0,scale=(0.0001,)*3); show(ARR_S,A(5)+30,B(6)-1,1.0)
key(ARR_B,0,scale=(0.0001,)*3); key(ARR_B,A(6)+5,scale=(0.0001,)*3); key(ARR_B,A(6)+9,scale=(0.6,0.6,0.6)); key(ARR_B,A(6)+30,scale=(1.9,1.25,1.25)); key(ARR_B,A(6)+35,scale=(1.7,1.15,1.15))
key(HYD,A(6)+30,loc=(0,0,0)); key(HYD,A(6)+31,loc=(0.012,0,0.008)); key(HYD,A(6)+33,loc=(-0.01,0,0)); key(HYD,A(6)+36,loc=(0,0,0))
# falling plugs shot 11
for i,o in enumerate(fall):
    x=random.uniform(-0.5,0.5); y=-0.36; z0=random.uniform(0.0,0.5)
    key(o,0,loc=(x,y,z0),scale=(0.0001,)*3); key(o,A(11)-1,loc=(x,y,z0),scale=(0.0001,)*3)
    key(o,A(11),loc=(x,y,z0),scale=(1,1,1),rot=(math.pi/2,0,0)); key(o,A(11)+30+i*2,loc=(x+random.uniform(-0.2,0.2),y-0.3,-1.43),rot=(math.pi/2+random.uniform(2,6),random.uniform(0,3),0))
def lk(l,f,e): l.data.energy=e; l.data.keyframe_insert('energy',frame=f)
lk(spot,A(8)-1,40); lk(spot,A(8),8); lk(spot,A(10)-1,8); lk(spot,A(10),40)
lk(key_l,A(8)-1,420); lk(key_l,A(8),220); lk(key_l,A(10)-1,220); lk(key_l,A(10),420)
# ---------------------------------------------------------------- visibility
WG=[(0,A(5)),(A(7),NF)]
vis(SPD,[(A(2),B(2))]); vis(FILM,[(A(9)+20,B(9))])
vis(GAS,[(A(8),B(9))]); vis(DROPS,[(A(8),A(10)+40)]); vis(ESC,[(A(10),B(10))]); vis(FING,[(A(4),B(4))]); vis(ARR_F,[(A(4),B(4))]); vis(FALL,[(A(11),NF)])
vis(GHOST,[(A(8),A(10))]); vis(CALBODY,[(0,B(1)),(A(3),A(5)),(A(7),A(8)),(A(10),NF)])
vis(DISC,[(0,B(1)),(A(3),A(5)),(A(7),NF)]); vis(CAL,[(0,B(1)),(A(3),A(5)),(A(7),NF)])
for g in (WROOT,FORK): vis(g,WG)
vis(HYD,[(A(5),A(7))]); vis(HEAT,[(A(7),B(7))])
for l in (key_l,rim_l,fill_l,spot): vis(l,WG)
for l in (hl1,hl2): vis(l,[(A(5),A(7))])
# ---------------------------------------------------------------- cameras
C=(0.37,-0.33,0.37)
CAMS={
1:((1.15,-1.75,0.85),(0.7,-1.2,0.55),(0.25,-0.32,0.22),C,32),
2:((-1.6,-5.2,0.9),(-0.7,-4.4,0.6),(0,0,0.25),(0,0,0.15),32),
3:((1.8,-3.6,1.4),(1.0,-2.5,0.85),(0.1,-0.3,0.2),(0.2,-0.3,0.25),32),
4:((1.7,-1.7,1.25),(1.3,-1.35,1.0),(0.33,-0.5,0.37),(0.35,-0.45,0.37),35),
5:((6.05,-4.7,2.0),(5.95,-4.1,1.85),(6.0,0,1.9),(6.0,0,1.85),32),
6:((7.0,-2.5,1.0),(6.75,-1.9,0.8),(6.45,0,0.62),(6.5,0,0.6),35),
7:((-1.3,-2.7,0.1),(-0.7,-2.1,0.3),(0.1,-0.3,0.15),(0.15,-0.3,0.2),32),
8:((0.98,-0.66,-0.22),(0.84,-0.58,-0.1),C,C,40),
9:((0.78,-0.78,-0.06),(0.7,-0.66,0.02),C,C,42),
10:((-1.1,-2.1,0.55),(0.95,-1.9,0.7),(0,-0.32,0.05),(0.05,-0.32,0.1),32),
11:((0.2,-2.5,0.35),(1.15,-1.75,0.85),(0,-0.32,0.0),(0.25,-0.32,0.22),32)}
for n,(p0,p1,t0,t1,L) in CAMS.items():
    LENS[n]=L; shot(n,p0,p1,t0,t1,L,mid=(A(10)+70,(0.0,-2.3,0.95)) if n==10 else None)
shake(A(1)+14,0.03); shake(A(3)+97,0.025); shake(A(6)+30,0.03); shake(A(11)+72,0.025)
cam_d.dof.use_dof=False
# ---------------------------------------------------------------- labels
Y=(1,0.85,0.15); WH=(1,1,1); RD=(1,0.25,0.15); CY=(0.3,0.95,1); OR=(1,0.55,0.1)
hud('H_stop','HENTIKAN!',2,0.5,0.15,RD,A(2)+50,B(2)-1)
hud('H_kencang','BERPUTAR KENCANG',2,0.33,0.09,WH,A(2)+8,B(2)-1)
label('L_disc','CAKRAM BAJA',(-0.1,-0.75,-0.75),0.12,WH,A(3)+16,B(3)-1)
label('L_pad','KAMPAS REM',(0.15,-0.6,0.95),0.1,Y,A(3)+70,B(3)-1)
hud('H_lemah','TERLALU LEMAH',4,0.5,0.1,RD,A(4)+20,B(4)-1)
label('L_tuas','TUAS',(5.3,-0.3,3.65),0.14,WH,A(5)+5,B(5)-1)
label('L_spk','PISTON KECIL',(6.25,-0.3,2.6),0.14,Y,A(5)+30,B(5)-1)
label('L_oil','MINYAK REM',(5.15,-0.3,1.45),0.14,CY,A(5)+60,B(5)-1)
label('L_bpk','PISTON BESAR',(6.45,-0.3,0.05),0.14,OR,A(5)+80,B(5)-1)
hud('H_berlipat','GAYA BERLIPAT',6,0.52,0.1,RD,A(6)+30,B(6)-1)
hud('H_luas','PISTON LEBIH LUAS',6,0.36,0.065,WH,A(6)+5,B(6)-1)
hud('H_laju','LAJU MOTOR',7,0.56,0.08,WH,A(7)+8,B(7)-1)
hud('H_panas','JADI PANAS!',7,0.4,0.11,OR,A(7)+40,B(7)-1)
hud('H_gas','GAS',8,0.62,0.11,WH,A(8)+30,B(8)-1,d=0.25)
hud('H_air','+ AIR',8,0.48,0.1,CY,A(8)+55,B(8)-1,d=0.25)
hud('H_jebak','TERJEBAK',8,-0.38,0.1,Y,A(8)+75,B(8)-1,d=0.25)
hud('H_layang','KAMPAS MELAYANG',9,0.55,0.075,CY,A(9)+25,B(9)-1,d=0.25)
hud('H_lemah2','CENGKERAMAN',9,0.4,0.08,RD,A(9)+60,B(9)-1,d=0.25)
hud('H_lemah3','MELEMAH',9,0.27,0.08,RD,A(9)+60,B(9)-1,d=0.25)
hud('H_keluar','JALAN KELUAR',10,0.55,0.1,Y,A(10)+50,B(10)-1)
hud('H_gak','GAS · AIR · KOTORAN',10,0.4,0.06,WH,A(10)+80,B(10)-1)
hud('H_ringan','LEBIH RINGAN',11,0.55,0.1,CY,A(11)+8,A(11)+68)
hud('H_gigit','TETAP MENGGIGIT',11,0.55,0.085,Y,A(11)+75,B(11)-1)
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=BASE+'/blender/project.blend')
print('BUILD OK frames',NF)
