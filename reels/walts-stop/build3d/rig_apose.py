# rig_apose.py : Walt from the arms-out drawing. body + detailed head + hat + gloves, skeleton with fingers, saves walt2.blend
import bpy,sys,math,time,numpy as np; from mathutils import Vector as V
T=time.time(); who='walt'; D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
S=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); lin=lambda c:np.where(c<=.04045,c/12.92,((np.clip(c,0,1)+.055)/1.055)**2.4)
def get(f):
    bpy.ops.wm.ply_import(filepath=D+f); o=bpy.context.object; me=o.data; n=len(me.vertices); c=np.empty(n*3,'f'); me.vertices.foreach_get('co',c); return o,me,c.reshape(-1,3)
def put(me,p): me.vertices.foreach_set('co',np.c_[p[:,0],-p[:,2],p[:,1]].astype('f').ravel()); me.update(); me.shade_smooth()
def uv(me,name,u,v):
    li=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',li); me.uv_layers.new(name=name).data.foreach_set('uv',np.stack([u,v],1)[li].astype('f').ravel())
def fl(me,name,v): me.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',v.astype('f'))
def col(me,name,c): me.attributes.new(name,'FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[lin(c),np.ones(len(c))].astype('f').ravel())
def drop(o,kill):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.where(kill)[0]],context='VERTS'); b.to_mesh(o.data); b.free()
def mat(name,layers,rough,sss,bump):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; a=N.nodes.new('ShaderNodeAttribute'); a.attribute_name='fill'; c=a.outputs['Color']
    for im,u,w in layers:
        t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+im); t.image.pack(); q=N.nodes.new('ShaderNodeUVMap'); q.uv_map=u; N.links.new(q.outputs[0],t.inputs[0]); f=N.nodes.new('ShaderNodeAttribute'); f.attribute_name=w; x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; N.links.new(f.outputs['Fac'],x.inputs[0]); N.links.new(c,x.inputs[6]); N.links.new(t.outputs[0],x.inputs[7]); c=x.outputs[2]
    N.links.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.006
    if bump: g=N.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=420; g.inputs['Detail'].default_value=2; tc=N.nodes.new('ShaderNodeTexCoord'); N.links.new(tc.outputs['Object'],g.inputs['Vector']); h=N.nodes.new('ShaderNodeBump'); h.inputs['Strength'].default_value=bump; h.inputs['Distance'].default_value=.002; N.links.new(g.outputs[0],h.inputs['Height']); N.links.new(h.outputs[0],b.inputs['Normal']); b.inputs['Sheen Weight'].default_value=.15
    return m

# body
B,me,p=get('wa-f.ply'); d=np.load(D+'wa-c.npz'); x,y,z=p.T; C=d['c'].copy(); sf,sb=d['sf'].copy(),d['sb'].copy(); nr=np.empty(len(p)*3,'f'); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
ed=np.empty(len(me.edges)*2,'i'); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); dg=np.bincount(ed.ravel(),minlength=len(p)).astype('f')
def spread(v,k):
    v=v.astype('f').copy()
    for _ in range(k): v=.4*v+.6*(np.bincount(ed[:,0],v[ed[:,1]],len(p))+np.bincount(ed[:,1],v[ed[:,0]],len(p)))/dg
    return v
