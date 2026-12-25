# pose.py who out.png : rest, walk and shovel poses side by side
import bpy,sys,math; from mathutils import Vector as V,Quaternion as Q,Matrix; D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.open_mainfile(filepath=D+sys.argv[1]+'.blend'); sc=bpy.context.scene; G=bpy.data.objects['Rig']; R=math.radians
def turn(b,ax,deg):
    # rotate a bone about a world axis through its own joint
    bpy.context.view_layer.update(); p=G.pose.bones[b]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(R(deg),4,V(ax))@Matrix.Translation(-h)@p.matrix
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
D1=[('arm.L',Y,27),('arm.R',Y,-27)]; F_=lambda a:[(f+s,ax,a*g) for s,g in(('.L',1),('.R',-1)) for f,ax in(('fing1',Y),('fing2',Y))]
P={'rest':[],'walk':D1+F_(18)+[('thigh.L',X,-26),('shin.L',X,12),('thigh.R',X,20),('shin.R',X,30),('arm.L',X,22),('fore.L',X,-12),('arm.R',X,-24),('fore.R',X,-28),('spine',X,4),('head',Z,-14)],
'dig':F_(55)+[('arm.L',Y,20),('arm.R',Y,-20),('spine',X,20),('chest',X,16),('neck',X,-8),('head',X,-10),('thigh.L',X,-34),('shin.L',X,38),('foot.L',X,-6),('thigh.R',X,6),('shin.R',X,24),('arm.L',X,-52),('fore.L',X,-30),('arm.R',X,-28),('fore.R',X,-62)]}
for e,r in ((3.0,(50,0,-40)),(1.4,(62,0,75)),(1.6,(-55,0,20))):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.3; q=bpy.data.objects.new('s',l); q.rotation_euler=[R(z) for z in r]; sc.collection.objects.link(q)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
c=bpy.data.cameras.new('c'); c.lens=85; k=bpy.data.objects.new('c',c); a=R(28); k.location=(math.sin(a)*-6.2,-math.cos(a)*6.2,.15); k.rotation_euler=(V((0,0,-.02))-k.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(k); sc.camera=k
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.resolution_x=640; sc.render.resolution_y=1000; sc.view_settings.view_transform='Standard'
for n in [a_ for a_ in sys.argv[2:] if a_!='flip']:
    for b in G.pose.bones: b.matrix_basis.identity()
    for t in P[n]: turn(*t)
    if n=='rest': k.location=(-1.5*(-1 if 'flip' in sys.argv else 1),-1.6,.75); k.rotation_euler=(V((0,0,.70))-k.location).to_track_quat('-Z','Y').to_euler() # CLOSE
    else: k.location=(math.sin(a)*-6.2,-math.cos(a)*6.2,.15); k.rotation_euler=(V((0,0,-.02))-k.location).to_track_quat('-Z','Y').to_euler(); c.lens=112
    sc.render.filepath=D+'p-'+n+'.png'; bpy.ops.render.render(write_still=True)
