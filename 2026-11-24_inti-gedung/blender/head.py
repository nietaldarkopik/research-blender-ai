# Shot builder: Inti gedung (core wall) - 11 kalimat = 11 shot
import bpy, bmesh, sys, math, json, random
BASE='C:/Videos/FaktaUnik/2026-11-24_inti-gedung'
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
def SHOTOF(f):
    for n in S:
        if S[n][0]<=f<S[n][1]: return n
    return len(S)
def u(f,n): a,b=S[n]; return (f-a)/max(1,(b-a))
def vis(o,ranges):
    obs=[o]+list(o.children_recursive)
    for ob in obs:
        prev=None
        for f in range(0,NF):
            v=not any(a<=f<b for a,b in ranges)
            if v!=prev:
                ob.hide_render=v; ob.keyframe_insert('hide_render',frame=f); prev=v
