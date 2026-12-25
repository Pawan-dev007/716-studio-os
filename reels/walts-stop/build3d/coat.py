# coat.py : takes the coat off Walt, hangs it on a hook and lets it settle as cloth. saves coat.blend
import bpy,sys,math,time,numpy as np,bmesh; sys.path.insert(0,'/tmp/claude-0/s/371896340450/scratchpad/tsg'); bpy.ops.wm.read_factory_settings(use_empty=True); from yard import *; from actor import Walt
T0=time.time(); W=Walt(D+'walt2.blend'); sc=bpy.context.scene; HEM=float(sys.argv[1]) if len(sys.argv)>1 else -.026
B=next(o for o in W.obs if o.name.startswith('Body')); n=len(B.data.vertices); co=np.empty(n*3,'f'); B.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); x,yb,z=co.T; gl=np.empty(n,'f'); B.data.attributes['glove'].data.foreach_get('value',gl)
arm=np.abs(x)>.25+.55*np.clip(.15-z,0,1)*0; rr=np.hypot(x,-yb+.06); keep=((z>HEM-.05)|(np.abs(x)>.36))&~((z>.60)&(rr<.058))&(z<.70)
def uvv(name):
    l=B.data.uv_layers[name].data; a=np.empty(len(l)*2,'f'); l.foreach_get('uv',a); li=np.empty(len(l),'i'); B.data.loops.foreach_get('vertex_index',li); o=np.zeros((n,2)); o[li]=a.reshape(-1,2); return o
def samp(f,uv): im=bpy.data.images.load(D+f); w,h=im.size; px=np.empty(w*h*4,'f'); im.pixels.foreach_get(px); px=px.reshape(h,w,4); return px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1),:3]
wf=np.empty(n,'f'); B.data.attributes['wf'].data.foreach_get('value',wf); wb=np.empty(n,'f'); B.data.attributes['wb'].data.foreach_get('value',wb); cf=np.where((wf>wb)[:,None],samp('wa-front.png',uvv('front')),samp('wa-back.png',uvv('back')))
rg=cf[:,0]/np.maximum(cf[:,1],.01); rb_=cf[:,0]/np.maximum(cf[:,2],.01); trouser=(rb_<1.25)&(np.abs(x)<.26); print('hem: share of coat colour by height',[(round(h,2),round(float((~trouser[(np.abs(z-h)<.01)&(np.abs(x)<.24)]).mean()),2)) for h in np.arange(-.14,.08,.02)])
keep&=~((z>.505)&(np.abs(x)<.06)&(rg<1.12)&(yb<.02))&~((z>.575)&(rr<.071)&(yb<.075))
nr=np.empty(n*3,'f'); B.data.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3); rad=np.stack([x*.55,yb-.055,0*x],1); inner=(np.abs(x)<.36)&(z<.42)&((nr*rad).sum(1)<-.15*np.linalg.norm(rad,axis=1))
for g in(1,-1):
    a=np.array([.338*g,.080,.235]); u=np.array([.144*g,-.068,-.26]); u/=np.linalg.norm(u); q=co-a; rd=q-(q@u)[:,None]*u; inner|=(x*g>.34)&(z<.24)&((nr*rd).sum(1)<-.2*np.linalg.norm(rd,axis=1))
print('inside faces removed',inner.sum()); keep&=~inner; B.data.attributes.new('rest0','FLOAT_VECTOR','POINT').data.foreach_set('vector',co.ravel()); W.solve(hands={'L':(.30,-.02,-.22),'R':(-.30,-.02,-.22)},feet={'L':(.15,0,0,0),'R':(-.15,0,0,0)},shaft=V((0,1,0)),elbow=(1,.6,0)); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(B.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); print('verts',n,len(me.vertices))
C=bpy.data.objects.new('Coat',me); sc.collection.objects.link(C); pc=np.empty(n*3,'f'); me.vertices.foreach_get('co',pc); me.attributes.new('posed','FLOAT_VECTOR','POINT').data.foreach_set('vector',pc); b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.where(~keep)[0]],context='VERTS')
# straight hem and cuffs, cut on the arms-out shape, then back to the arms-down shape
L_=b.verts.layers.float_vector['posed']; K_=b.verts.layers.float_vector['rest0']
for v in b.verts: v.co=v[K_]
def cut(sel,p,n): vs=[v for v in b.verts if sel(v.co)]; q=set(vs); fs=[f for f in b.faces if all(v in q for v in f.verts)]; es={e for f in fs for e in f.edges}; bmesh.ops.bisect_plane(b,geom=vs+list(es)+fs,plane_co=p,plane_no=n,clear_outer=True)
cut(lambda c:abs(c.x)<.36 and c.z<.2,(0,0,HEM),(0,0,-1))
for g in(1,-1): cut(lambda c:c.x*g>.36,(g*(.482-.485*.012),0,-.025+.853*.012),(g*.485,0,-.853))
for v in b.verts: v.co=v[L_]
# biggest piece only
seen=set(); best=[]
for v in b.verts:
    if v in seen: continue
    st=[v]; seen.add(v); g=[]
    while st:
        q=st.pop(); g.append(q)
        for e in q.link_edges:
            r=e.other_vert(q)
            if r not in seen: seen.add(r); st.append(r)
    if len(g)>len(best): best=g
