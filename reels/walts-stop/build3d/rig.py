# rig.py who : joins body + detailed head, adds a skeleton and weights, saves who.blend
import bpy,sys,math,time,numpy as np; from mathutils import Vector as V
T=time.time(); who=sys.argv[1]; D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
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
B,me,p=get(who+'-body.ply'); d=np.load(D+who+'-body-c.npz'); put(me,p); col(me,'fill',d['c']); uv(me,'front',d['uf'],d['vf']); uv(me,'back',d['ub'],d['vb']); fl(me,'wf',d['sf']); fl(me,'wb',d['sb']); me.materials.append(mat('body',[(who+'-body.png','front','wf'),(who+'-back.png','back','wb')],.82,0,.5)); B.name='Body'
x,y,z=p.T; r=np.hypot(x,z+.06); kill=(y>.725)|((y>.655)&(r<.072))|((y>.655)&(z>.02))
# arms: open the thin bridges to the coat and legs so they can swing
e=np.empty(len(me.edges)*2,'i'); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); skn=(d['c'][:,0]-d['c'][:,2]>.17)&(np.abs(x)>.165); arm=np.where(y>-.035,np.where(x>0,x>np.where(y<.18,.216,.207),x<-.207),(np.abs(x)>.226)|skn)&(y>-.32); arm&=~((y<-.24)&~skn); fl(me,'arm',arm.astype('f')); br=(arm[e[:,0]]!=arm[e[:,1]])&(y[e].max(1)<.36)&(y[e].min(1)>-.32); k2=np.zeros(len(p),bool); k2[e[br].ravel()]=1; print('bridge verts',k2.sum()); drop(B,kill|k2)
import bmesh
b=bmesh.new(); b.from_mesh(B.data); seen=set(); lay=b.verts.layers.float_color['fill']; cnt=0
for q0 in [None]:
    left=set(b.verts)
    while left:
        st=[left.pop()]; isl=[]
        while st:
            v=st.pop(); isl.append(v)
            for k in v.link_edges:
                o2=k.other_vert(v)
                if o2 in left: left.remove(o2); st.append(o2)
        if len(isl)<400: bmesh.ops.delete(b,geom=isl,context='VERTS')
al=b.verts.layers.float['arm']; side=lambda e:round(sum(v[al]>.5 for v in e.verts)/2,1); bd=[e for e in b.edges if e.is_boundary and e.verts[0].co.z<.45]; bs=set(bd); U=[b.loops.layers.uv[k] for k in('front','back')]
wl=[b.verts.layers.float[k] for k in('wf','wb')]
for e0 in bd:
    if e0 in seen or side(e0)==.5: continue
    st=[e0]; loop=set(); g=side(e0)
    while st:
        e1=st.pop()
        if e1 in loop: continue
        loop.add(e1)
        for v in e1.verts: st+=[k for k in v.link_edges if k in bs and k not in loop and side(k)==g]
    seen|=loop; vs=list({v for e in loop for v in e.verts})
    if len(vs)<3: continue
    c=sum((v.co for v in vs),V())/len(vs); nv=b.verts.new(c); nv[al]=float(g); nv[lay]=sum((v[lay] for v in vs),V((0,0,0,0)))/len(vs); cnt+=1; new=[]
    for e in loop:
        l=e.link_loops[0]; f=b.faces.new((l.link_loop_next.vert,l.vert,nv)); f.smooth=True; new.append(f)
    # soft copy of the edge colour, no art on the closed part
    for v in vs:
        for k in wl: v[k]=0
