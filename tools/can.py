import os, bpy, sys, math, random, bisect
from math import sin, cos, pi, tau, sqrt
from mathutils import Vector, Matrix
from pathlib import Path
src = Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from metal import add_metal
out = src.parent/'dist'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name='SUMOL  /  Laranja'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'
r=sc.render
r.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=48
sc.cycles.preview_samples=16
sc.cycles.use_denoising=True
sc.cycles.use_preview_denoising=True
sc.cycles.adaptive_threshold=.021
sc.cycles.blur_glossy=.1
sc.cycles.max_bounces=8
sc.cycles.transmission_bounces=6
sc.cycles.glossy_bounces=3
sc.cycles.diffuse_bounces=2
sc.cycles.caustics_reflective=False
sc.cycles.caustics_refractive=False
sc.cycles.sample_clamp_indirect=7
sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
sc.cycles.filter_width=1.06
r.resolution_x,r.resolution_y=2160,2700
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=22
r.filepath='//Sumol - Hero.png'
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.world=bpy.data.worlds.new('Studio | charcoal flags')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.1,.11,.12,1)
def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c
def new(name,data,coll,parent=None):
    ob=bpy.data.objects.new(name,data)
    coll.objects.link(ob)
    ob.parent=parent
    return ob
def mesh(name,verts,faces,coll,parent=None,mat=None):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.update()
    m.polygons.foreach_set('use_smooth',[True]*len(faces))
    ob=new(name,m,coll,parent)
    if mat: m.materials.append(mat)
    return ob
def shader(name,color,**opts):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.location=(160,350)
    m.node_tree.nodes.get('Material Output').location=(490,350)
    p.inputs['Base Color'].default_value=(*color,1)
    m.diffuse_color=(*color,1)
    for k,v in opts.items():p.inputs[k.replace('_',' ')].default_value=v
    return m,p,m.node_tree
def node(t,typ,x,y,label=''):
    n=t.nodes.new(typ)
    n.location=(x,y)
    n.label=label
    return n
def attr(ob,prop,default,lo,hi,desc):
    ob[prop]=float(default)
    ob.id_properties_ui(prop).update(min=lo,max=hi,description=desc)
def drive(what,key,owner,expression,props):
    driver=what.driver_add(key).driver
    for v,k in props.items():
        var=driver.variables.new()
        var.name=v
        var.type='SINGLE_PROP'
        var.targets[0].id=owner
        var.targets[0].data_path='["'+k+'"]'
    driver.expression=expression

prod=collection('01    SUMOL   /   Orange 330 mL')
metal=collection('02    Machined aluminium',prod)
water=collection('03    Condensation',prod)
studio=collection('04    Light studio')
cameras=collection('05    Cameras')
lib=collection('06    Droplet masters')
root=new('CAN   |   rotate to inspect',None,prod)
root.empty_display_size=33
root.empty_display_type='CIRCLE'
root['Dimensions']='Ø 58 × 146 mm'
root['Finish']='Printed and varnished aluminium'
root['Artwork']='Original vector reconstruction from front photograph. Rear panel is an interpretation.'
for ob in add_metal():
    for c in list(ob.users_collection):c.objects.unlink(ob)
    metal.objects.link(ob)
    ob.parent=root
# z,r along the continuous shell, with cubic easing at the neck and base.
profile=[(-70.,24.7)]
def curve(a,b,c,count):
    d=profile[-1]
    for i in range(1,count+1):
        t=i/count; h=1-t
        profile.append(tuple(h**3*d[j]+3*h*h*t*a[j]+3*h*t*t*b[j]+t**3*c[j] for j in (0,1)))
curve((-69.0,24.7),(-68.65,27.7),(-67.4,28.53),14)
curve((-66.8,28.929),(-66.45,29.),(-65.2,29.),10)
profile.extend([(z,29.) for z in range(-65,65,4)])
curve((64.50,29.),(65.45,28.68),(66.80,27.61),16)
curve((67.96,26.69),(68.65,26.25),(69.95,26.25),16)
profile.append((71.,26.25))
def radius(z):
    k=min(len(profile)-1,max(1,bisect.bisect(profile,(z,100))))
    a,b=profile[k-1],profile[k]
    return a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0])
