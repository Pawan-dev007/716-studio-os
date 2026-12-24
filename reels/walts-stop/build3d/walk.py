# walk.py who first last : a looping walk seen by a following camera, frames to w-####.png
import bpy,sys,math; from mathutils import Vector as V,Matrix; D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.open_mainfile(filepath=D+sys.argv[1]+'.blend'); sc=bpy.context.scene; G=bpy.data.objects['Rig']; R=math.radians; X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def turn(b,ax,deg):
    bpy.context.view_layer.update(); p=G.pose.bones[b]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(R(deg),4,V(ax))@Matrix.Translation(-h)@p.matrix
def gait(t):
    # t in cycles. negative thigh angle swings the leg forward
    for b in G.pose.bones: b.matrix_basis.identity()
    s=math.sin; c=2*math.pi*t; turn('hips',Z,4*s(c)); turn('spine',X,5); turn('chest',Z,-7*s(c)); turn('head',Z,3*s(c)); turn('head',X,-3)
    for k,ph in (('L',0),('R',math.pi)):
        a=-21*s(c+ph)-2; turn('thigh.'+k,X,a); kn=6+40*max(0,s(c+ph-math.pi*.5+math.pi))**1.6 if 0 else 6+42*max(0,math.cos(c+ph+.35))**1.5; turn('shin.'+k,X,kn); turn('foot.'+k,X,-(a+kn)*.75-8*max(0,s(c+ph)))
        turn('arm.'+k,X,17*s(c+ph)); turn('fore.'+k,X,-14+8*s(c+ph)); turn('arm.'+k,Y,-5 if k=='L' else 5)
    bpy.context.view_layer.update(); low=min(min(G.pose.bones['foot.'+k].tail.z,G.pose.bones['foot.'+k].head.z-.09) for k in 'LR'); G.location.z=-.92-low
for e,r in ((3.2,(50,0,-40)),(1.4,(62,0,75)),(1.8,(-55,0,20))):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.2; q=bpy.data.objects.new('s',l); q.rotation_euler=[R(z) for z in r]; sc.collection.objects.link(q)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.955)); f=bpy.context.object; m=bpy.data.materials.new('f'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.62,.63,.65,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; f.data.materials.append(m)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.78,.80,.84,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
c=bpy.data.cameras.new('c'); c.lens=70; k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); sc.camera=k
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.render.resolution_x=540; sc.render.resolution_y=960; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=True; sc.render.threads_mode='AUTO'
for i in range(int(sys.argv[2]),int(sys.argv[3])):
    gait(i/26); a=R(38-i*.55); k.location=(-math.sin(a)*4.6,-math.cos(a)*4.6,.25); k.rotation_euler=(V((0,0,-.02))-k.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=D+'w-%04d.png'%i; bpy.ops.render.render(write_still=True)