rr=np.hypot(x,z+.06)
# winter gloves: painted over the hands and made a little thicker
gl=np.maximum(S(-.035,-.055,y),S(.72,.64,C[:,1]/np.maximum(C[:,0],.01))*(y<.05))*(np.abs(x)>.38); gl=S(.30,.62,spread(gl,14))*(np.abs(x)>.38); gl=np.maximum(gl,(((np.abs(x)-.482)*.485+(y+.025)*-.853)>.012)*(np.abs(x)>.40)); C=C*(1-gl[:,None])+np.array([.17,.12,.085])*gl[:,None]; sf*=1-gl; sb*=1-gl; P=p+nr*(gl*.0055)[:,None]
nk=S(.625,.645,y+.25*np.clip(-z-.02,0,.1))*S(.074,.064,rr); C=C*(1-nk[:,None])+np.array([.47,.285,.195])*nk[:,None]; sf*=1-nk; sb*=1-nk; put(me,P); col(me,'fill',C); uv(me,'front',d['uf'],d['vf']); uv(me,'back',d['ub'],d['vb']); fl(me,'wf',sf); fl(me,'wb',sb); fl(me,'glove',gl); me.materials.append(mat('body',[('wa-front.png','front','wf'),('wa-back.png','back','wb')],.82,0,.5)); B.name='Body'
kill=(y>.705)|((rr>.066)&(y>.648+.42*np.clip(-z,0,.12)))|((y>.655)&(z>.012)); lining=np.load(D+'wa-lining.npy')

# skeleton
L={'hips':((0,-.04,-.05),(0,.10,-.05)),'spine':((0,.10,-.05),(0,.32,-.06)),'chest':((0,.32,-.06),(0,.58,-.08)),'neck':((0,.58,-.08),(0,.68,-.06)),'head':((0,.68,-.06),(0,.95,-.04)),
'clav':((.03,.54,-.08),(.175,.52,-.08)),'arm':((.175,.52,-.08),(.338,.235,-.080)),'fore':((.338,.235,-.080),(.482,-.025,-.012)),'hand':((.482,-.025,-.012),(.535,-.118,.006)),'fing1':((.535,-.118,.006),(.572,-.182,.002)),'fing2':((.572,-.182,.002),(.597,-.25,0)),'thumb':((.480,-.055,.035),(.462,-.158,.060)),
'thigh':((.10,-.07,-.04),(.139,-.48,-.040)),'shin':((.139,-.48,-.040),(.160,-.845,-.075)),'foot':((.160,-.845,-.075),(.185,-.925,.11))}
par={'spine':'hips','chest':'spine','neck':'chest','head':'neck','clav':'chest','arm':'clav','fore':'arm','hand':'fore','fing1':'hand','fing2':'fing1','thumb':'hand','thigh':'hips','shin':'thigh','foot':'shin'}
A=bpy.data.armatures.new('rig'); G=bpy.data.objects.new('Rig',A); sc.collection.objects.link(G); bpy.context.view_layer.objects.active=G; bpy.ops.object.mode_set(mode='EDIT'); c=lambda a,g:V((a[0]*g,-a[2],a[1]))
for n,(a,b) in L.items():
    for sfx,g in ((('',1),) if n in('hips','spine','chest','neck','head') else (('.L',1),('.R',-1))):
        k=A.edit_bones.new(n+sfx); k.head=c(a,g); k.tail=c(b,g); pn=par.get(n)
        if pn: k.parent=A.edit_bones.get(pn+sfx) or A.edit_bones[pn]
bpy.ops.object.mode_set(mode='OBJECT')
# weights solved on a light copy of the closed body, then copied to the full mesh
SM=('head','neck','fing1','fing2','thumb'); FL=[b for b in A.bones if b.name.split('.')[0] in SM]
lo=B.copy(); lo.data=B.data.copy(); sc.collection.objects.link(lo); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active=lo; md=lo.modifiers.new('d','DECIMATE'); md.ratio=.06; bpy.ops.object.modifier_apply(modifier='d')
for b in FL: b.use_deform=False
G.select_set(True); bpy.context.view_layer.objects.active=G; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in FL: b.use_deform=True
gn_=[g.name for g in lo.vertex_groups]; lv=lo.data.vertices; lw=np.zeros((len(lv),len(gn_)))
for v in lv:
    for g in v.groups: lw[v.index,g.group]=g.weight