ink,p,t=shader('Print  |  Citrus on brushed stock',(.048,.36,.065),Metallic=.45,Roughness=.28,Coat_Weight=.35,Coat_Roughness=.20)
ink.metallic=.45
ink.roughness=.28
art=node(t,'ShaderNodeTexImage',-535,515,'Cylindrical artwork   •   8192 px')
art.image=bpy.data.images.load(str(src.parent/'assets/print.png'))
art.image.name='SUMOL   |   330 mL   •   8K sRGB'
art.image.colorspace_settings.name='sRGB'
art.image.pack()
art.image.filepath='//Sumol Artwork.png'
art.interpolation='Linear'
t.nodes.active=art
coord=node(t,'ShaderNodeTexCoord',-1200,100)
t.links.new(coord.outputs['UV'],art.inputs['Vector'])
t.links.new(art.outputs['Color'],p.inputs['Base Color'])
grain=node(t,'ShaderNodeTexNoise',-725,50,'Print grain')
grain.inputs['Scale'].default_value=9.0
grain.inputs['Detail'].default_value=2
streak=node(t,'ShaderNodeVectorMath',-965,55,'Rolling direction')
streak.operation='MULTIPLY'
streak.inputs[1].default_value=(.68,.68,1.9)
t.links.new(coord.outputs['Object'],streak.inputs[0])
t.links.new(streak.outputs[0],grain.inputs[0])
bump=node(t,'ShaderNodeBump',-264,-145,'Micro relief')
bump.inputs['Strength'].default_value=.21
bump.inputs['Distance'].default_value=.013
t.links.new(grain.outputs[0],bump.inputs['Height'])
t.links.new(bump.outputs[0],p.inputs['Normal'])
rough=node(t,'ShaderNodeMath',-260,100,'Varnish variation')
rough.operation='MULTIPLY_ADD'
rough.inputs[1].default_value=.115
rough.inputs[2].default_value=.2225
t.links.new(grain.outputs[0],rough.inputs[0])
t.links.new(rough.outputs[0],p.inputs['Roughness'])
N=512
v=[];f=[];uv=[]
for j,(z,rad) in enumerate(profile):
    for i in range(N):
        a=tau*i/N-pi
        v.append((rad*sin(a),-rad*cos(a),z))
        if not j:continue
        k=(j-1)*N+i
        h=(j-1)*N+(i+1)%N
        f.append((k,h,h+N,k+N))
        vb=(profile[j-1][0]+70)/141
        vt=(z+70)/141
        uv.extend([i/N,vb,(i+1)/N,vb,(i+1)/N,vt,i/N,vt])
body=mesh('01   |   Citrus   •   printed shell',v,f,prod,root,ink)
body.data.uv_layers.new(name='Cylindrical').data.foreach_set('uv',uv)
# Convert the font contours into curved mesh strips. No font files needed after save.
import bmesh
letters=collection('Type   |   wraparound print',prod)
white,pi_node,tt=shader('Print   |   high opacity white',(.99,.982,.949),Metallic=.105,Roughness=.31,Coat_Weight=.31,Coat_Roughness=.21)
font=bpy.data.fonts.load(os.getenv('SUMOL_FONT','/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
def lettering(text,x,y,w,h,back=False,spacing=1.0):
    curve=bpy.data.curves.new('Typesetting','FONT')
    curve.body=text
    curve.font=font
    curve.resolution_u=12
    curve.align_x='CENTER'
    curve.space_character=spacing
    curve.fill_mode='FRONT'
    tmp=new('Flat letterforms',curve,letters)
    bpy.context.view_layer.update()
    shape=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp,do_unlink=True)
    bpy.data.curves.remove(curve)
    bm=bmesh.new()
    bm.from_mesh(shape)
    xl=min(v.co.x for v in bm.verts);xh=max(v.co.x for v in bm.verts)
    yl=min(v.co.y for v in bm.verts);yh=max(v.co.y for v in bm.verts)
    span=w*29/324
    for v in bm.verts:
        v.co=(span*((v.co.x-xl)/(xh-xl)-.5),h*141/1600*((v.co.y-yl)/(yh-yl)-.5),0.)
    # Split wide triangles before wrapping. Chord error is below 1.2 micrometres.
    for j in range(1,math.ceil(span/.50)):
        where=-span*.5+.5*j
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(where,0,0),plane_no=(1,0,0),dist=.00001)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000012)
    for v in bm.verts:
        a=v.co.x/29+x/324+(pi if back else 0)
        z=71-(y-40)*141/1600+v.co.y
        v.co=(29.008*sin(a),-29.008*cos(a),z)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(Vector((*f.calc_center_median().xy,0)))<0:f.normal_flip()
        f.smooth=True
    bm.to_mesh(shape);bm.free()
    shape.update()
    shape.name=text
    shape.normals_split_custom_set_from_vertices([Vector((v.co.x,v.co.y,0)).normalized() for v in shape.vertices])
    shape.materials.append(white)
    ob=new(('Back   |   ' if back else 'Front   |   ')+text,shape,letters,root)
    ob['Text']=text
    ob['Ink thickness (mm)']=.008
    assert len(shape.polygons)>0
