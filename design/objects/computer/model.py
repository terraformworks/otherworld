"""Smiling computer, 3D study.
blender -b -t 6 -P model.py -- OUTPUT_DIRECTORY [number-of-views]
One unit is a decimetre. Front looks along -Y. No external assets.
"""
import bpy, math, sys
from mathutils import Vector
from pathlib import Path

args = sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
views=int(args[1]) if len(args)>1 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.scale_length=.1

def material(name,colour,roughness=.46,metal=0,light=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*colour,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=roughness
    p.inputs['Metallic'].default_value=metal
    if light:
        p.inputs['Emission Color'].default_value=m.diffuse_color
        p.inputs['Emission Strength'].default_value=light
    return m

ivory=material('Warm porcelain ABS',(.76,.652,.514))
sides=material('Stone ABS',(.56,.463,.339))
dark=material('Graphite rubber',(.034,.028,.022),.78)
slot=material('Recess',(.063,.047,.027))
liner=material('Liner',(.24,.196,.13))
glass=material('Smoked tube',(.013,.045,.025),.23,.23)
led=material('Vermilion',(.85,.043,.004),.28,0,.44)
mint=material('Phosphor',(.27,.94,.21),.29,0,1.4)
screw=material('Nickel',(.32,.32,.32),.29,.86)
def cube(name,size,center,radius,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    b=bpy.context.object
    b.name=name
    b.dimensions=size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b.data.materials.append(mat)
    if radius:
        bevel=b.modifiers.new('Rolled edge','BEVEL')
        bevel.width=radius
        bevel.segments=6 if radius>.06 else 3
        b.modifiers.new('Normals','WEIGHTED_NORMAL')
    if mat==mint:b.visible_shadow=False
    return b

def disc(name,x,y,z,r,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=.026,location=(x,y,z),rotation=(math.pi/2,0,0))
    b=bpy.context.object
    b.name=name
    b.data.materials.append(m)
    b.modifiers.new('Chamfer','BEVEL').width=.005
    return b

for x in [-1.01,1.01]:
    for y in [-.92,.92]:
        cube('Rubber foot',(.4,.48,.14),(x,y,.075),.045,dark)
cube('Disk unit',(2.83,2.58,.89),(0,0,.57),.115,ivory)
cube('Parting line',(2.61,2.39,.07),(0,0,1.01),.033,liner)
cube('Cabinet',(2.70,2.33,2.21),(0,.10,2.11),.213,ivory)
cube('Rear case',(2.43,.55,1.96),(0,1.12,2.11),.19,sides)
# Sculpted aperture with a gently crowned tube. Rings share parameterisation.
def ring(width,height,y,exp):
    def f(t):return math.copysign(abs(t)**(2/exp),t)
    return [(width*f(math.cos(i*math.tau/96)),y,2.11+height*f(math.sin(i*math.tau/96))) for i in range(96)]
rings=[(1.3,1.03,-.82,12),(1.37,1.105,-.985,12),(1.37,1.105,-1.17,12),
       (1.347,1.081,-1.25,12),(1.292,1.026,-1.28,12),(1.12,.892,-1.28,8),
       (1.084,.854,-1.26,8),(1.035,.807,-1.173,7),(.99,.767,-1.148,7),
       (.96,.745,-1.16,6),(.85,.66,-1.21,5),(.65,.51,-1.25,5),(.42,.32,-1.276,4),(.15,.12,-1.29,3)]
verts=sum([ring(*r) for r in rings],[])
faces=[]
for j in range(len(rings)-1):
    for i in range(96):
        a=j*96+i;b=j*96+(i+1)%96
        faces.append((a,b,b+96,a+96))
faces.append(tuple(range(len(verts)-96,len(verts))))
mesh=bpy.data.meshes.new('CRT')
mesh.from_pydata(verts,[],faces)
for m in (ivory,sides,slot,glass):mesh.materials.append(m)
for face in mesh.polygons:
    j=face.index//96
    face.material_index=0 if j<6 else 1 if j<7 else 2 if j<9 else 3
    face.use_smooth=True
screen=bpy.data.objects.new('Curved glass and surround',mesh)
scene.collection.objects.link(screen)
for x in [-.285,.285]:
    cube('Eye',(.125,.006,.222),(x,-1.293,2.321),.002,mint)
for i,z in enumerate([2.03,1.94,1.85,1.85,1.85,1.85,1.85,1.94,2.03]):
    cube('Smile pixel',(.096,.006,.094),((i-4)*.096,-1.292,z),.002,mint)
cube('Drive bezel',(1.51,.059,.38),(.35,-1.29,.61),.028,sides)
cube('Drive opening',(1.32,.037,.074),(.35,-1.313,.674),.014,slot)
cube('Eject',(.32,.075,.132),(.804,-1.34,.521),.024,ivory)
disc('Status',-.92,-1.30,.584,.047,led)
for side in [-1,1]:
    for i in range(7):
        cube('Tube vent',(.021,1.06,.036),(side*1.347,.338,2.27+i*.084),.009,liner)
    for i in range(5):
        cube('Drive vent',(.021,1.38,.036),(side*1.411,.13,.35+i*.082),.009,liner)
for i in range(17):
    cube('Top vent',(.045,.72,.018),((i-8)*.102,.405,3.214),.009,liner)
for z in [1.48,2.74]:
    for x in [-.94,.94]:disc('Case screw',x,1.395,z,.03,screw)
for i in range(10):
    cube('Back vent',(1.52,.025,.041),(0,1.394,1.73+i*.086),.01,liner)
cube('Rear plate',(2.11,.032,.51),(0,1.29,.55),.015,sides)
for i in range(3):
    cube('Connector',(.39,.038,.163),(-.64+i*.53,1.315,.556),.018,slot)
    cube('Insert',(.31,.042,.085),(-.64+i*.53,1.316,.556),.01,liner)
cube('Power switch',(.225,.077,.265),(.816,1.33,.56),.03,dark)
cube('Power mark',(.018,.009,.069),(.816,1.371,.61),.003,ivory)
# Export only the object, meters, Y up.
bpy.ops.object.select_all(action='SELECT')
for obj in list(scene.objects):
    obj.location*=.1
    obj.scale*=.1
bpy.ops.export_scene.gltf(filepath=str(out/'computer.glb'),export_format='GLB',export_apply=True,export_yup=True)
for obj in list(scene.objects):
    obj.location*=10
    obj.scale*=10
def point(obj,xyz=(0,0,1.62)):
    obj.rotation_euler=(Vector(xyz)-obj.location).to_track_quat('-Z','Y').to_euler()
def softbox(xyz,size,power,tint):
    bpy.ops.object.light_add(type='AREA',location=xyz)
    l=bpy.context.object
    l.data.energy=power;l.data.size=size;l.data.color=tint;point(l)
softbox((-4,-4.5,6.2),3.8,635,(1,.95,.88))
softbox((4,1,6),4,430,(.73,.84,1))
softbox((1,5,4),3,550,(1,.94,.78))
scene.world=bpy.data.worlds.new('Sky')
scene.world.color=(.43,.49,.57)
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
cam.data.lens=72
scene.render.engine='CYCLES'
scene.cycles.samples=14
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.render.resolution_x=scene.render.resolution_y=576
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
for i in range(views):
    angle=math.radians(29)+math.tau*i/views
    cam.location=(9.61*math.sin(angle),-9.61*math.cos(angle),3.28)
    point(cam)
    scene.render.filepath=str(out/f'{i:02d}.png')
    bpy.ops.render.render(write_still=True)
