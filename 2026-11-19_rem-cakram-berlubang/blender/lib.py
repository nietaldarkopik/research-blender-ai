# Asset library for "Tulis tugas sebelum tidur" — reusable characters, props, environments
import bpy, bmesh, math
from mathutils import Vector

FONT = None
def font():
    global FONT
    if FONT is None:
        try: FONT = bpy.data.fonts.load('C:/Videos/FaktaUnik/2026-11-19_rem-cakram-berlubang/blender/Poppins-Bold.ttf')
        except Exception: FONT = bpy.data.fonts['Bfont'] if 'Bfont' in bpy.data.fonts else None
    return FONT

_M = {}
def mat(name, col, rough=0.55, emit=None, es=0.0, metal=0.0, alpha=1.0):
    key = name
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = es
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    _M[key] = m; return m

def link(o, parent=None):
    if o.name not in bpy.context.scene.collection.objects:
        try: bpy.context.scene.collection.objects.link(o)
        except Exception: pass
    if parent: o.parent = parent
    return o

def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def bevel(o, w=0.03, seg=2):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    return o

def empty(name, loc=(0,0,0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; link(e, parent); return e

def sphere(name, r=1, loc=(0,0,0), scale=(1,1,1), m=None, parent=None, seg=32, ring=16):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale; link(o, parent); smooth(o)
    if m: setmat(o, m)
    return o

def box(name, size=(1,1,1), loc=(0,0,0), m=None, parent=None, bev=0.03, rot=(0,0,0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    link(o, parent)
    # apply size into mesh so bevel is uniform
    for v in o.data.vertices: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bev: bevel(o, bev)
    if m: setmat(o, m)
    return o

def cyl(name, r=0.5, h=1, loc=(0,0,0), m=None, parent=None, rot=(0,0,0), seg=32, bev=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; link(o, parent)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    if bev: bevel(o, bev)
    if m: setmat(o, m)
    return o

def capsule(name, r=0.3, h=1.0, loc=(0,0,0), m=None, parent=None, rot=(0,0,0)):
    # rounded capsule along Z, total height h
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    half = max(0.0, h/2 - r)
    for v in bm.verts:
        v.co.z += half if v.co.z > 0 else -half
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; link(o, parent); smooth(o)
    if m: setmat(o, m)
    return o

def torus_arc(name, R=0.2, r=0.03, frac=0.5, loc=(0,0,0), m=None, parent=None, rot=(0,0,0)):
    # arc lying in XZ plane, bottom half (smile) when frac=.5
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    n = 20; k = 8; verts = []
    a0 = math.pi + (1-frac)*math.pi; a1 = 2*math.pi - (1-frac)*math.pi
    a0 = math.pi*(1.5 - frac); a1 = math.pi*(1.5 + frac)
    for i in range(n+1):
        a = a0 + (a1-a0)*i/n
        c = Vector((R*math.cos(a), 0, R*math.sin(a)))
        t = Vector((math.cos(a), 0, math.sin(a)))
        ring = []
        for j in range(k):
            b = 2*math.pi*j/k
            p = c + t*(r*math.cos(b)) + Vector((0, r*math.sin(b), 0))
            ring.append(bm.verts.new(p))
        verts.append(ring)
    for i in range(n):
        for j in range(k):
            bm.faces.new([verts[i][j], verts[i][(j+1)%k], verts[i+1][(j+1)%k], verts[i+1][j]])
    bm.faces.new(verts[0][::-1]); bm.faces.new(verts[-1])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; link(o, parent); smooth(o)
    if m: setmat(o, m)
    return o

def text(name, body, size=1.0, loc=(0,0,0), rot=(math.pi/2,0,0), m=None, parent=None, extrude=0.04, bev=0.01, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size
    f = font()
    if f: cu.font = f
    cu.extrude = extrude; cu.bevel_depth = bev; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); o.location = loc; o.rotation_euler = rot; link(o, parent)
    if m: o.data.materials.append(m)
    return o

# ------------------------------------------------------------------ keyframes
def key(o, f, loc=None, rot=None, scale=None, interp=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        if isinstance(scale, (int, float)): scale = (scale,)*3
        o.scale = scale; o.keyframe_insert('scale', frame=f)

def show(o, f_on, f_off=None, s=1.0, pop=4):
    """scale-pop visibility: hidden (scale 0) before f_on, pops in with overshoot, hidden after f_off"""
    sv = o.scale.copy() if not isinstance(s, (int, float)) else Vector((s, s, s))
    if f_on > 0: key(o, f_on-1, scale=(0.0001,)*3)
    key(o, f_on, scale=tuple(x*0.2 for x in sv))
    key(o, f_on+pop, scale=tuple(x*1.15 for x in sv))
    key(o, f_on+pop+3, scale=tuple(sv))
    if f_off is not None:
        key(o, f_off, scale=tuple(sv)); key(o, f_off+1, scale=(0.0001,)*3)

def light(name, kind='AREA', loc=(0,0,0), energy=100, col=(1,1,1), size=1, rot=(0,0,0), parent=None, shadow=True):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == 'AREA': d.size = size
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    try: d.use_shadow = shadow
    except Exception: pass
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot; link(o, parent); return o

def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ CHARACTER
SKIN = (0.93, 0.70, 0.55)
def person(name, hair=(0.08,0.05,0.04), shirt=(0.45,0.55,0.95), bun=True, parent=None, cap=False):
    """Stylised character. Root at neck base, faces -Y. Returns dict of parts."""
    P = {}
    root = empty(name, parent=parent); P['root'] = root
    msk = mat('skin', SKIN, 0.5)
    mh = mat(name+'_hair', hair, 0.45)
    ms = mat(name+'_shirt', shirt, 0.7)
    mk = mat('eye_black', (0.02,0.02,0.03), 0.2)
    mw = mat('eye_white', (1,1,1), 0.2, emit=(1,1,1), es=0.3)
    mm = mat('mouth', (0.45,0.08,0.1), 0.4)
    mb = mat('blush', (1.0,0.45,0.45), 0.6)
    torso = capsule(name+'_torso', 0.55, 1.5, loc=(0,0,-0.75), m=ms, parent=root); torso.scale = (1,0.7,1); P['torso'] = torso
    neck = empty(name+'_neck', (0,0,0), root); P['neck'] = neck
    head = sphere(name+'_head', 0.62, loc=(0,0,0.62), m=msk, parent=neck); P['head'] = head