print('light copy',len(lv),'without weights',(lw.sum(1)<.01).sum(),round(time.time()-T,1))
from mathutils.kdtree import KDTree
def knn(src,val,dst,k=5):
    t=KDTree(len(src))
    for i_,s_ in enumerate(src): t.insert(s_,i_)
    t.balance(); out=np.zeros((len(dst),val.shape[1]))
    for i_,q_ in enumerate(dst):
        h_=t.find_n(q_,k); w_=np.array([1/(e_[2]+1e-3)**2 for e_ in h_]); out[i_]=(val[[e_[1] for e_ in h_]]*w_[:,None]).sum(0)/w_.sum()
    return out
lc=np.array([v.co for v in lv]); ok=lw.sum(1)>.5; bc=np.c_[P[:,0],-P[:,2],P[:,1]]; bw=knn(lc[ok],lw[ok],bc); names=list(gn_)
inn=S(.235,.150,np.abs(x)+.10*np.clip(y-.40,0,.2)*0); low_=S(.44,.36,y)   # the front and back of the coat stay with the chest
for k,g_ in enumerate(names):
    if g_.split('.')[0] in('arm','fore','hand'): bw[:,k]*=(1-inn)
    if g_.split('.')[0]=='clav': bw[:,k]*=1-.75*inn
    if g_.split('.')[0] in('chest','spine','hips'): bw[:,k]*=1-S(.0,.05,np.abs(x)-(.235+.50*np.clip(.30-y,0,1)))*(y<.40)*(y>-.3)*(np.abs(x)>.225)
    if g_.split('.')[0] in('fore','hand'): bw[:,k]*=(np.abs(x)>.24)
bw/=np.maximum(bw.sum(1,keepdims=True),1e-6); bw=np.stack([spread(bw[:,k],45) for k in range(bw.shape[1])],1)
for n in ('fing1.L','fing2.L','thumb.L','fing1.R','fing2.R','thumb.R'): names.append(n)
bw=np.c_[bw,np.zeros((len(bw),6))]; ix=names.index
for sd,g in(('L',1),('R',-1)):
    X=x*g; h=X>.40; a=np.array(L['fing1'][0]); b=np.array(L['fing2'][1]); ax=(b-a)/np.linalg.norm(b-a); t=((np.c_[X,y,z]-a)@ax)/np.linalg.norm(b-a)
    th=h&(y<-.045)&(X<.505+.35*np.clip(-.10-y,-.06,.1)*0)&(z>-.02)&((X+.55*(y+.10))<.492); f1=S(-.07,.13,t)*h*~th; f2=S(.40,.60,t)*h*~th; tw=S(-.055,-.085,y)*th; hd=h&(y<-.045)
    base=bw[:,ix('hand.'+sd)]*0+hd; W0=bw.copy(); bw[hd]=0; bw[hd,ix('hand.'+sd)]=1; f1=f1*hd; f2=f2*hd; tw=tw*hd
    bw[hd,ix('hand.'+sd)]=(1-np.maximum(f1,tw))[hd]; bw[hd,ix('fing1.'+sd)]=(f1*(1-f2))[hd]; bw[hd,ix('fing2.'+sd)]=(f1*f2)[hd]; bw[hd,ix('thumb.'+sd)]=tw[hd]
bw/=np.maximum(bw.sum(1,keepdims=True),1e-6); Wq=(bw*800).round().astype(int); B.vertex_groups.clear()
for k,g in enumerate(names):
    vg=B.vertex_groups.new(name=g)
    for q_ in range(1,801):
        idx=np.where(Wq[:,k]==q_)[0].tolist()
        if idx: vg.add(idx,q_/800,'REPLACE')
bpy.data.objects.remove(lo); B.parent=G; m=B.modifiers.new('rig','ARMATURE'); m.object=G; m.use_deform_preserve_volume=True; cs=B.modifiers.new('even','CORRECTIVE_SMOOTH'); cs.factor=.5; cs.iterations=6; cs.use_only_smooth=False
def islands(o,least):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); left=set(b.verts); n_=0
    while left:
        st=[left.pop()]; isl=[]
        while st:
            v=st.pop(); isl.append(v)
            for k in v.link_edges:
                q_=k.other_vert(v)
                if q_ in left: left.remove(q_); st.append(q_)
        if len(isl)<least: bmesh.ops.delete(b,geom=isl,context='VERTS'); n_+=1
    b.to_mesh(o.data); b.free(); print(o.name,'flakes removed',n_)
