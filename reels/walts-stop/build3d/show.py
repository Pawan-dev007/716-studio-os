# show.py mesh.ply cut.png col.npz out.png
import bpy,sys,math,numpy as np; from mathutils import Matrix
f,img,cz,out=sys.argv[1:5]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.wm.ply_import(filepath=f); o=bpy.context.object; me=o.data; me.transform(Matrix.Rotation(math.pi/2,4,'X')); me.shade_smooth(); d=np.load(cz); n=len(me.vertices); assert n==len(d['ok']),(n,len(d['ok']))
li=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',li); me.uv_layers.new(name='front').data.foreach_set('uv',np.stack([d['u'],d['v']],1)[li].astype('f').ravel())
c=d['c']; lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); A=me.attributes.new('fill','FLOAT_COLOR','POINT'); A.data.foreach_set('color',np.c_[lin,np.ones(n)].astype('f').ravel()); me.attributes.new('w','FLOAT','POINT').data.foreach_set('value',d['ok'].astype('f'))
m=bpy.data.materials.new('m'); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); a1=N.nodes.new('ShaderNodeAttribute'); a1.attribute_name='fill'; a2=N.nodes.new('ShaderNodeAttribute'); a2.attribute_name='w'; x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'
N.links.new(a2.outputs['Fac'],x.inputs[0]); N.links.new(a1.outputs['Color'],x.inputs[6]); N.links.new(t.outputs[0],x.inputs[7]); N.links.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Scale'].default_value=.02; me.materials.append(m)
def fur(name,mask,cnt,long,rad,cols,down,seed):
    r=np.random.default_rng(seed); co=np.empty(n*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,'f'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); w=np.clip(mask,0,1).astype('d'); i=r.choice(n,cnt,p=w/w.sum()); b0=co[i]+r.normal(0,.002,(cnt,3)); g=no[i]*.55+np.array(down)*.75+r.normal(0,.16,(cnt,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); L=(long*r.uniform(.6,1.2,cnt)*(.4+.6*w[i]))[:,None]; P=np.stack([b0-no[i]*.002,b0+g*L*.5+no[i]*L*.10,b0+g*L],1)
    h=bpy.data.hair_curves.new(name); h.add_curves([3]*cnt); h.attributes['position'].data.foreach_set('vector',P.astype('f').ravel()); (h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.tile([rad,rad*.8,rad*.15],cnt).astype('f'))
    q=bpy.data.materials.new(name); q.use_nodes=True; N=q.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55; hi=N.nodes.new('ShaderNodeHairInfo'); cr=N.nodes.new('ShaderNodeValToRGB'); N.links.new(hi.outputs['Random'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); e=cr.color_ramp.elements; e[0].color=(*cols[0],1); e[1].color=(*cols[1],1); h.materials.append(q); return bpy.data.objects.new(name,h)
F=[] if d['hair'].max()==0 else [fur('hair',d['hair'],150000,.017,.0011,((.045,.042,.040),(.42,.41,.40)),(0,.25,-.55),1),fur('beard',d['beard'],38000,.013,.0011,((.06,.055,.05),(.60,.58,.55)),(0,-.05,-.85),2)]
X=0
for a in (0,-35,-80,180):
    k=o.copy(); sc.collection.objects.link(k); k.rotation_euler=(0,0,math.radians(a)); k.location=(X,0,0)
    for h in F:
        j=h.copy(); sc.collection.objects.link(j); j.rotation_euler=k.rotation_euler; j.location=k.location
    X+=1.95
bpy.data.objects.remove(o)
for e,r in ((2.6,(50,0,-35)),(1.2,(60,0,70)),(1.0,(-50,0,0))):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.4; q=bpy.data.objects.new('s',l); q.rotation_euler=[math.radians(z) for z in r]; sc.collection.objects.link(q)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=8; k=bpy.data.objects.new('c',c); k.location=(2.92,-14,0); k.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(k); sc.camera=k
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=2400; sc.render.resolution_y=640; sc.view_settings.view_transform='Standard'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