lettering('ORANGE',-5,1407,282,42,spacing=1.06)
lettering('WITH FRUIT JUICE AND PULP. SLIGHTLY SPARKLING',0,1461,630,20)
lettering('AVEC JUS ET PULPE DE FRUIT. LÉGÈREMENT PÉTILLANT',0,1494,680,24)
lettering('ORANGE',0,519,221,32,True,1.14)
for y,txt,w,ht in [
    (673,'WITH FRUIT JUICE AND PULP.',412,22),
    (711,'SLIGHTLY SPARKLING',313,22),
    (786,'AVEC JUS ET PULPE DE FRUIT.',430,22),
    (824,'LÉGÈREMENT PÉTILLANT',366,25),
    (900,'COM SUMO E POLPA DE FRUTA.',448,22),
    (938,'LIGEIRAMENTE GASEIFICADO',419,22),
    (1388,'330 ml',192,42)]:
    lettering(txt,0,y,w,ht,True)
bpy.data.fonts.remove(font)

# Clear dielectric caps with a shadow pass that approximates transmitted caustics.
wet,p,t=shader('Spring water   |   IOR 1.333',(.993,.999,1),Roughness=.03,IOR=1.333,Transmission_Weight=.95)
p.inputs['Specular IOR Level'].default_value=1.0
wet.diffuse_color=(.66,.86,.96,.35)
wet.roughness=.03
p.location=(-390,300)
mix=node(t,'ShaderNodeMixShader',230,315,'Light through water')
trans=node(t,'ShaderNodeBsdfTransparent',-80,-45)
trans.inputs[0].default_value=(.66,.69,.7,1)
ray=node(t,'ShaderNodeLightPath',-175,655)
t.links.new(ray.outputs['Is Shadow Ray'],mix.inputs[0])
t.links.new(p.outputs[0],mix.inputs[1])
t.links.new(trans.outputs[0],mix.inputs[2])
t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
def cap(hero):
    sides=24 if hero else 12
    rings=12 if hero else 6
    verts=[];faces=[]
    levels=[(.925,-.102),(.985,-.018)]+[(cos(i*pi/(2*rings)),sin(i*pi/(2*rings))) for i in range(rings)]
    for j,(rr,z) in enumerate(levels):
        for i in range(sides):
            a=tau*i/sides
            x,y=rr*cos(a),rr*sin(a)
            if hero:
                x*=1-.14*y+.021*sin(a*3+.4)*rr
                y+=.095*y*y-.1*z
            verts.append((x,y,z))
            if j:
                k=(j-1)*sides+i; h=(j-1)*sides+(i+1)%sides
                faces.append((k,h,h+sides,k+sides))
    verts.append((0,-.1 if hero else 0,1))
    faces.append(tuple(reversed(range(sides))))
    for i in range(sides):faces.append(((len(levels)-1)*sides+i,(len(levels)-1)*sides+(i+1)%sides,len(verts)-1))
    ob=mesh('Master   |   '+('hanging bead' if hero else 'dew'),verts,faces,lib,None,wet)
    ob.hide_render=True
    ob.hide_set(True)
    return ob