bs=set(best); bmesh.ops.delete(b,geom=[v for v in b.verts if v not in bs],context='VERTS'); b.to_mesh(me); b.free()
for o in W.obs: bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=C; C.select_set(True); md=C.modifiers.new('d','DECIMATE'); md.ratio=.14; bpy.ops.object.modifier_apply(modifier='d'); C.vertex_groups.clear(); m=len(me.vertices); co=np.empty(m*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); print('coat',m,co.min(0),co.max(0))
np.save(D+'coat-rest.npy',co)
# the loop at the back of the collar goes over the hook. back of the coat faces the wall (+y)
top=co[(co[:,1]>.03)&(np.abs(co[:,0])<.05)]; hz=top[:,2].max(); P=np.array([0,top[top[:,2]>hz-.03][:,1].mean(),hz]); dist=np.linalg.norm((co-P)*(1,.6,1),axis=1); g=C.vertex_groups.new(name='pin'); [g.add([int(i)],1.0,'REPLACE') for i in np.where(dist<.028)[0]]; print('pin at',P,(dist<.028).sum())
wall=box('wallc',-2,2,co[:,1].max()+.012,co[:,1].max()+.4,-2,2,None or solid('w',(.3,.3,.3)),0); wall.modifiers.new('c','COLLISION'); wall.collision.thickness_outer=.008; wall.collision.cloth_friction=12
q=C.modifiers.new('cloth','CLOTH'); s=q.settings; s.quality=6; s.mass=.55; s.air_damping=3; s.tension_stiffness=18; s.compression_stiffness=9; s.shear_stiffness=6; s.bending_stiffness=1.6; s.tension_damping=8; s.bending_damping=1; s.vertex_group_mass='pin'; s.pin_stiffness=1; k=q.collision_settings; k.use_self_collision=True; k.self_distance_min=.004; k.distance_min=.006; k.collision_quality=2; q.point_cache.frame_start=1; q.point_cache.frame_end=90
for f in range(1,71): sc.frame_set(f); (f%14==0) and print('cloth',f,round(time.time()-T0,1),flush=True)
bpy.ops.object.modifier_apply(modifier='cloth'); np.save(D+'coat-hung.npy',np.array([v.co for v in me.vertices])); C.data.shade_smooth(); C['hook']=list(map(float,P)); bpy.data.objects.remove(wall)
bpy.data.libraries.write(D+'coat.blend',{C}); print('saved',round(time.time()-T0,1))
mesh('fl',[(-9,.35,-5),(9,.35,-5),(9,.35,5),(-9,.35,5)],[(0,1,2,3)],solid('g',(.25,.27,.27),.8)); light('AREA',(-2,-2.5,2),(1,.9,.8),120,1,(0,0,.2)); light('AREA',(2.5,-1.5,.5),(.6,.75,1),50,1,(0,0,.2)); sky(.5); c=bpy.data.cameras.new('c'); kk=bpy.data.objects.new('c',c); sc.collection.objects.link(kk); sc.camera=kk; kk.location=(0,-3.2,.35); kk.rotation_euler=(V((0,0,.18))-kk.location).to_track_quat('-Z','Y').to_euler(); c.lens=85; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=560; sc.render.resolution_y=760; sc.view_settings.view_transform='AgX'; sc.render.filepath=D+'coat.png'; bpy.ops.render.render(write_still=True)
