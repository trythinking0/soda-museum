"""Run in Blender after can.py -- save. Each project has packed artwork."""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
for name, image in [('Coca-Cola', 'cola'), ('Pepsi', 'pepsi')]:
    bpy.ops.wm.open_mainfile(filepath=str(root/'dist'/'Sumol Orange.blend'))
    scene = bpy.context.scene
    scene.name = 'Citrus Orbit | ' + name
    scene['Model reference'] = name + ' • 330 mL packaging study'
    for obj in list(scene.objects):
        if 'Text' in obj:
            bpy.data.objects.remove(obj, do_unlink=True)
        elif 'Artwork' in obj:
            obj['Artwork'] = 'Reconstructed packaging • ' + name
        elif 'printed shell' in obj.name:
            mat = obj.data.materials[0]
            mat.name = 'Print | ' + name
            tex = next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
            tex.image = bpy.data.images.load(str(root/'assets'/(image+'.png')))
            tex.image.pack()
            tex.image.filepath = '//'+image+'.png'
            assert list(tex.image.size) == [8192, 8192]
            tex.label = 'Curved print • 8192 px'
            obj.name = name + ' | printed shell'
            mat.node_tree.nodes.active = tex
    scene.render.filepath = '//'+name+' - Hero.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'dist'/(name+'.blend')),compress=True)