def droplets(name,source,coords,rots,sizes,prob):
    points=mesh(name,coords,[],water,root,wet)
    for kind,key,values in [('FLOAT_VECTOR','surface',rots),('FLOAT_VECTOR','radius',sizes),('FLOAT','rank',prob)]:
        a=points.data.attributes.new(key,kind,'POINT')
        a.data.foreach_set('value' if kind=='FLOAT' else 'vector',values)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    ds=g.interface.new_socket(name='Coverage',in_out='INPUT',socket_type='NodeSocketFloat')
    ds.min_value=0.;ds.max_value=1.;ds.default_value=1.
    ss=g.interface.new_socket(name='Size',in_out='INPUT',socket_type='NodeSocketFloat')
    ss.min_value=.05;ss.max_value=1.12;ss.default_value=1.
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    inp=node(g,'NodeGroupInput',-730,320)
    res=node(g,'NodeGroupOutput',330,300)
    pt=node(g,'GeometryNodeInstanceOnPoints',40,300,'Water on curved aluminium')
    obj=node(g,'GeometryNodeObjectInfo',-232,61,'Droplet master')
    obj.inputs['Object'].default_value=source
    def read(key,x,y,v=True):
        n=node(g,'GeometryNodeInputNamedAttribute',x,y)
        n.data_type='FLOAT_VECTOR' if v else 'FLOAT'
        n.inputs['Name'].default_value=key
        return n.outputs['Attribute']
    lt=node(g,'ShaderNodeMath',-235,329,'Stable subset')
    lt.operation='LESS_THAN'
    g.links.new(read('rank',-480,151,False),lt.inputs[0])
    g.links.new(inp.outputs['Coverage'],lt.inputs[1])
    mult=node(g,'ShaderNodeVectorMath',-217,-465,'Radius in mm')
    mult.operation='SCALE'
    g.links.new(read('radius',-478,-425),mult.inputs[0])
    g.links.new(inp.outputs['Size'],mult.inputs['Scale'])
    for output,key in [(inp.outputs[0],'Points'),(lt.outputs[0],'Selection'),(obj.outputs['Geometry'],'Instance'),(read('surface',-236,-245),'Rotation'),(mult.outputs[0],'Scale')]:
        g.links.new(output,pt.inputs[key])
    g.links.new(pt.outputs[0],res.inputs[0])
    mod=points.modifiers.new('Droplet controls','NODES')
    mod.node_group=g
    points['Count']=len(coords)
rng=random.Random(9515)
R=rng.random
grid={}
for hero,count in [(True,650),(False,3500)]:
    coords=[];rots=[];sizes=[];prob=[]
    tries=0
    while len(coords)<count:
        tries+=1
        assert tries<150000
        a=rng.uniform(-pi,pi)
        rad=.8+1.2*R()**3.25 if hero else .15+.30*R()**2
        z=rng.uniform(-67.1+rad*1.35,69.3-rad*1.35)
        if abs(a)<1.50 and (-10+3*a<z<20+3*a or -65<z<-48) and R() < (.84 if hero else .40):continue
        if hero and z>65.4 and rad>1.18:continue
        if z>65 and not hero and rad>.39:continue
        # No bead is allowed to distort the fine type on either face.
        arc=abs(a)*29
        if arc<32+rad and ((-59.7-rad*1.35<z<-53.2+rad*1.35) or (arc<14+rad and -52.1-rad*1.35<z<-47+rad*1.35)):continue
        if pi*29-arc<22+rad and ( -11-rad*1.35<z<18.5+rad*1.35 or 26-rad*1.35<z<31+rad*1.35 or -51-rad*1.35<z<-45+rad*1.35 ):continue
        rr=radius(z)
        co=Vector((rr*sin(a),-rr*cos(a),z))
        cell=tuple(math.floor(x/5) for x in co)
        bound=rad*(1.145 if hero else 1.045)
        if any((co-other).length_squared<(bound+other_r)**2 for ix in range(cell[0]-1,cell[0]+2) for iy in range(cell[1]-1,cell[1]+2) for iz in range(cell[2]-1,cell[2]+2) for other,other_r in grid.get((ix,iy,iz),[])):continue
        grid.setdefault(cell,[]).append((co,bound))
        slope=(radius(z+.125)-radius(z-.125))/.25
        normal=Vector((sin(a),-cos(a),-slope)).normalized()
        T=Vector((cos(a),sin(a),0))
        mat=Matrix((T,normal.cross(T),normal)).transposed()@Matrix.Rotation(rng.uniform(-.24,.24),3,'Z')

        coords.append(co-normal*(.025*rad+(.04 if abs(slope)>.18 else 0)))
        rots.extend(mat.to_euler())
        sizes.extend((rad*(.88+.12*R()),rad*(1.0+(.23 if hero else .09)*R()),rad*(.54+.4*R())))
        prob.append(R())
    droplets(('01   |   Beads     × 650' if hero else '02   |   Mist     × 3,500'),cap(hero),coords,rots,sizes,prob)
