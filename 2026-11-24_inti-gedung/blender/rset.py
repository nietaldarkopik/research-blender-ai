import bpy
sc=bpy.context.scene
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'
sc.render.use_overwrite=False; sc.render.use_placeholder=True
sc.render.resolution_percentage=60
