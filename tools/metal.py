def add_metal():
    """Machined parts of a 202 beverage-can end. Millimetres, Z up, front -Y."""
    import bpy
    from math import tau, cos, sin, hypot
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon

    def alloy(name, color, roughness, linear=False, gain=1):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.diffuse_color = (*color, 1)
        m.metallic, m.roughness = .92, roughness
        tree = m.node_tree
        p = tree.nodes.get("Principled BSDF")
        p.location = (360, 250)
        tree.nodes.get("Material Output").location = (680, 250)
        p.inputs['Base Color'].default_value = (*color, 1)
        p.inputs['Metallic'].default_value = .92
        p.inputs['Roughness'].default_value = roughness
        if not gain:
            return m
        def node(kind, x, y, label):
            n = tree.nodes.new("ShaderNode"+kind)
            n.location, n.label = (x,y), label
            return n
        link = tree.links.new
        coord = node('TexCoord', -880, 230, 'Coordinates in millimetres')
        wave = node('TexWave', -640, 250, 'Rolled stock' if linear else 'Circular tooling')
        if linear:
            wave.wave_type = 'BANDS'
            wave.bands_direction = 'X'
        else:
            wave.wave_type = 'RINGS'
            wave.rings_direction = 'Z'
        wave.inputs['Scale'].default_value = 5.4
        wave.inputs['Distortion'].default_value = 5.7
        wave.inputs['Detail Scale'].default_value = 3.2
        wave.inputs['Detail'].default_value = 2.
        link(coord.outputs['Object'], wave.inputs['Vector'])
        noise = node('TexNoise', -640, -200, 'Satin grain')
        noise.inputs['Scale'].default_value = 18
        noise.inputs['Detail'].default_value = 2.
        link(coord.outputs['Object'], noise.inputs['Vector'])
        grain = node('MixRGB', -380, 240, 'Brushed aluminum')
        grain.inputs[0].default_value = .60
        link(wave.outputs[0], grain.inputs[1])
        link(noise.outputs[0], grain.inputs[2])
        remap = node('Math', -120, 300, 'Polish variation')
        remap.operation = 'MULTIPLY_ADD'
        remap.inputs[1].default_value = .115 * gain
        remap.inputs[2].default_value = roughness - .0575 * gain
        link(grain.outputs[0], remap.inputs[0])
        link(remap.outputs[0], p.inputs['Roughness'])
        bump = node('Bump', -120, 45, 'Micro-striations')
        bump.inputs['Strength'].default_value = .24 * gain
        bump.inputs['Distance'].default_value = .0032
        link(grain.outputs[0], bump.inputs['Height'])
        link(bump.outputs[0], p.inputs['Normal'])
        return m

    silver = alloy("Aluminum  ·  spun satin", (.81,.834,.854), .22)
    score = alloy("Aluminum  ·  deep scoring", (.155,.166,.183), .32, gain=0)
    tab_metal = alloy("Aluminum  ·  rolled strip", (.85,.867,.88), .235, True)
    objects = []
    seam_z = 73.0
    channel_z = seam_z - 6.86
    panel_z = channel_z + 2.29

    # Each ring runs counterclockwise in plan. Section profiles run from
    # outside to inside on upward faces, and inside to outside underneath.
    class Part:
        def __init__(self):
            self.verts, self.faces, self.dark = [], [], []
        def skin(self, path, profile, *, tab=False, dark=()):
            n = len(path)
            outward = []
            for i in range(n):
                x0,y0 = path[i-1]
                x1,y1 = path[(i+1) % n]
                dx,dy = x1-x0,y1-y0
                length = hypot(dx,dy)
                outward.append((dy/length,-dx/length))
            rings = []
            for k,(offset,z) in enumerate(profile):
                base = len(self.verts)
                for (x,y),(nx,ny) in zip(path,outward):
                    u,v = x+nx*offset,y+ny*offset
                    self.verts.append((u,v,z+panel_z+.245+.033*v if tab else z))
                row = list(range(base,base+n))
                if rings:
                    prev = rings[-1]
                    if k in dark:
                        self.dark.extend(range(len(self.faces),len(self.faces)+n))
                    self.faces.extend((prev[j-1],prev[j],row[j],row[j-1]) for j in range(n))
                rings.append(row)
            return rings[0], rings[-1]

        def lathe(self, profile, count=192, cy=0, dark=()):
            path = [(cos(tau*i/count),cy+sin(tau*i/count)) for i in range(count)]
            return self.skin(path, [(r-1,z) for r,z in profile], dark=dark)

        def cap(self, outer, *holes, bottom=False):
            if not holes:
                self.faces.append(tuple(reversed(outer) if bottom else outer))
                return
            loops = [outer, *holes]
            xy = [[Vector(self.verts[i][:2]) for i in ring] for ring in loops]
            ids = [i for ring in loops for i in ring]
            for a,b,c in tessellate_polygon(xy):
                i,j,k = ids[a],ids[b],ids[c]
                x,y,_ = self.verts[i]
                u,v,_ = self.verts[j]
                q,r,_ = self.verts[k]
                ccw = (u-x)*(r-y) > (v-y)*(q-x)
                self.faces.append((i,j,k) if ccw != bottom else (i,k,j))

        def finish(self, name, material=silver):
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(self.verts, [], self.faces)
            mesh.materials.append(material)
            if self.dark:
                mesh.materials.append(score)
                for i in self.dark:
                    mesh.polygons[i].material_index = 1
            mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
            mesh.update()
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.collection.objects.link(obj)
            objects.append(obj)

    def shape(start, *segments, n=14):
        """Piecewise cubic outline with uniform arc spacing for the rolled edge."""
        points = [start]
        for ax,ay,bx,by,x,y in segments:
            x0,y0 = points[-1]
            for i in range(1,n+1):
                t = i/n
                s = 1-t
                points.append((s**3*x0+3*t*s*s*ax+3*t*t*s*bx+t**3*x,
                               s**3*y0+3*t*s*s*ay+3*t*t*s*by+t**3*y))
        length = [0.]
        for (x0,y0),(x1,y1) in zip(points,points[1:]):
            length.append(length[-1]+hypot(x1-x0,y1-y0))
        result = []
        j = 1
        for i in range(len(points)-1):
            d = length[-1]*i/(len(points)-1)
            while length[j] < d:
                j += 1
            t = (d-length[j-1])/(length[j]-length[j-1])
            result.append(tuple(a+(b-a)*t for a,b in zip(points[j-1],points[j])))
        area = sum(result[i-1][0]*p[1]-result[i-1][1]*p[0] for i,p in enumerate(result))
        return result if area>0 else result[::-1]

    # Concave pressure dome, annular foot and the narrow polished shoulder.
    base = Part()
    dome = [(.32,-67.25), (.55,-67.25)]
    for i in range(1,29):
        t = i/28
        dome.append((.55+19.65*t,-67.25-3.13*t*t-.25*t**6))
    # 46.23 mm standing circle between the tangent points of the rolled foot.
    underside,_ = base.lathe(dome+[
        (20.58,-70.81),(20.91,-71.017),(21.20,-71.28),(21.44,-71.59),
        (21.68,-72.07),(21.89,-72.448),(22.089,-72.697),(22.32,-72.868),
        (22.543,-72.959),(22.746,-72.993),(22.895,-73.0),(23.335,-73.0),
        (23.46,-72.984),(23.62,-72.931),(23.765,-72.836),(23.912,-72.69),
        (24.012,-72.537),(24.085,-72.352),(24.13,-72.104),(24.17,-71.69),
        (24.235,-71.24),(24.317,-70.945),(24.43,-70.738),(24.62,-70.56),
        (24.745,-70.421),(24.81,-70.29),(24.81,-70.12),(24.77,-70.0),
        (24.67,-69.90),(24.37,-69.79)])
    base.cap(underside,bottom=True)
    base.finish("Base  ·  pressure dome and foot")

    # B64-style end. The closed double seam overlaps the painted neck.
    # The 12-degree chuck wall runs down into a 0.51 mm fillet.
    lid = Part()
    _, panel = lid.lathe([
        (25.93,70.56),(26.27,70.56),(26.49,70.581),(26.67,70.627),
        (26.818,70.724),(26.926,70.863),(26.98,71.04),(26.998,71.28),
        (27.00,71.96),(26.986,72.222),(26.947,72.421),(26.859,72.623),
        (26.737,72.787),(26.569,72.903),(26.369,72.976),(26.16,seam_z),
        (25.953,72.976),(25.763,72.903),(25.607,72.776),(25.496,72.588),
        (25.435,72.391),(25.419,72.17),(25.407,71.68),(25.365,71.33),
        (25.301,71.02),(25.084,70.0),(24.765,68.50),(24.45,67.02),
        (24.349,66.544),(24.29,66.393),(24.185,66.266),(24.034,66.174),
        (23.85,channel_z),(23.683,66.168),(23.536,66.248),(23.43,66.36),
        (23.358,66.508),(23.28,66.84),(23.135,67.48),(23.016,67.93),
        (22.877,68.229),(22.649,68.493),(22.355,68.652),(22.076,68.699),
        (21.679,68.704),(21.425,68.676),(21.203,68.604),(20.95,68.507),
        (20.72,68.453),(20.42,68.435),(19.95,panel_z),(19.64,panel_z)])

    # A full-depth stamped score and a recessed finger well. Both replace
    # patches of the top surface, rather than lying above it.
    opening = shape((0,-17.35),
        (5.5,-17.35,10.05,-14.45,10.05,-10.65),
        (10.05,-7.10,7.50,-6.23,6.52,-3.93),
        (6.05,-2.83,5.50,-2.25,4.0,-2.25),
        (1.60,-2.25,-2.60,-2.25,-4.58,-2.42),
        (-7.68,-2.68,-10.30,-7.05,-10.30,-10.22),
        (-10.30,-14.55,-5.80,-17.35,0,-17.35), n=22)
    mouth,inside = lid.skin(opening,[
        (.75,panel_z),(.57,panel_z),(.43,68.455),(.30,68.477),(.19,68.477),
        (.108,68.425),(.058,68.303),(-.012,68.272),(-.082,68.31),
        (-.162,68.385),(-.26,68.403),(-.40,68.398),(-.57,68.312),
        (-.78,68.18),(-.96,68.128),(-1.16,68.12),(-1.29,68.12)], dark=(6,7,8,9))
    lid.cap(inside)
    well = shape((0,3.83),
        (3.40,3.83,4.75,2.38,7.33,2.38),
        (10.16,2.38,10.95,4.53,10.95,7.56),
        (10.95,13.64,5.23,17.92,0,17.92),
        (-5.23,17.92,-10.95,13.64,-10.95,7.56),
        (-10.95,4.53,-10.16,2.38,-7.33,2.38),
        (-4.75,2.38,-3.40,3.83,0,3.83), n=17)
    grip, hollow = lid.skin(well,[
        (.4,panel_z),(.19,panel_z),(0,68.411),(-.22,68.35),(-.43,68.219),
        (-.79,67.91),(-1.03,67.77),(-1.31,67.699),(-1.64,67.68),(-1.9,67.68)])
    lid.cap(hollow)
    lid.cap(panel, mouth[::-1], grip[::-1])
    lid.finish("End  ·  double seam, countersink and scored aperture")

    # The curled stay-on tab has a real finger opening, a pierced U-shaped
    # flexure around the rivet and a reinforced rim above a sunken web.
    tab = Part()
    body = shape((0,-5.85),
        (2.54,-5.85,4.97,-5.64,5.87,-4.40),
        (6.64,-3.35,6.51,-1.47,6.32,.53),
        (6.10,2.74,7.24,6.90,7.24,10.87),
        (7.24,15.10,4.97,17.66,0,17.66),
        (-4.97,17.66,-7.24,15.10,-7.24,10.87),
        (-7.24,6.90,-6.10,2.74,-6.32,.53),
        (-6.51,-1.47,-6.64,-3.35,-5.87,-4.40),
        (-4.97,-5.64,-2.54,-5.85,0,-5.85), n=18)
    hole = shape((0,5.87),
        (3.15,5.87,4.68,6.96,4.68,9.24),
        (4.68,12.95,4.29,14.95,0,14.95),
        (-4.29,14.95,-4.68,12.95,-4.68,9.24),
        (-4.68,6.96,-3.15,5.87,0,5.87), n=25)
    slot = shape((0,4.09),
        (-2.62,4.09,-4.31,2.10,-4.31,-.23),
        (-4.31,-1.41,-4.19,-1.88,-3.60,-1.88),
        (-2.97,-1.88,-2.96,-1.36,-2.96,-.72),
        (-2.96,1.52,-1.92,2.77,0,2.77),
        (1.92,2.77,2.96,1.52,2.96,-.72),
        (2.96,-1.36,2.97,-1.88,3.60,-1.88),
        (4.19,-1.88,4.31,-1.41,4.31,-.23),
        (4.31,2.10,2.62,4.09,0,4.09), n=18)
    outer_roll = [(-.62,.054),(-.39,.054),(-.17,.085),(-.031,.153),
                  (.055,.26),(.084,.414),(.045,.569),(-.049,.683),
                  (-.184,.751),(-.32,.77),(-.47,.737),(-.58,.65),
                  (-.70,.497),(-.815,.428),(-.934,.405),(-1.004,.405)]
    finger_roll = [(-.50,.054),(-.32,.054),(-.17,.092),(-.04,.18),
                   (.031,.324),(.04,.44),(.01,.55),(-.06,.661),
                   (-.17,.72),(-.29,.737),(-.41,.701),(-.505,.603),
                   (-.60,.479),(-.701,.417),(-.80,.405),(-.94,.405)]
    under, top = tab.skin(body,outer_roll,tab=True)
    low, high = tab.skin(hole[::-1],finger_roll,tab=True)
    low_u, high_u = tab.skin(slot[::-1],[
        (-.14,.054),(-.08,.054),(-.024,.08),(0,.14),
        (0,.329),(-.024,.381),(-.083,.405),(-.146,.405)],tab=True)
    eye = [(1.52*cos(-tau*i/64),.25+1.52*sin(-tau*i/64)) for i in range(64)]
    low_eye, high_eye = tab.skin(eye,[
        (-.10,.054),(-.042,.054),(0,.095),(0,.355),(-.036,.397),(-.10,.405)],tab=True)
    tab.cap(under,low,low_u,low_eye,bottom=True)
    tab.cap(top,high,high_u,high_eye)
    tab.finish("Pull tab  ·  pierced and curled",tab_metal)

    rivet = Part()
    _,button = rivet.lathe([
        (1.493,68.35),(1.493,69.036),(1.60,69.081),(1.906,69.102),
        (2.008,69.161),(2.046,69.215),(2.019,69.309),(1.934,69.396),
        (1.80,69.459),(1.66,69.469),(1.49,69.423),(1.33,69.373),
        (1.13,69.369),(.94,69.405),(.75,69.449),(.53,69.465),(.34,69.465)],
        count=96,cy=.25)
    # Mate the underside of the head to the slightly inclined tab.
    rivet.verts = [(x,y,z+.033*y*max(0,min(1,(69.37-z)/.20)))
                   for x,y,z in rivet.verts]
    rivet.cap(button)
    rivet.finish("Rivet  ·  peened head")
    return objects