lining=S(.30,.5,spread(lining,3))>.5; print('lining removed',lining.sum()); drop(B,kill|lining); islands(B,3000)
# head
H,mh,q=get(who+'-head.ply'); d=np.load(D+who+'-head-c.npz'); R0=np.hypot(q[:,0],q[:,2]+.12); s=.218; Q=q*s+np.array([0,.743,-.040]); put(mh,Q); col(mh,'fill',d['c']); uv(mh,'front',d['u'],d['v']); fl(mh,'w',d['ok']); fl(mh,'hair',d['hair']); fl(mh,'beard',d['beard']); mh.materials.append(mat('head',[(who+'-head.png','front','w')],.55,.12,0)); H.name='Head'
chin=(q[:,2]>.05)&(q[:,1]>-.43)&(np.abs(q[:,0])<.30); nk=(np.abs(q[:,0])<.21)&(q[:,2]>-.05)&(q[:,2]<.30)
drop(H,((d['cloth']>.4)&~chin&~nk)|(q[:,1]<-.56)|((q[:,1]<-.25)&(R0>.33)&~chin)); islands(H,6000)
n=len(H.data.vertices); c0=np.empty(n*3,'f'); H.data.vertices.foreach_get('co',c0); zz=c0.reshape(-1,3)[:,2]; w=S(.60,.67,zz); gh,gn=H.vertex_groups.new(name='head'),H.vertex_groups.new(name='neck'); W=(w*20).round().astype(int)
for i in range(21):
    idx=np.where(W==i)[0].tolist()
    if idx: gh.add(idx,i/20,'REPLACE'); gn.add(idx,1-i/20,'REPLACE')
m=H.modifiers.new('rig','ARMATURE'); m.object=G; H.parent=G

# hat, fitted on the full size head, then scaled down with it
from mathutils import noise,Matrix; from mathutils.bvhtree import BVHTree; rimz=lambda f:.475+(f+.60)*.20
def nodes(m): m.use_nodes=True; return m.node_tree,m.node_tree.nodes['Principled BSDF']
def solid(k,c,r=.6,**q):
    m=bpy.data.materials.new(k); N,b=nodes(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    for a,v in q.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m

bpy.ops.wm.ply_import(filepath=D+'walt-head.ply'); o=bpy.context.object; me=o.data; me.transform(Matrix.Rotation(math.pi/2,4,'X')); bpy.context.view_layer.update(); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
# knitted hat
tree=BVHTree.FromPolygons([tuple(v) for v in co[::1]],[tuple(p.vertices) for p in me.polygons]) if 0 else BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); C=V((0,.10,.50)); nu,nv=540,110; Rr=np.zeros((nv,nu)); dirs={}
for i in range(nu):
    a=i/nu*2*math.pi; h=V((math.cos(a),math.sin(a),0)); f=-(C.y+h.y*.48); e0=math.atan2(rimz(f)-C.z,.48)
    for j in range(nv):
        k=j/(nv-1); e=e0+(math.pi/2-e0)*k; q=h*math.cos(e)+V((0,0,math.sin(e))); r=tree.ray_cast(C+q*1.2,-q); Rr[j,i]=1.2-r[3] if r[0] else .45; dirs[j,i]=q
for _ in range(14): Rr=(Rr+np.roll(Rr,1,1)+np.roll(Rr,-1,1)+np.vstack([Rr[:1],Rr[:-1]])+np.vstack([Rr[1:],Rr[-1:]]))/5
vs=[]; rib=54
for j in range(nv):
    k=j/(nv-1)
    for i in range(nu):
        a=i/nu*2*math.pi; rb=abs(math.sin(a*rib/2))**.6; cuff=1/(1+math.exp((k-.30)*90)); ed=min(1,k*16); r=Rr[j,i]+.030+.020*rb*(1-k**5)+cuff*(.034*(.35+.65*ed)-.012*math.exp(-((k-.30)*40)**2))+.055*k**2+.012*noise.noise(V((math.cos(a)*2,math.sin(a)*2,k*5)))+.0035*math.sin(j*1.55)*(1-k**6)*rb; vs.append(C+dirs[j,i]*r)