# The studio is controlled by one empty. The drivers use only simple expressions.
rig=new('LIGHTING   |   studio controls',None,studio)
rig.empty_display_size=86
rig.empty_display_type='CIRCLE'
attr(rig,'Dark studio',0,0,1,'Fade from a white sweep to graphite and stronger rim lights')
for key in ('Key','Rim','Fill'):
    attr(rig,key,1,0,3,'Multiplier for the '+key.lower()+' lights')
def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,target,width,height,power,color,channel,dark):
    light=bpy.data.lights.new(name,'AREA')
    light.shape='RECTANGLE'
    light.size=width;light.size_y=height
    power*=.61
    light.energy=power
    light.color=color
    obj=new(name,light,studio,rig)
    obj.location=pos;aim(obj,target)
    drive(light,'energy',rig,f'{power}*gain*(1+({dark-1})*mood)',{'gain':channel,'mood':'Dark studio'})
    return obj
# Wattages scaled for geometry authored in millimetres.
area('01   |   Satin key',(-156,-120,95),(0,0,10),89,232,299000,(1,.946,.866),'Key',.78)
area('02   |   Left silk',(-117,-60,23),(0,0,0),19,165,24000,(1,.99,.938),'Key',.78)
area('03   |   Front fill',(40,-186,42),(0,0,-12),147,173,136000,(.96,.98,1),'Fill',.43)
area('04   |   Ice strip',(124,27,42),(0,0,10),32,234,167000,(.823,.918,1.),'Rim',1.45)
area('05   |   Shoulder',(-99,90,88),(0,0,45),44,145,131000,(.93,.974,1),'Rim',1.15)
area('06   |   Overhead',(8,28,187),(0,0,0),94,104,144000,(1,.972,.923),'Fill',.72)
area('07   |   Amber bounce',(166,-86,-28),(0,0,-30),64,170,135000,(1,.872,.696),'Key',.58)
area('08   |   Crystal glint',(-44,-83,111),(0,0,4),23,17,64700,(.965,.985,1),'Key',.8)
area('09   |   Pin light',(64,-86,88),(0,0,15),9,15,27500,(1,.971,.947),'Fill',.8)
area('10   |   Low silk',(-121,-119,-49),(0,0,-38),76,146,153000,(1,.987,.922),'Fill',.60)
area('11   |   Foot bounce',(15,-114,-64),(0,0,-52),164,42,59500,(1,.994,.961),'Fill',.4)
# Pin softboxes illuminate only the water, leaving the white ink protected.
for light in (
    area('12   |   Droplet softbox',(-72,-102,108),(0,0,10),29,23,620000,(.94,.974,1),'Rim',.90),
    area('13   |   Droplet glint',(60,-92,69),(0,0,0),11,16,146000,(1,.983,.95),'Rim',.85)
):
    light.light_linking.receiver_collection=water
    light.visible_diffuse=False
sweep,p,t=shader('Sweep   |   Pearl to slate',(.79,.8,.82),Roughness=.8)
p.inputs['Specular IOR Level'].default_value=.06
val=node(t,'ShaderNodeValue',-780,500,'Dark studio')
drive(val.outputs[0],'default_value',rig,'mood',{'mood':'Dark studio'})
def palette(white,black,y):
    blend=node(t,'ShaderNodeMixRGB',-280,y,'Paper tone')
    blend.inputs[1].default_value=(*white,1)
    blend.inputs[2].default_value=(*black,1)
    t.links.new(val.outputs[0],blend.inputs[0])
    return blend.outputs[0]