mix=[f for f in b.faces if len({v[al]>.5 for v in f.verts})>1 and max(v.co.z for v in f.verts)<.40]; print('mixed faces removed',len(mix)); bmesh.ops.delete(b,geom=mix,context='FACES')
b.normal_update(); b.to_mesh(B.data); b.free(); print('holes closed',cnt)
# head
H,mh,q=get(who+'-head.ply'); d=np.load(D+who+'-head-c.npz'); R0=np.hypot(q[:,0],q[:,2]+.12); s=.218; Q=q*s+np.array([0,.743,-.040]); put(mh,Q); col(mh,'fill',d['c']); uv(mh,'front',d['u'],d['v']); fl(mh,'w',d['ok']); fl(mh,'hair',d['hair']); fl(mh,'beard',d['beard']); mh.materials.append(mat('head',[(who+'-head.png','front','w')],.55,.12,0)); H.name='Head'
chin=(q[:,2]>.05)&(q[:,1]>-.43)&(np.abs(q[:,0])<.30); nk=(np.abs(q[:,0])<.21)&(q[:,2]>-.05)&(q[:,2]<.30)
drop(H,((d['cloth']>.4)&~chin&~nk)|(q[:,1]<-.56)|((q[:,1]<-.25)&(R0>.33)&~chin))
# skeleton
L={'hips':((0,-.02,-.05),(0,.12,-.05)),'spine':((0,.12,-.05),(0,.34,-.06)),'chest':((0,.34,-.06),(0,.58,-.08)),'neck':((0,.58,-.08),(0,.68,-.06)),'head':((0,.68,-.06),(0,.95,-.04)),
'clav':((.03,.55,-.08),(.165,.55,-.09)),'arm':((.165,.55,-.09),(.25,.28,-.09)),'fore':((.25,.28,-.09),(.255,-.03,-.04)),'hand':((.255,-.03,-.04),(.235,-.22,-.02)),'thigh':((.10,-.07,-.05),(.12,-.47,-.03)),'shin':((.12,-.47,-.03),(.14,-.83,-.09)),'foot':((.14,-.83,-.09),(.16,-.92,.10))}
par={'spine':'hips','chest':'spine','neck':'chest','head':'neck','clav':'chest','arm':'clav','fore':'arm','hand':'fore','thigh':'hips','shin':'thigh','foot':'shin'}
A=bpy.data.armatures.new('rig'); G=bpy.data.objects.new('Rig',A); sc.collection.objects.link(G); bpy.context.view_layer.objects.active=G; bpy.ops.object.mode_set(mode='EDIT'); c=lambda a,g:V((a[0]*g,-a[2],a[1]))
for n,(a,b) in L.items():
    for sfx,g in ((('',1),) if n in('hips','spine','chest','neck','head') else (('.L',1),('.R',-1))):
        k=A.edit_bones.new(n+sfx); k.head=c(a,g); k.tail=c(b,g); pn=par.get(n)
        if pn: k.parent=A.edit_bones.get(pn+sfx) or A.edit_bones[pn]
bpy.ops.object.mode_set(mode='OBJECT')
# weights solved on a light copy, then copied to the full mesh
lo=B.copy(); lo.data=B.data.copy(); sc.collection.objects.link(lo); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active=lo; md=lo.modifiers.new('d','DECIMATE'); md.ratio=.05; bpy.ops.object.modifier_apply(modifier='d'); G.data.bones['head'].use_deform=False; G.data.bones['neck'].use_deform=False; G.select_set(True); bpy.context.view_layer.objects.active=G; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); G.data.bones['head'].use_deform=True; G.data.bones['neck'].use_deform=True
un=sum(1 for v in lo.data.vertices if not v.groups); print('light copy',len(lo.data.vertices),'without weights',un,round(time.time()-T,1))
# keep arm bones off the torso and legs and the other way round
nm={g.index:g.name for g in lo.vertex_groups}
AT=lo.data.attributes['arm'].data
for v in lo.data.vertices:
    a=AT[v.index].value>.5; low=-.32<v.co.z<.36
    if v.co.z<=-.32:
        for g in v.groups:
            if nm[g.group].split('.')[0] in('arm','fore','hand'): g.weight=0
    for g in v.groups:
        n=nm[g.group]; isarm=n.split('.')[0] in('arm','fore','hand')
        if low and (isarm!=a): g.weight=0
from mathutils.kdtree import KDTree
gn_=[g.name for g in lo.vertex_groups]; nb=len(gn_); lv=lo.data.vertices; lw=np.zeros((len(lv),nb))
for v in lv:
    for g in v.groups: lw[v.index,g.group]=g.weight