fs=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]; hm=bpy.data.meshes.new('hat'); hm.from_pydata(vs,[],fs); hm.shade_smooth(); hat=bpy.data.objects.new('hat',hm); sc.collection.objects.link(hat); mh=solid('wool',(.018,.032,.085),.95,Sheen_Weight=.35,Sheen_Roughness=.45); hm.materials.append(mh); mo=hat.modifiers.new('s','SOLIDIFY'); mo.thickness=.022; mo.offset=-1

bpy.data.objects.remove(o); hm.transform(Matrix.Translation((0,.040,.743))@Matrix.Scale(.218,4)); mo.thickness*=.218; hat.name='Hat'; gh=hat.vertex_groups.new(name='head'); gh.add(list(range(len(hm.vertices))),1,'REPLACE'); hat.modifiers.new('rig','ARMATURE').object=G; hat.parent=G
Hz=H.data.attributes['hair'].data; zz=[(v.co.z-.743)/.218<rimz(-(v.co.y-.040)/.218)+.02 for v in H.data.vertices]
for k_,u_ in enumerate(zz):
    if not u_: Hz[k_].value=0
# hair, carried by the head bone
def fur(name,at,cnt,long,rad,cols,down,seed):
    me=H.data; n=len(me.vertices); r=np.random.default_rng(seed); co=np.empty(n*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,'f'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); w=np.empty(n,'f'); me.attributes[at].data.foreach_get('value',w); w=np.clip(w,0,1).astype('d'); i=r.choice(n,cnt,p=w/w.sum()); b0=co[i]+r.normal(0,.0005,(cnt,3)); g=no[i]*.55+np.array(down)*.75+r.normal(0,.16,(cnt,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); l=(long*r.uniform(.6,1.2,cnt)*(.4+.6*w[i]))[:,None]; P=np.stack([b0-no[i]*.0004,b0+g*l*.5+no[i]*l*.1,b0+g*l],1)
    h=bpy.data.hair_curves.new(name); h.add_curves([3]*cnt); h.attributes['position'].data.foreach_set('vector',P.astype('f').ravel()); (h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.tile([rad,rad*.8,rad*.15],cnt).astype('f'))
    q=bpy.data.materials.new(name); q.use_nodes=True; N=q.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55; hi=N.nodes.new('ShaderNodeHairInfo'); cr=N.nodes.new('ShaderNodeValToRGB'); N.links.new(hi.outputs['Random'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); e=cr.color_ramp.elements; e[0].color=(*cols[0],1); e[1].color=(*cols[1],1); h.materials.append(q); o=bpy.data.objects.new(name,h); sc.collection.objects.link(o); o.parent=G; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=__import__('mathutils').Matrix.Identity(4)
fur('hair','hair',60000,.0037,.00024,((.045,.042,.040),(.42,.41,.40)),(0,.25,-.55),1); fur('beard','beard',38000,.0030,.00024,((.06,.055,.05),(.60,.58,.55)),(0,-.05,-.85),2)
bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=.050,radius2=.044,depth=.13,location=(0,.066,.650)); pl=bpy.context.object; pl.name='Neck'; pl.data.shade_smooth(); pl.data.materials.append(solid('neck',(.30,.115,.058),.6,Subsurface_Weight=.1,Subsurface_Scale=.006)); g_=pl.vertex_groups.new(name='neck'); g_.add(list(range(len(pl.data.vertices))),1,'REPLACE'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); pl.modifiers.new('rig','ARMATURE').object=G; pl.parent=G
bpy.ops.wm.save_as_mainfile(filepath=D+'walt2.blend',compress=False); print('saved',round(time.time()-T,1))
