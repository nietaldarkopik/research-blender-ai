# Shot builder: Dinamo sepeda — 11 kalimat = 11 shot
import bpy, bmesh, sys, math, json, random
BASE='C:/Videos/FaktaUnik/2026-11-21_dinamo-sepeda'
sys.path.insert(0, BASE+'/blender')
import importlib, lib; importlib.reload(lib)
from lib import *
from mathutils import Vector
random.seed(21)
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
bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.03,0.04,0.08,1); bg.inputs[1].default_value=1.0
PREF=bpy.context.preferences.edit
def LIN(on=True): PREF.keyframe_new_interpolation_type='LINEAR' if on else 'BEZIER'

INK=mat('ink',(0,0,0),1.0,emit=(0,0,0),es=0); INK.use_backface_culling=True
def ink(o, t=0.01):
    if len(o.data.materials)==0: return o
    idx=len(o.data.materials); o.data.materials.append(INK)
    s=o.modifiers.new('ink','SOLIDIFY'); s.thickness=t; s.offset=1.0; s.use_flip_normals=True; s.material_offset=idx; s.use_rim=False
    return o
def emat(name,col,es): return mat(name,col,0.5,emit=col,es=es)
def ekey(m,f,es):
    i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value=es; i.keyframe_insert('default_value',frame=f)
def ghost(name,col,a=0.28):
    m=mat(name,col,0.25,emit=col,es=0.15,alpha=a,metal=0.2); m.use_backface_culling=False
    try: m.use_transparency_overlap=True
    except Exception: pass
    return m

CAM=None
def face_cam(o):
    c=o.constraints.new('TRACK_TO'); c.target=CAM; c.track_axis='TRACK_Z'; c.up_axis='UP_Y'
def plate_m(): return mat('lbl_plate',(0.03,0.03,0.05),0.6)
def label(name,txt,loc,size,col,on,off,parent=None):
    r=empty(name,loc,parent); face_cam(r)
    text(name+'_t',txt,size,(0,0,0.01),rot=(0,0,0),m=emat(name+'_m',col,1.6),parent=r,extrude=size*0.08,bev=size*0.02)
    w=len(txt)*size*0.62+size*0.6
    box(name+'_pl',(w,size*1.45,size*0.05),(0,0,-size*0.04),plate_m(),r,bev=size*0.2)
    show(r,on,off,1.0); return r
