import bpy, json
BASE='C:/Videos/FaktaUnik/2026-11-19_rem-cakram-berlubang'
bpy.ops.wm.open_mainfile(filepath=BASE+'/blender/project.blend')
sc=bpy.context.scene
TL=json.load(open(BASE+'/timeline.json'))
fr=[0]+[int(s['start_frame']+(s['end_frame']-s['start_frame'])*0.7) for s in TL['shots']]
sc.render.resolution_percentage=30
for f in fr:
    sc.frame_set(f); sc.render.filepath=BASE+'/blender/prev/f%04d.png'%f
    bpy.ops.render.render(write_still=True)
print('PREV DONE')
