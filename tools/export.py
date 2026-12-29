import os,bpy,json,gzip,struct
from pathlib import Path
import numpy as np
from mathutils import Matrix,Euler
wd=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(wd.parent/'dist'/'Sumol Orange.blend'))
sc=bpy.context.scene
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
ci=C.transposed()
data={kind:[] for kind in ['ink','text','metal','score','drop','mist']}
matrices={}
def arr(items,attr,width,dtype=np.float32):
    v=np.empty(len(items)*width,dtype=dtype)
    items.foreach_get(attr,v)
    return v.reshape(-1,width)
def convert(o,kind,transform):
    m=o.data
    m.calc_loop_triangles()
    xyz=arr(m.vertices,'co',3)
    corners=arr(m.loops,'vertex_index',1,np.int32).reshape(-1)
    n=arr(m.corner_normals,'vector',3)
    tris=arr(m.loop_triangles,'loops',3,np.int32)
    matrix=np.array(transform,np.float32)
    t=matrix[:3,:3]
    coords=xyz@t.T+matrix[:3,3]
    normals=n@np.linalg.inv(t)
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-10)
    floats=np.c_[coords[corners],normals]
    if kind not in ['mist','drop']:
        uvs=arr(m.uv_layers.active.data,'uv',2) if m.uv_layers.active else np.c_[coords[corners,0],-coords[corners,2]]/54+.5
        floats=np.c_[floats,uvs]
    if len(m.materials)>1:
        mi=arr(m.polygons,'material_index',1,np.int32).reshape(-1)[arr(m.loop_triangles,'polygon_index',1,np.int32).reshape(-1)]
        assert kind=='metal' and 'scor' in m.materials[1].name
        for i,k in enumerate(['metal','score']):
            data[k].append(floats[tris[mi==i].reshape(-1)])
    else:
        data[kind].append(floats[tris.reshape(-1)])
for o in sc.objects:
    if o.type!='MESH' or not o.parent or not o.parent.name.startswith('CAN'):continue
    if 'Count' in o:
        master=next(n for n in o.modifiers[0].node_group.nodes if n.type=='OBJECT_INFO').inputs['Object'].default_value
        kind='drop' if o['Count']==650 else 'mist'
        convert(master,kind,C)
        attrs=o.data.attributes
        byrank=sorted(range(len(o.data.vertices)),key=lambda i:attrs['rank'].data[i].value)
        tx=[]
        for i in byrank:
            rot=Euler(attrs['surface'].data[i].vector,'XYZ')
            tr=Matrix.LocRotScale(o.data.vertices[i].co,rot,attrs['radius'].data[i].vector)
            tx.append(np.asarray(C@o.matrix_world@tr@ci,'<f4').T)
        matrices[kind]=np.stack(tx)
    else:
        kind='text' if 'Text' in o else 'ink' if 'printed shell' in o.name else 'metal'
        convert(o,kind,C@o.matrix_world)
raw=bytearray()
manifest=[]
def store(arr,dtype='<f4'):
    pos=len(raw)
    assert np.isfinite(arr).all()
    raw.extend(np.asarray(arr,dtype).tobytes(order='C'))
    return [pos,arr.size]
for k,groups in data.items():
    cols=np.concatenate(groups)
    verts,ind=np.unique(cols,axis=0,return_inverse=True)
    obj={'kind':k,'position':store(verts[:,:3]),'normal':store(verts[:,3:6])}
    if verts.shape[1]>6:obj['uv']=store(verts[:,6:])
    obj['index']=store(ind,'<u4')
    if k in matrices:obj['matrices']=store(matrices[k])
    manifest.append(obj)
print(manifest)
header=json.dumps(manifest,separators=(',',':')).encode('utf-8')
header+=b' '*(-len(header)%4)
(wd.parent/'assets/model.bin').write_bytes(gzip.compress(struct.pack('<I',len(header))+header+raw,compresslevel=6,mtime=0))