LENS={}
def hud(name,txt,n,yfrac,sfrac,col,on,off,d=1.0,xfrac=0.0):
    h=18.0/LENS[n]*d; r=empty(name,(xfrac*h,yfrac*h,-d)); r.parent=CAM; size=sfrac*h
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
def carc(name,R,frac,rad,col,loc,parent=None,rot=(0,0,0),es=3):
    """curved arrow in local XZ plane, CCW, arrow head at end"""
    r=empty(name,loc,parent); r.rotation_euler=rot; m=emat(name+'_m',col,es)
    cu=bpy.data.curves.new(name+'_c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=3
    sp=cu.splines.new('POLY'); N=40; sp.points.add(N-1); a1=2*math.pi*frac
    for j in range(N):
        a=a1*j/(N-1); sp.points[j].co=(R*math.cos(a),0,R*math.sin(a),1)
    o=bpy.data.objects.new(name+'_arc',cu); cu.materials.append(m); link(o,r)
    me=bpy.data.meshes.new(name+'_h'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=rad*2.8,radius2=0,depth=rad*6); bm.to_mesh(me); bm.free()
    h=bpy.data.objects.new(name+'_hd',me); h.location=(R*math.cos(a1),0,R*math.sin(a1)); h.rotation_euler=(0,-a1,0); link(h,r); h.data.materials.append(m)
    return r
def prism(name,pts,depth,m,parent=None,loc=(0,0,0)):
    """2D polygon in XZ extruded along Y (centered)"""
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    f=[bm.verts.new((x,-depth/2,z)) for x,z in pts]; b=[bm.verts.new((x,depth/2,z)) for x,z in pts]
    n=len(pts); bm.faces.new(f[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new([f[i],f[(i+1)%n],b[(i+1)%n],b[i]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); o.location=loc; link(o,parent); setmat(o,m); return o
def lathe(name,prof,m,parent=None,loc=(0,0,0),seg=96,sign=1):
    """closed profile [(r,y)] spun around local Y"""
    me=bpy.data.meshes.new(name); bm=bmesh.new(); rings=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        rings.append([bm.verts.new((r*math.cos(a),sign*y,r*math.sin(a))) for r,y in prof])
    n=len(prof)
    for i in range(seg):
        R0=rings[i]; R1=rings[(i+1)%seg]
        for j in range(n): bm.faces.new([R0[j],R0[(j+1)%n],R1[(j+1)%n],R1[j]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); o.location=loc; link(o,parent); setmat(o,m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def arcblock(name,ri,ro,a0,a1,depth,m,parent=None,n=16):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); R=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n; c,sn=math.cos(a),math.sin(a)
        R.append([bm.verts.new((r*c,y,r*sn)) for r,y in ((ri,-depth/2),(ro,-depth/2),(ro,depth/2),(ri,depth/2))])
    for i in range(n):
        for j in range(4): bm.faces.new([R[i][j],R[i][(j+1)%4],R[i+1][(j+1)%4],R[i+1][j]])
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); link(o,parent); setmat(o,m); return o
def helix(name,R,turns,wire,m,parent=None,loc=(0,0,0)):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=wire; cu.bevel_resolution=3
    sp=cu.splines.new('POLY'); N=int(turns*24); sp.points.add(N-1)
    for j in range(N):
        t=j/(N-1); a=2*math.pi*turns*t; sp.points[j].co=(R*math.cos(a),-t,R*math.sin(a),1)
    o=bpy.data.objects.new(name,cu); cu.materials.append(m); o.location=loc; link(o,parent); return o
def wheel(name,R,loc,parent=None):
    root=empty(name,loc,parent); sp=empty(name+'_spin',(0,0,0),root)
    M_tire=mat('tire',(0.04,0.04,0.045),0.85); M_rim=mat('rim',(0.75,0.76,0.8),0.3,metal=0.7); M_red=emat('rim_red',(0.95,0.25,0.1),0.8)
    bpy.ops.mesh.primitive_torus_add(major_radius=R*0.82,minor_radius=R*0.17,major_segments=64,minor_segments=16,rotation=(math.pi/2,0,0))
    t=bpy.context.active_object; t.name=name+'_tire'; setmat(t,M_tire); smooth(t); t.parent=sp; t.location=(0,0,0); ink(t,0.015)
    bpy.ops.mesh.primitive_torus_add(major_radius=R*0.64,minor_radius=R*0.05,major_segments=64,minor_segments=10,rotation=(math.pi/2,0,0))
    rm=bpy.context.active_object; rm.name=name+'_rim'; setmat(rm,M_rim); smooth(rm); rm.parent=sp; rm.location=(0,0,0); ink(rm,0.008)
    for i in range(5):
        a=2*math.pi*i/5
        ink(box(name+'_sp%d'%i,(R*0.62,R*0.07,R*0.09),(R*0.31*math.cos(a),-0.0,R*0.31*math.sin(a)),M_red if i==0 else M_rim,sp,bev=0.01,rot=(0,-a,0)),0.006)
    ink(cyl(name+'_hub',R*0.14,R*0.3,(0,0,0),M_rim,sp,rot=(math.pi/2,0,0),seg=24),0.006)
    return root,sp
def spin_track(o,speed_fn,f0,f1,step=4,axis=1,sign=1):
    """speed_fn(frame)->rev/s ; integrates rotation; linear keys"""
    LIN(True); ang=0.0
    for f in range(f0,f1+1):
        if (f-f0)%step==0 or f==f1:
            r=list(o.rotation_euler); r[axis]=sign*ang; o.rotation_euler=r; o.keyframe_insert('rotation_euler',index=axis,frame=f)
        ang+=2*math.pi*speed_fn(f)/30.0
    LIN(False)

# ---------------------------------------------------------------- camera
cam_d=bpy.data.cameras.new('cam'); CAM=bpy.data.objects.new('cam',cam_d); link(CAM)
rig=empty('cam_rig'); CAM.parent=rig
tgt=empty('cam_tgt'); tc=CAM.constraints.new('TRACK_TO'); tc.target=tgt; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
sc.camera=CAM; cam_d.clip_start=0.02; cam_d.clip_end=200
def shot(n,p0,p1,t0,t1,lens=35,mid=None):
    a,b=S[n]; LENS[n]=lens
    key(CAM,a,loc=p0); key(tgt,a,loc=t0)
    if mid: key(CAM,mid[0],loc=mid[1])
    key(CAM,b-1,loc=p1); key(tgt,b-1,loc=t1)
    cam_d.lens=lens; cam_d.keyframe_insert('lens',frame=a); cam_d.keyframe_insert('lens',frame=b-1)
def shake(f,amp=0.03,n=7):
    key(rig,f-1,loc=(0,0,0))
    for i in range(n):
        d=amp*(1-i/n); key(rig,f+i,loc=(random.uniform(-d,d),random.uniform(-d,d),random.uniform(-d,d)))
    key(rig,f+n,loc=(0,0,0))


# ======================================================================= helpers (dinamo)
def SHOTOF(f):
    for n in S:
        if S[n][0]<=f<S[n][1]: return n
    return len(S)
def u(f,n): a,b=S[n]; return (f-a)/max(1,(b-a))
def lathe_z(name,prof,m,parent=None,loc=(0,0,0),seg=64):
    """closed profile [(r,z)] spun around local Z"""
    me=bpy.data.meshes.new(name); bm=bmesh.new(); rings=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        rings.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in prof])
    n=len(prof)
    for i in range(seg):
        R0=rings[i]; R1=rings[(i+1)%seg]
        for j in range(n): bm.faces.new([R0[j],R0[(j+1)%n],R1[(j+1)%n],R1[j]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); o.location=loc; link(o,parent); setmat(o,m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def polycurve(name,pts,rad,m,parent=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=3
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for j,p in enumerate(pts): sp.points[j].co=(*p,1)
    sp.use_endpoint_u=True; sp.order_u=min(4,len(pts))
    o=bpy.data.objects.new(name,cu); cu.materials.append(m); link(o,parent); return o
def coil(name,R,turns,length,wire,m,parent=None,axis='Z',loc=(0,0,0)):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=wire; cu.bevel_resolution=2
    sp=cu.splines.new('POLY'); N=int(turns*20); sp.points.add(N-1)
    for j in range(N):
        t=j/(N-1); a=2*math.pi*turns*t; h=-length/2+length*t
        p=(R*math.cos(a),R*math.sin(a),h) if axis=='Z' else (h,R*math.cos(a),R*math.sin(a))
        sp.points[j].co=(*p,1)
    o=bpy.data.objects.new(name,cu); cu.materials.append(m); o.location=loc; link(o,parent); return o
def vis(o,ranges):
    """hide_render keys: visible only inside [a,b) ranges (recursive)"""
    obs=[o]+list(o.children_recursive)
    for ob in obs:
        prev=None
        for f in range(0,NF):
            v=not any(a<=f<b for a,b in ranges)
            if v!=prev:
                ob.hide_render=v; ob.keyframe_insert('hide_render',frame=f); prev=v
def ekey_fn(m,fn,f0,f1,step=2):
    for f in range(f0,f1+1,step): ekey(m,f,fn(f))
def wedge(name,r,a0,a1,h,m,parent=None,n=8):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    pts=[(0,0)]+[(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    bot=[bm.verts.new((x,y,-h/2)) for x,y in pts]; top=[bm.verts.new((x,y,h/2)) for x,y in pts]
    k=len(pts); bm.faces.new(bot[::-1]); bm.faces.new(top)
    for i in range(k): bm.faces.new([bot[i],bot[(i+1)%k],top[(i+1)%k],top[i]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); link(o,parent); setmat(o,m); return o

# ----------------------------------------------------------------------- materials
M_tire=mat('tire',(0.05,0.045,0.045),0.85); M_tan=mat('tan',(0.55,0.36,0.18),0.8)
M_chrome=mat('chrome',(0.85,0.86,0.9),0.18,metal=0.95); M_steel=mat('steel',(0.7,0.72,0.76),0.3,metal=0.85)
M_dark=mat('dark',(0.08,0.08,0.1),0.45,metal=0.4); M_frame=mat('frame',(0.05,0.32,0.55),0.35,metal=0.3)
M_cu=mat('copper',(0.95,0.45,0.18),0.3,metal=0.9,emit=(1,0.4,0.1),es=0.15)
M_N=mat('magN',(0.9,0.12,0.12),0.4,emit=(1,0.1,0.1),es=0.4); M_S=mat('magS',(0.12,0.3,0.95),0.4,emit=(0.1,0.3,1),es=0.4)
M_lens=emat('lens',(1.0,0.85,0.5),12.0); M_beam=mat('beam',(0,0,0),0.5,emit=(1,0.8,0.45),es=1.0,alpha=0.18); M_beam.use_backface_culling=False
M_bulb=emat('bulb',(1.0,0.8,0.35),0.2); M_bulb2=emat('bulb2',(1.0,0.8,0.35),0.2)
M_wire=mat('wire',(0.9,0.15,0.12),0.5); M_spark=emat('spark',(1.0,0.95,0.3),6)
M_ridge=mat('ridge',(0.75,0.77,0.8),0.3,metal=0.85,emit=(0.3,1.0,0.4),es=0.0)
M_gh=ghost('ghost',(0.55,0.8,1.0),0.12)

# ----------------------------------------------------------------------- environment (night road)
ENV=empty('ENV')
box('sky',(120,0.1,50),(0,9,5),mat('sky',(0.01,0.015,0.04),0.9,emit=(0.02,0.035,0.09),es=1.0),ENV,bev=0)
for i in range(70):
    sphere('star%d'%i,random.uniform(0.02,0.05),(random.uniform(-30,30),8.8,random.uniform(1,16)),m=emat('star',(1,1,0.95),5),parent=ENV,seg=6,ring=4)
box('road',(120,30,0.1),(0,0,-1.7),mat('asphalt',(0.06,0.06,0.07),0.9),ENV,bev=0)
DASH=empty('DASH',(0,0,0))
M_dash=mat('dash',(0.9,0.85,0.6),0.6,emit=(0.9,0.85,0.6),es=0.25)
for i in range(-20,140): box('dash%d'%i,(1.0,0.18,0.02),(i*2.0,-1.6,-1.64),M_dash,DASH,bev=0)
DAY=empty('DAY')
box('sky_day',(120,0.1,50),(0,8.6,5),mat('skyday',(0.3,0.55,0.95),0.9,emit=(0.3,0.58,1.0),es=0.55),DAY,bev=0)
sphere('sun',0.9,(5,8.4,5.5),m=emat('sunm',(1,0.95,0.7),8),parent=DAY)

LIGHTSETS={}
def set_lights(ox,oz=0.0,tag='',kE=520):
    k=light('key'+tag,'AREA',(ox-3,-4.5,oz+3.6),kE,(1,0.88,0.75),3.0,shadow=False); aim(k,(ox,0,oz))
    r=light('rim'+tag,'AREA',(ox+3,2.2,oz+2.8),480,(0.45,0.65,1.0),2.5,shadow=False); aim(r,(ox,0,oz))
    f=light('fill'+tag,'AREA',(ox+2.6,-4.2,oz-0.6),160,(0.75,0.85,1.0),3,shadow=False); aim(f,(ox,0,oz))
    LIGHTSETS[tag]=[k,r,f]
set_lights(0,0.6,'_bike'); set_lights(-14,0.2,'_phys'); set_lights(14,0.0,'_cut')
SUNL=light('sunlight','SUN',(0,-5,8),4.0,(1,0.95,0.85),0.5,rot=(math.radians(50),0,math.radians(-30)),shadow=False)
LIGHTSETS['_day']=[SUNL]

# ----------------------------------------------------------------------- speed curves
def WSPD(f):
    n=SHOTOF(f); x=u(f,n)
    if n==1: return 2.0
    if n in (2,3,4): return 1.5
    if n==5: return 0.35
    if n==6: return 1.0
    if n==7: return 0.04
    if n==8: return 1.0
    if n==9: return 1.5
    if n==10: return 0.4+2.2*min(1,x/0.8)
    if n==11:
        if x<0.12: return 1.5
        if x<0.45: return 1.5*(1-(x-0.12)/0.33)
        if x<0.9: return 0.0
        return 1.2*(x-0.9)/0.1
    return 1.0
ENG_ON=A(6)+28; ENG_OFF=A(9)+30
def ENGAGED(f): return not (A(5)<=f<ENG_ON or ENG_OFF<=f<A(10))
def RSPD(f):
    if not ENGAGED(f): return 0.0
    n=SHOTOF(f)
    if n==8 and u(f,n)<0.42: return 0.0      # slipping (smooth roller)
    return min(1.1,24*WSPD(f))
def LAMP(f):
    n=SHOTOF(f); w=WSPD(f)
    if n==2: return 0.0
    if n==5: return 0.5+0.4*math.sin(f*0.9)
    if not ENGAGED(f) or RSPD(f)==0: return 0.0
    if n==7: return 3.0
    if n==10: return 1.0+15*min(1,(w-0.4)/2.2)
    return 14*min(1,w/1.5)

# ----------------------------------------------------------------------- BIKE (origin)
WR=1.5; TH=math.radians(55)
BIKE=empty('BIKE'); WHL=empty('WHEEL',(0,0,0),BIKE); WSP=empty('WSPIN',(0,0,0),WHL)
bpy.ops.mesh.primitive_torus_add(major_radius=WR,minor_radius=0.15,major_segments=96,minor_segments=20,rotation=(math.pi/2,0,0))
t=bpy.context.active_object; t.name='tire'; setmat(t,M_tan); smooth(t); t.parent=WSP; ink(t,0.012)
for k2 in range(48):   # tread blocks
    a=2*math.pi*k2/48; box('tread%d'%k2,(0.06,0.2,0.05),((WR+0.145)*math.cos(a),0,(WR+0.145)*math.sin(a)),M_tire,WSP,bev=0.01,rot=(0,-a+math.pi/2,0))
bpy.ops.mesh.primitive_torus_add(major_radius=1.32,minor_radius=0.05,major_segments=96,minor_segments=10,rotation=(math.pi/2,0,0))
rm=bpy.context.active_object; rm.name='rim'; setmat(rm,M_chrome); smooth(rm); rm.parent=WSP; ink(rm,0.006)
for k2 in range(24):
    a=2*math.pi*k2/24; y=0.05 if k2%2 else -0.05
    p0=Vector((0.09*math.cos(a),y,0.09*math.sin(a))); p1=Vector((1.3*math.cos(a+0.25),0,1.3*math.sin(a+0.25)))
    mid=(p0+p1)/2; d=p1-p0
    s=cyl('spoke%d'%k2,0.008,d.length,tuple(mid),M_steel,WSP,seg=6); s.rotation_euler=d.to_track_quat('Z','Y').to_euler()
cyl('hub',0.11,0.36,(0,0,0),M_chrome,WSP,rot=(math.pi/2,0,0),seg=32,bev=0.01)
MARK=box('tiremark',(0.16,0.04,0.08),(0,-0.16,WR),emat('markw',(1,1,1),3),WSP,bev=0.01)   # white marker on sidewall
# fork + frame
for yy in (-0.28,0.28):
    p0=Vector((0,yy,0)); p1=Vector((-0.45,yy,2.1)); d=p1-p0
    f_=cyl('fork%d'%(yy>0),0.055,d.length,tuple((p0+p1)/2),M_frame,BIKE,seg=24); f_.rotation_euler=d.to_track_quat('Z','Y').to_euler(); ink(f_,0.008)
cyl('axle',0.03,0.7,(0,0,0),M_steel,BIKE,rot=(math.pi/2,0,0),seg=12)
ink(box('crown',(0.3,0.75,0.16),(-0.45,0,2.15),M_frame,BIKE,bev=0.04),0.008)
p0=Vector((-0.45,0,2.15)); p1=Vector((-0.8,0,3.6)); d=p1-p0
ht=cyl('headtube',0.08,d.length,tuple((p0+p1)/2),M_frame,BIKE,seg=24); ht.rotation_euler=d.to_track_quat('Z','Y').to_euler(); ink(ht,0.008)
p0=Vector((-0.6,0,2.9)); p1=Vector((-6,0,2.2)); d=p1-p0
dt=cyl('downtube',0.075,d.length,tuple((p0+p1)/2),M_frame,BIKE,seg=24); dt.rotation_euler=d.to_track_quat('Z','Y').to_euler(); ink(dt,0.008)
p0=Vector((-0.75,0,3.45)); p1=Vector((-6,0,3.5)); d=p1-p0
tt=cyl('toptube',0.07,d.length,tuple((p0+p1)/2),M_frame,BIKE,seg=24); tt.rotation_euler=d.to_track_quat('Z','Y').to_euler(); ink(tt,0.008)
# mudguard
mg=bpy.data.curves.new('mudguard','CURVE'); mg.dimensions='3D'; mg.bevel_depth=0.0; mg.extrude=0.0
# headlamp (classic round chrome)
LAMPO=empty('LAMP',(0.15,0,2.45),BIKE)
ink(lathe_z('lampbody',[(0.0,-0.25),(0.2,-0.22),(0.24,0.05),(0.26,0.2),(0.0,0.2)],M_chrome,LAMPO),0.006)
LAMPO.rotation_euler=(0,math.pi/2,0)
cyl('lens',0.235,0.03,(0,0,0.21),M_lens,LAMPO,seg=48)
torus=bpy.ops.mesh.primitive_torus_add(major_radius=0.25,minor_radius=0.025,major_segments=48,minor_segments=8,location=(0,0,0.21))
bz=bpy.context.active_object; bz.name='bezel'; setmat(bz,M_chrome); bz.parent=LAMPO; bz.location=(0,0,0.21)
box('lampbracket',(0.6,0.08,0.06),(-0.15,0,2.25),M_steel,BIKE,bev=0.01)
BEAM=empty('BEAM',(0.42,0,2.45),BIKE)
bm_=lathe_z('beam',[(0.22,0.0),(1.6,5.0),(1.58,5.0),(0.21,0.0)],M_beam,BEAM,seg=48); BEAM.rotation_euler=(0,math.pi/2,0)
LAMPL=light('lamplight','SPOT',(0.5,0,2.45),0,(1,0.85,0.55),0.2,rot=(0,math.pi/2,0),shadow=False)
LAMPL.data.spot_size=math.radians(60); LAMPL.rotation_euler=(0,math.radians(-80),0)
# bottle dynamo (hero) — DYNP pivot -> DYN (local Z = radial axis, origin = roller centre)
RC=WR; RY=-(0.15+0.06)
DYNP=empty('DYNPIV',(RC*math.cos(TH),RY,RC*math.sin(TH)),BIKE); DYNP.rotation_euler=(0,math.pi/2-TH,0)
DYN=empty('DYN',(0,0,0),DYNP)
body=lathe_z('dyn_body',[(0.0,-0.75),(0.085,-0.75),(0.105,-0.7),(0.11,-0.42),(0.095,-0.2),(0.05,-0.13),(0.035,-0.1),(0.0,-0.1)],M_chrome,DYN); ink(body,0.006)
lathe_z('dyn_band',[(0.111,-0.55),(0.116,-0.55),(0.116,-0.45),(0.111,-0.45)],M_dark,DYN)
lathe_z('dyn_cap',[(0.0,-0.82),(0.07,-0.82),(0.09,-0.75),(0.0,-0.75)],mat('capred',(0.8,0.1,0.08),0.4),DYN)
ROL=empty('ROLLER',(0,0,0),DYN)
cyl('rol_core',0.05,0.12,(0,0,0),M_dark,ROL,seg=32)
for k2 in range(12):
    a=2*math.pi*k2/12
    box('ridge%d'%k2,(0.022,0.022,0.12),(0.05*math.cos(a),0.05*math.sin(a),0),M_ridge,ROL,bev=0.006,rot=(0,0,a+math.pi/4))
box('rolmark',(0.03,0.03,0.125),(0.058,0,0),emat('rolred',(1,0.15,0.1),3),ROL,bev=0.005)
SLEEVE=cyl('smooth_sleeve',0.064,0.125,(0,0,0),mat('sleeve',(0.6,0.62,0.66),0.15,metal=0.9),DYN,seg=32)
# bracket + spring to fork
p0=Vector((0.5,-0.3,0.85)); p1=Vector((-0.22,-0.3,1.0)); d=p1-p0
br=box('dyn_bracket',(d.length,0.06,0.07),tuple((p0+p1)/2),M_steel,BIKE,bev=0.01); br.rotation_euler=(0,-math.atan2(d.z,d.x),0)
SPR=coil('dyn_spring',0.025,7,0.25,0.006,mat('springm',(0.3,0.9,0.4),0.35,metal=0.6,emit=(0.2,1,0.3),es=0.3),BIKE,axis='X',loc=(0.25,-0.36,0.98))
polycurve('dyn_wire',[(0.45,-0.25,0.8),(0.3,-0.45,1.3),(0.1,-0.3,2.0),(0.0,-0.05,2.4)],0.012,M_wire,BIKE)
# hub magnet ghost (shot 5 demo)
HUBM=empty('HUBMAG',(0,-0.5,0),WSP)
for k2 in range(4):
    wedge('hm%d'%k2,0.32,k2*math.pi/2,(k2+1)*math.pi/2,0.12,M_N if k2%2 else M_S,HUBM).rotation_euler=(math.pi/2,0,0)
HUBC=coil('hubcoil',0.4,10,0.3,0.018,M_cu,None,axis='X',loc=(0,-0.5,0)); HUBC.rotation_euler=(0,0,math.pi/2)
vis(HUBM,[S[5]]); vis(HUBC,[S[5]])
# traffic light (shot 11)
TL_=empty('TRAFFIC',(6.0,2.5,0))
cyl('tl_pole',0.08,5.5,(0,0,1.05),M_dark,TL_,seg=16)
box('tl_box',(0.5,0.4,1.4),(0,-0.1,3.6),M_dark,TL_,bev=0.05)
for k2,(c,e) in enumerate((((1,0.1,0.05),8),((0.3,0.25,0.05),0.2),((0.05,0.3,0.1),0.2))):
    cyl('tl_l%d'%k2,0.15,0.06,(0,-0.32,4.05-k2*0.45),emat('tl%d'%k2,c,e),TL_,rot=(math.pi/2,0,0),seg=24)
vis(TL_,[S[11]])

# animate wheel / roller / dashes / lamp
LIN(True); ang=0.0; rang=0.0; dist=0.0
for f in range(0,NF+1):
    if f%2==0 or f==NF:
        WSP.rotation_euler=(0,ang,0); WSP.keyframe_insert('rotation_euler',index=1,frame=f)
        ROL.rotation_euler=(0,0,rang); ROL.keyframe_insert('rotation_euler',index=2,frame=f)
        DASH.location=(-dist,0,0); DASH.keyframe_insert('location',index=0,frame=f)
    w=WSPD(f); ang+=2*math.pi*w/30; rang+=2*math.pi*RSPD(f)/30; dist+=2*math.pi*(WR+0.15)*w/30
LIN(False)
for f in range(0,NF,2):
    L=LAMP(f); ekey(M_lens,f,0.3+L); ekey(M_beam,f,0.08*L)
    ai=M_beam.node_tree.nodes['Principled BSDF'].inputs['Alpha']; ai.default_value=0.2*min(1,L/5); ai.keyframe_insert('default_value',frame=f)
    LAMPL.data.energy=60*L; LAMPL.data.keyframe_insert('energy',frame=f)
# engage / disengage swing (pivot slides out along -Y and tilts)
def eng(f,on):
    key(DYN,f,loc=(0,0,0) if on else (0,-0.32,-0.05),rot=(0,0,0) if on else (math.radians(-14),0,0))
eng(0,True); eng(A(5),True); eng(A(5)+1,False); eng(ENG_ON-12,False); eng(ENG_ON,True)
eng(ENG_OFF-1,True); eng(ENG_OFF+12,False); eng(A(10)-1,False); eng(A(10),True)
# sleeve: visible early in shot 8 (slip demo), shrinks away at 42%
f8=A(8)+int(0.42*(B(8)-A(8)))
key(SLEEVE,0,scale=0.0001); key(SLEEVE,A(8)-1,scale=0.0001); key(SLEEVE,A(8),scale=1.0); key(SLEEVE,f8-4,scale=1.0); key(SLEEVE,f8+2,scale=(1.3,1.3,0.0001)); key(SLEEVE,f8+3,scale=0.0001)
ekey(M_ridge,0,0.0); ekey(M_ridge,f8,0.0); ekey(M_ridge,f8+4,2.5); ekey(M_ridge,B(8),2.5); ekey(M_ridge,B(8)+2,0.0)
vis(DAY,[(A(9),B(9))])

# ----------------------------------------------------------------------- PHYS set (X=-14): magnet + coil demo
PX=-14.0; PH=empty('PHYS',(PX,0,0))
coil('ph_coil',0.42,14,1.3,0.035,M_cu,PH,axis='X')
cyl('ph_core_ghost',0.38,1.4,(0,0,0),M_gh,PH,rot=(0,math.pi/2,0),seg=32)
box('ph_base',(2.6,1.2,0.12),(0.3,0,-0.6),mat('wood',(0.45,0.28,0.15),0.7),PH,bev=0.03)
for yy in (-0.3,0.3): box('ph_stand%d'%(yy>0),(0.1,0.1,0.5),(0.0+yy*2,0,-0.3),M_dark,PH,bev=0.01)
BULB=empty('BULB',(0.15,0,0.75),PH)
sphere('bulb_glass',0.26,(0,0,0.25),m=M_bulb,parent=BULB)
cyl('bulb_base',0.13,0.25,(0,0,-0.08),M_steel,BULB,seg=24)
polycurve('ph_wire1',[(0.62,0.05,0.4),(0.6,0,0.7),(0.25,0,0.62)],0.015,M_wire,PH)
polycurve('ph_wire2',[(-0.62,-0.05,0.4),(-0.4,0,0.75),(0.05,0,0.62)],0.015,M_wire,PH)
MAG=empty('BARMAG',(-1.9,0,0),PH)
box('magN',(0.6,0.3,0.3),(0.3,0,0),M_N,MAG,bev=0.03); box('magS',(0.6,0.3,0.3),(-0.3,0,0),M_S,MAG,bev=0.03)
text('tN','N',0.2,(0.3,-0.16,0),rot=(math.pi/2,0,0),m=emat('wt',(1,1,1),2),parent=MAG,extrude=0.01)
text('tS','S',0.2,(-0.3,-0.16,0),rot=(math.pi/2,0,0),m=emat('wt',(1,1,1),2),parent=MAG,extrude=0.01)
a3,b3=S[3]
def magx(f):
    x=(f-a3)/(b3-a3); return -1.9+1.5*(0.5-0.5*math.cos(2*math.pi*2*x))
prev=magx(a3)
for f in range(a3,b3+1,2):
    MAG.location=(magx(f),0,0); MAG.keyframe_insert('location',frame=f)
    v=abs(magx(f+1)-magx(f-1))*15; ekey(M_bulb,f,min(14,0.2+v*9))
# ----------------------------------------------------------------------- CUT set (X=14): cutaway dynamo
CX=14.0; CUT=empty('CUTAWAY',(CX,0,0))
lathe_z('cut_house',[(0.0,-1.5),(0.78,-1.5),(0.9,-1.35),(0.92,0.7),(0.6,1.0),(0.25,1.1),(0.0,1.1)],M_gh,CUT)
MAGR=empty('MAGROT',(0,0,-0.2),CUT)
for k2 in range(8):
    o=wedge('cm%d'%k2,0.45,k2*math.pi/4,(k2+1)*math.pi/4,1.2,M_N if k2%2 else M_S,MAGR); ink(o,0.006)
cyl('cut_shaft',0.06,2.1,(0,0,0.9),M_steel,MAGR,seg=16)
CROL=empty('CROL',(0,0,1.7),MAGR)
cyl('crol_core',0.22,0.4,(0,0,0),M_dark,CROL,seg=32)
for k2 in range(12):
    a=2*math.pi*k2/12; box('cridge%d'%k2,(0.08,0.08,0.4),(0.22*math.cos(a),0.22*math.sin(a),0),M_steel,CROL,bev=0.015,rot=(0,0,a+math.pi/4))
coil('cut_coil',0.62,10,0.7,0.04,M_cu,CUT,axis='Z',loc=(0,0,0.15))
for zz in (-0.25,0.55):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62,minor_radius=0.07,major_segments=48,minor_segments=10,location=(CX,0,zz))
    r_=bpy.context.active_object; setmat(r_,M_dark); r_.parent=CUT; r_.location=(0,0,zz)
WPTS=[(0.62,-0.3,-0.2),(0.95,-0.45,-0.6),(1.15,-0.25,-0.95),(1.25,0,-1.05)]
polycurve('cut_wire',WPTS,0.03,M_wire,CUT)
CB=empty('CBULB',(1.3,0,-0.95),CUT); sphere('cbulb',0.3,(0,0,0.15),m=M_bulb2,parent=CB); cyl('cbbase',0.14,0.25,(0,0,-0.2),M_steel,CB,seg=24)
a4,b4=S[4]
LIN(True); key(MAGR,a4,rot=(0,0,0)); key(MAGR,b4,rot=(0,0,-2*math.pi*1.1*(b4-a4)/30)); LIN(False)
ekey(M_bulb2,a4,0.3); ekey(M_bulb2,a4+20,0.3); ekey(M_bulb2,a4+34,9.0); ekey(M_bulb2,b4,9.0)
def wpt(t):
    seg=min(len(WPTS)-2,int(t*(len(WPTS)-1))); lt=t*(len(WPTS)-1)-seg
    p=Vector(WPTS[seg]).lerp(Vector(WPTS[seg+1]),lt); return p
for k2 in range(7):
    sp_=sphere('spark%d'%k2,0.06,(0,0,0),m=M_spark,parent=CUT,seg=8,ring=6)
    LIN(True)
    for f in range(a4+24,b4+1,2):
        t=((f-a4-24)/40.0+k2/7)%1.0; sp_.location=wpt(t); sp_.keyframe_insert('location',frame=f)
    LIN(False)
    key(sp_,a4+23,scale=0.0001); key(sp_,a4+24,scale=1.0)

# ======================================================================= SHOTS (camera + labels)
RX,RZ=0.86,1.23
G=(0.4,1.0,0.5); Y=(1.0,0.85,0.2); R_=(1.0,0.3,0.25); C=(0.5,0.85,1.0)
# 1 HOOK
shot(1,(3.4,-5.8,1.5),(1.7,-2.9,1.7),(0.6,0,1.5),(0.7,-0.1,1.6),lens=30)
label('lb_0bat','0 BATERAI',(1.2,-0.6,3.3),0.26,Y,A(1)+8,B(1))
shake(A(1)+8,0.04)
# 2 problem
shot(2,(0.4,-8.2,1.0),(1.3,-7.4,1.4),(0.4,0,0.9),(0.5,0,1.0),lens=35)
label('lb_butuh','LAMPU BUTUH LISTRIK',(0.4,-0.6,3.25),0.2,Y,A(2)+6,B(2))
label('lb_q','?',(0.9,-0.4,2.85),0.4,R_,A(2)+10,B(2))
label('lb_roda','HANYA PUTARAN RODA',(0.0,-0.9,-0.9),0.2,C,A(2)+70,B(2))
RA=carc('rodaarc',1.95,0.75,0.035,C,(0,-0.45,0),rot=(0,0.5,0),es=4); show(RA,A(2)+66,B(2))
# 3 Faraday demo
shot(3,(PX-0.1,-4.8,0.8),(PX-0.7,-4.1,0.5),(PX-0.4,0,0.3),(PX-0.45,0,0.25),lens=35)
label('lb_mag','MAGNET BERGERAK',(PX-1.0,-0.6,-0.55),0.13,R_,A(3)+6,B(3))
label('lb_kum','KUMPARAN KAWAT',(PX-0.1,-0.6,-0.95),0.13,(1.0,0.6,0.25),A(3)+20,B(3))
label('lb_lis','= LISTRIK!',(PX-0.4,-0.6,1.75),0.2,Y,A(3)+40,B(3))
shake(A(3)+40,0.03)
# 4 cutaway dynamo
shot(4,(CX+2.8,-4.8,1.4),(CX-1.8,-4.3,0.6),(CX,0,0.1),(CX,0,0.0),lens=33)
hud('hud_dalam','DI DALAM DINAMO',4,0.82,0.085,Y,A(4)+2,B(4))
label('lb_mb','MAGNET BERPUTAR',(CX-0.3,-1.0,-1.15),0.14,R_,A(4)+12,B(4))
label('lb_kt','KUMPARAN TEMBAGA (DIAM)',(CX,-1.0,0.95),0.13,(1.0,0.6,0.25),A(4)+36,B(4))
label('lb_lst','LISTRIK',(CX+1.1,-0.8,-0.45),0.13,Y,A(4)+60,B(4))
# 5 wheel too slow
shot(5,(-1.2,-4.6,0.5),(0.4,-4.0,0.3),(0,-0.3,0.2),(0,-0.3,0.15),lens=35)
label('lb_pelan','TERLALU PELAN',(0,-1.0,1.05),0.2,R_,A(5)+10,B(5))
label('lb_redup','LAMPU REDUP',(0.3,-0.6,2.95),0.16,(1.0,0.6,0.25),A(5)+50,B(5))
# 6 roller solution
shot(6,(2.5,-2.8,1.8),(1.6,-1.7,1.5),(RX,-0.2,RZ),(RX,-0.2,RZ),lens=35)
label('lb_rol','RODA KECIL (ROLLER)',(RX+0.25,-0.5,RZ+0.55),0.11,Y,A(6)+8,B(6))
label('lb_temp','MENEMPEL KE BAN',(RX-0.1,-0.5,RZ-0.5),0.1,G,ENG_ON+2,B(6))
shake(ENG_ON,0.02)
# 7 speed ratio (slow motion)
shot(7,(1.2,-5.4,1.0),(0.8,-4.7,1.2),(0.5,0,0.9),(0.55,0,1.0),lens=35)
hud('hud_slow','GERAK LAMBAT',7,0.82,0.065,C,A(7)+2,B(7))
label('lb_ban','BAN: PELAN',(-0.3,-0.6,-0.5),0.15,C,A(7)+10,B(7))
hud('hud_cepat','ROLLER: PULUHAN KALI',7,0.62,0.07,Y,A(7)+40,B(7))
hud('hud_cepat2','LEBIH CEPAT',7,0.46,0.07,Y,A(7)+44,B(7))
# 8 ridges grip
shot(8,(1.55,-0.95,1.62),(1.25,-0.8,1.5),(RX,-0.2,RZ),(RX,-0.2,RZ),lens=45)
hud('hud_selip','SELIP!',8,0.6,0.09,R_,A(8)+6,f8,d=0.3)
hud('hud_gerigi','GERIGI MENGGIGIT BAN',8,0.6,0.075,G,f8+4,B(8),d=0.3)
shake(f8+2,0.012)
# 9 day: swing away
shot(9,(3.0,-4.8,2.1),(2.3,-3.9,1.8),(0.7,-0.2,1.3),(0.75,-0.2,1.35),lens=35)
label('lb_siang','SIANG: DINAMO DILEPAS',(0.9,-0.7,3.25),0.17,Y,A(9)+6,B(9))
label('lb_ringan','KAYUHAN RINGAN',(0.3,-0.9,-0.6),0.17,G,ENG_OFF+16,B(9))
SW=arrow('swing',0.35,0.02,G,(RX+0.1,-0.35,RZ-0.2),rot=(0,0,-math.pi/2),es=4); show(SW,ENG_OFF-4,B(9))
# 10 faster = brighter
shot(10,(4.6,-3.4,2.3),(3.2,-3.9,1.7),(1.6,0,1.7),(1.4,0,1.6),lens=33)
label('lb_redup2','PELAN = REDUP',(2.2,-0.8,3.4),0.17,(1.0,0.6,0.25),A(10)+6,A(10)+55)
label('lb_terang','CEPAT = TERANG!',(2.2,-0.8,3.4),0.19,Y,A(10)+56,B(10))
METER=empty('METER',(0,0,0)); 
h10=18.0/33*1.0; METER.parent=CAM; METER.location=(-0.3*h10,-0.33*h10,-1.0)
box('meter_bg',(0.6*h10,0.05*h10,0.002),(0.3*h10,0,0),plate_m(),METER,bev=0)
MB=box('meter_bar',(0.6*h10,0.04*h10,0.003),(0.3*h10,0,0.001),emat('meterm',(1.0,0.8,0.2),3),METER,bev=0)
vis(METER,[])
for f in range(A(10),B(10),3):
    w=(WSPD(f)-0.4)/2.2; MB.scale=(max(0.02,w),1,1); MB.keyframe_insert('scale',frame=f)
MB.data.transform(__import__('mathutils').Matrix.Translation((0.3*h10,0,0))); MB.location=(0,0,0.001)
shake(A(10)+56,0.03)
# 11 payoff: stop -> dark -> loop
a11,b11=S[11]; fstop=a11+int(0.45*(b11-a11))
shot(11,(-2.4,-6.0,1.6),(3.4,-5.8,1.5),(0.4,0,1.2),(0.6,0,1.5),lens=33,mid=(a11+int(0.55*(b11-a11)),(0.6,-7.2,1.3)))
label('lb_stop','BERHENTI = PADAM',(0.5,-0.8,3.3),0.2,R_,fstop-6,a11+int(0.85*(b11-a11)))
hud('hud_lahir','LISTRIK LAHIR DARI RODA',11,0.80,0.085,Y,a11+int(0.62*(b11-a11)),B(11))
shake(fstop,0.02)

# ----------------------------------------------------------------------- light sets per shot
SHOTSETS={'_bike':[1,2,5,6,7,8,9,10,11],'_phys':[3],'_cut':[4],'_day':[9]}
for tag,shots in SHOTSETS.items():
    on=set()
    for n in shots: on.update(range(A(n),B(n)))
    for o in LIGHTSETS[tag]:
        prev=None
        for f in range(0,NF):
            v=(f not in on)
            if v!=prev:
                o.hide_render=v; o.keyframe_insert('hide_render',frame=f); prev=v
bpy.ops.wm.save_as_mainfile(filepath=BASE+'/blender/project.blend')
print('BUILD OK')