t.links.new(palette((.54,.55,.56),(.008,.015,.022),455),p.inputs['Base Color'])
t.links.new(palette((.668,.682,.700),(.003,.006,.009),-35),p.inputs['Emission Color'])
ray=node(t,'ShaderNodeLightPath',-990,-235)
tex=node(t,'ShaderNodeTexCoord',-1200,-660)
dist=node(t,'ShaderNodeVectorMath',-958,-710)
dist.operation='DISTANCE'
dist.inputs[1].default_value=(0,0,-73)
t.links.new(tex.outputs['Object'],dist.inputs[0])
fade=node(t,'ShaderNodeMapRange',-735,-631)
fade.interpolation_type='SMOOTHERSTEP'
for slot,amount in [(1,23),(2,118),(3,.23),(4,1.0)]: fade.inputs[slot].default_value=amount
t.links.new(dist.outputs[1],fade.inputs[0])
mul=node(t,'ShaderNodeMath',-400,-490)
mul.operation='MULTIPLY'
t.links.new(ray.outputs['Is Camera Ray'],mul.inputs[0])
t.links.new(fade.outputs[0],mul.inputs[1])
t.links.new(mul.outputs[0],p.inputs['Emission Strength'])
# Dark studio flags around the product are invisible to the camera.
surface=node(t,'ShaderNodeMixShader',683,362)
t.nodes.get('Material Output').location=(984,360)
flag=node(t,'ShaderNodeBsdfDiffuse',135,729)
flag.inputs['Color'].default_value=(.32,.33,.346,1)
t.links.new(ray.outputs['Is Camera Ray'],surface.inputs[0])
t.links.new(flag.outputs[0],surface.inputs[1])
flat=node(t,'ShaderNodeEmission',146,-472,'Diffused background')
bgcol=palette((.769,.786,.804),(.004,.012,.018),-966)
t.links.new(bgcol,flat.inputs['Color'])
sep=node(t,'ShaderNodeSeparateXYZ',-947,-1111)
t.links.new(tex.outputs['Object'],sep.inputs[0])
heightgrad=node(t,'ShaderNodeMapRange',-373,-1290,'Vertical falloff')
for i,factor in [(1,-73),(2,145),(3,1.05),(4,.77)]: heightgrad.inputs[i].default_value=factor
t.links.new(sep.outputs[2],heightgrad.inputs[0])
t.links.new(heightgrad.outputs[0],flat.inputs['Strength'])
blendwall=node(t,'ShaderNodeMixShader',407,-200,'Soft horizon')
rangegrad=node(t,'ShaderNodeMapRange',-62,-655)
rangegrad.interpolation_type='SMOOTHERSTEP'
rangegrad.inputs[1].default_value=70.
rangegrad.inputs[2].default_value=158.
t.links.new(dist.outputs[1],rangegrad.inputs[0])
t.links.new(rangegrad.outputs[0],blendwall.inputs[0])
t.links.new(p.outputs[0],blendwall.inputs[1])
t.links.new(flat.outputs[0],blendwall.inputs[2])
t.links.new(blendwall.outputs[0],surface.inputs[2])
t.links.new(surface.outputs[0],t.nodes.get('Material Output').inputs[0])
# orbit from behind and below without the cyclorama occluding the product
geo=node(t,'ShaderNodeNewGeometry',669,947)
clear=node(t,'ShaderNodeBsdfTransparent',928,-80)
single=node(t,'ShaderNodeMixShader',1150,428,'Open back for inspection')
t.nodes.get('Material Output').location=(1410,425)
hole=node(t,'ShaderNodeMath',580,-320,'Opening inside the standing ring')
hole.operation='LESS_THAN'
hole.inputs[1].default_value=22.95
t.links.new(dist.outputs[1],hole.inputs[0])
gate=node(t,'ShaderNodeMath',913,648,'Access from below')
gate.operation='MAXIMUM'
t.links.new(hole.outputs[0],gate.inputs[0])
t.links.new(geo.outputs['Backfacing'],gate.inputs[1])
t.links.new(gate.outputs[0],single.inputs[0])
t.links.new(surface.outputs[0],single.inputs[1])
t.links.new(clear.outputs[0],single.inputs[2])
t.links.new(single.outputs[0],t.nodes.get('Material Output').inputs[0])
sweep.cycles.emission_sampling='NONE'
sweep.use_backface_culling=True

