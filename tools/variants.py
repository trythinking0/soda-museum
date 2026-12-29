"""Run in Blender after can.py -- save. Each project has packed artwork."""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
for name, image in [('Coca-Cola', 'cola'), ('Pepsi', 'pepsi')]:
    bpy.ops.wm.open_mainfile(filepath=str(root/'dist'/'Sumol Orange.blend'))
    scene = bpy.context.scene
    scene.name = 'Citrus Orbit | ' + name
    scene['Model reference'] = name + ' • stylized 330 mL concept'
    for obj in list(scene.objects):
        if 'Text' in obj:
            bpy.data.objects.remove(obj, do_unlink=True)
        elif 'Artwork' in obj:
            obj['Artwork'] = 'Illustrative studio wrap • ' + name
        elif 'printed shell' in obj.name:
            mat = obj.data.materials[0]
            mat.name = 'Print | ' + name
            tex = next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
            tex.image = bpy.data.images.load(str(root/'assets'/(image+'.png')))
            tex.image.pack()
            tex.image.filepath = '//'+image+'.png'
            tex.label = 'Curved print • 4096 px'
            mat.node_tree.nodes.active = tex
    scene.render.filepath = '//'+name+' - Hero.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'dist'/(name+'.blend')),compress=True)