lw/=np.maximum(lw.sum(1,keepdims=True),1e-6); la=np.array([AT[k].value>.5 for k in range(len(lv))]); lc=np.array([v.co for v in lv]); bc=np.empty(len(B.data.vertices)*3,'f'); B.data.vertices.foreach_get('co',bc); bc=bc.reshape(-1,3); ba=np.empty(len(bc),'f'); B.data.attributes['arm'].data.foreach_get('value',ba); ba=ba>.5; bw=np.zeros((len(bc),nb)); mid=(bc[:,2]<.36)&(bc[:,2]>-.32)
def near(src,dst):
    t=KDTree(len(src))
    for k in src: t.insert(lc[k],int(k))
    t.balance()
    for k in dst:
        h=t.find_n(bc[k],4); q=np.array([1/(x[2]+1e-3)**2 for x in h]); bw[k]=(lw[[x[1] for x in h]]*q[:,None]).sum(0)/q.sum()
good=lw.sum(1)>.5; up=lc[:,2]>.30
near(np.where(good&(la|up))[0],np.where(mid&ba)[0]); near(np.where(good&~la)[0],np.where(mid&~ba)[0]); near(np.where(good)[0],np.where(~mid)[0])
ab=np.array([g.split('.')[0] in('arm','fore','hand') for g in gn_])
f=S(.28,.36,bc[:,2]); bw[mid&~ba]*=np.where(ab,f[mid&~ba][:,None],1); bw/=np.maximum(bw.sum(1,keepdims=True),1e-6); Wq=(bw*50).round().astype(int)
for k,g in enumerate(gn_):
    vg=B.vertex_groups.new(name=g)
    for q in range(1,51):
        idx=np.where(Wq[:,k]==q)[0].tolist()
        if idx: vg.add(idx,q/50,'REPLACE')
m=B.modifiers.new('rig','ARMATURE'); m.object=G; B.parent=G
bpy.data.objects.remove(lo)
n=len(H.data.vertices); c0=np.empty(n*3,'f'); H.data.vertices.foreach_get('co',c0); zz=c0.reshape(-1,3)[:,2]; w=S(.60,.67,zz); gh,gn=H.vertex_groups.new(name='head'),H.vertex_groups.new(name='neck'); W=(w*20).round().astype(int)
for i in range(21):
    idx=np.where(W==i)[0].tolist()
    if idx: gh.add(idx,i/20,'REPLACE'); gn.add(idx,1-i/20,'REPLACE')
m=H.modifiers.new('rig','ARMATURE'); m.object=G; H.parent=G
# hair, carried by the head bone
def fur(name,at,cnt,long,rad,cols,down,seed):
    me=H.data; n=len(me.vertices); r=np.random.default_rng(seed); co=np.empty(n*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,'f'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); w=np.empty(n,'f'); me.attributes[at].data.foreach_get('value',w); w=np.clip(w,0,1).astype('d'); i=r.choice(n,cnt,p=w/w.sum()); b0=co[i]+r.normal(0,.0005,(cnt,3)); g=no[i]*.55+np.array(down)*.75+r.normal(0,.16,(cnt,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); l=(long*r.uniform(.6,1.2,cnt)*(.4+.6*w[i]))[:,None]; P=np.stack([b0-no[i]*.0004,b0+g*l*.5+no[i]*l*.1,b0+g*l],1)
    h=bpy.data.hair_curves.new(name); h.add_curves([3]*cnt); h.attributes['position'].data.foreach_set('vector',P.astype('f').ravel()); (h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.tile([rad,rad*.8,rad*.15],cnt).astype('f'))
    q=bpy.data.materials.new(name); q.use_nodes=True; N=q.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55; hi=N.nodes.new('ShaderNodeHairInfo'); cr=N.nodes.new('ShaderNodeValToRGB'); N.links.new(hi.outputs['Random'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); e=cr.color_ramp.elements; e[0].color=(*cols[0],1); e[1].color=(*cols[1],1); h.materials.append(q); o=bpy.data.objects.new(name,h); sc.collection.objects.link(o); o.parent=G; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=__import__('mathutils').Matrix.Identity(4)
if who=='walt': fur('hair','hair',130000,.0037,.00024,((.045,.042,.040),(.42,.41,.40)),(0,.25,-.55),1); fur('beard','beard',38000,.0030,.00024,((.06,.055,.05),(.60,.58,.55)),(0,-.05,-.85),2)
bpy.ops.wm.save_as_mainfile(filepath=D+who+'.blend',compress=False); print('saved',round(time.time()-T,1))