path=[(-1300,-73),(158,-73)]+[(158+160*sin(k*pi/96),87-160*cos(k*pi/96)) for k in range(1,49)]+[(318,1000)]
path=[(-y,z) for y,z in path[-1:0:-1]]+path[1:]
area('14   |   Back panel',(29,151,28),(0,0,-12),127,176,262000,(1,.965,.923),'Fill',.55)
for lamp in (
    area('15   |   Base silk',(-42,-15,-138),(0,0,-70),52,88,40700,(.89,.94,1),'Fill',.84),
    area('16   |   Base strip',(41,14,-129),(0,0,-70),13,72,17700,(1,.98,.89),'Rim',.78)
):
    lamp.light_linking.receiver_collection=metal
bg=mesh('Infinity sweep',[(x,y,z) for y,z in path for x in (-1500,1500)],[(i,i+1,i+3,i+2) for i in range(0,len(path)*2-2,2)],studio,None,sweep)
bg.hide_select=True
bg.display_type='WIRE'
def camera(name,elev,az,distance,height,z,roll=0):
    data=bpy.data.cameras.new(name)
    ob=new(name,data,cameras)
    data.sensor_fit='VERTICAL';data.sensor_height=36
    data.lens=distance*36/height
    data.clip_start=.35;data.clip_end=5000
    data.display_size=12
    data.passepartout_alpha=1
    a,b=math.radians(az),math.radians(elev)
    ob.location=(distance*sin(a)*cos(b),-distance*cos(a)*cos(b),z+distance*sin(b))
    aim(ob,(0,0,z))
    ob.rotation_euler.rotate_axis('Z',math.radians(roll))
    return ob
front=camera('01   |   Hero',3.3,0,620,176,-.65)
angle=camera('02   |   Crown',39,17,299,99,48,-12)
back=camera('03   |   Reverse',5,180,620,176,-.7)
# Studio views can be selected in the Outliner and activated with Ctrl + Numpad 0.
under=camera('04   |   Base',-52,-13,272,99,-51,9)
sc.camera=front
for x in (studio,cameras):
    for ob in x.objects:
        if ob.type=='LIGHT':ob.show_in_front=False
for area in bpy.context.screen.areas:
    if area.type=='PROPERTIES':area.spaces.active.context='OBJECT'
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.clip_start=.15;space.clip_end=8000
        space.region_3d.view_distance=215
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=-7
        space.region_3d.view_rotation=front.rotation_euler.to_quaternion()
        space.overlay.show_overlays=False
        space.shading.type='SOLID'
        space.shading.light='STUDIO'
        space.shading.studio_light='paint.sl'
        space.shading.color_type='TEXTURE'
        space.shading.show_backface_culling=True
        space.shading.show_cavity=True
        space.shading.cavity_type='WORLD'
        space.shading.show_specular_highlight=True
        space.shading.background_type='VIEWPORT'
        space.shading.background_color=(.1,.11,.13)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
sc['Model reference']='Sumol Orange 330 mL. Reconstructed from asd.avif. Non-visible features follow representative 330 mL sleek and 202 end dimensions.'
sc['Can format']='https://www.crowncork.com/beverage-packaging/products/beverage-cans/113oz-330ml-crownsleek'
sc['End dimensions']='https://www.cancentral.com/standards/'
sc['Studio']='Edit LIGHTING > Custom Properties. Dark studio 0 to 1 changes the sweep and light balance.'
sc['Droplets']='Adjust Coverage and Size separately on Beads and Mist in Modifiers.'
sc['Inspection']='Use the four cameras or orbit in the viewport. Studio helpers are hidden using viewport overlays.'
sc.render.use_persistent_data=False
bpy.context.view_layer.update()
def render(name,cam,size,samples,dark=0,dest=out):
    sc.camera=cam
    rig['Dark studio']=float(dark);rig.update_tag()
    bpy.context.view_layer.update()
    sc.cycles.samples=samples
    r.resolution_x=size;r.resolution_y=int(size*1.25)
    r.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)
arg=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'test'
if arg=='test':
    render('proof',front,720,16)
    render('detail',angle,480,12,1)
elif arg=='save':
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Sumol Orange.blend'),compress=True)
