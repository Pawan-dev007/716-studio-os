# ep2.py : what the episode 2 shots share. the street, the plowed-in ridge, Walt with a shovel, camera and render settings
import os
import bpy,sys,math,time,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'/tmp/claude-0/s/371896340450/scratchpad/tsg'); from yard import *; from actor import Walt,FLOOR; from face import Face,blink; from mathutils import noise
T0=time.time()
key=lambda ks,u:(lambda i:(lambda a,b:np.array(a[1],float)+(np.array(b[1],float)-np.array(a[1],float))*float(smooth(a[0],b[0],u)))(ks[i],ks[i+1]))(max(i for i in range(len(ks)-1) if ks[i][0]<=u)) if u<ks[-1][0] else np.array(ks[-1][1],float)
def dry(m,amt):   # no snow on his skin or down his collar
    N=m.node_tree; a=N.nodes.new('ShaderNodeAttribute'); a.attribute_name='bareskin'; r=N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.05; r.inputs[2].default_value=.6; r.inputs[3].default_value=amt.default_value; r.inputs[4].default_value=0; N.links.new(a.outputs['Fac'],r.inputs[0]); N.links.new(r.outputs[0],amt)
def shed(o):   # snow only stays where he holds still: shoulders, back, chest. hands, forearms and legs shake it off
    q={g.index:(1 if g.name[:4] in('hand','fing','thum','shin','thig','foot') else .85 if g.name[:4]=='fore' else .25 if g.name[:4]=='arm.' else 0) for g in o.vertex_groups}; a=o.data.attributes['bareskin'].data
    for v in o.data.vertices:
        w=sum(e.weight*q.get(e.group,0) for e in v.groups)
        if w>a[v.index].value: a[v.index].value=min(1,w)
def walt(x,y,yaw,snow=.42):
    W=Walt(D+'walt3.blend'); W.base=Matrix.Translation((x,y,.02))@Matrix.Rotation(R(yaw),4,'Z'); W.G.location=(x,y,FLOOR+.02); W.G.rotation_euler=(0,0,R(yaw)); W.face=Face(W)
    for o in W.obs:
        if o.name.startswith('Hat'): settle(o.data.materials[0],.25,.85,snow+.10)
        if o.name.startswith('Body'): shed(o)
        if o.name.startswith('Body'): dry(o.data.materials[0],settle(o.data.materials[0],.30,.92,snow))
    return W
w_=lambda q:V(np.array(q)-np.array([0,0,FLOOR]))
def hold(E,W,G,d,roll=0):
    y=V(d).normalized(); q=V((0,-1,0)) if abs(y[2])>.8 else V((0,0,1)); z=(q-y*y.dot(q)).normalized(); z=Matrix.Rotation(R(roll),3,y)@z; x=y.cross(z); E.matrix_world=W.base@Matrix.Translation(V(G))@Matrix((x,y,z)).transposed().to_4x4()
def street():
    house(-3.6,17,7.6,(.42,.50,.62),'cdpb'); house(-13.2,18,7.4,(.52,.36,.30),'a',seed=1); house(6.6,18,7.6,(.42,.50,.40),'c',seed=2); tree(-6.0,9.5,8,3); tree(6.2,11,7.5,5); tree(-9.5,4,8,8); lamp(-3.4,.4,1); lamp(12,.2,-1,300); stakes()
    box('mpost',2.42,2.51,-.35,-.26,0,1.05,solid('mp',(.16,.12,.09),.8)); bpy.ops.mesh.primitive_cylinder_add(radius=.12,depth=.46,location=(2.465,-.30,1.17),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(solid('mbox',(.05,.06,.07),.35,Metallic=.6)); lump('msnow',2.34,2.59,-.54,-.06,1.25,.13,SNOW,10)
def stakes(y0=.3,n=6):
    stk=solid('stake',(.95,.30,.03),.45); tip=glow('tip',(1.,.75,.35),1.2)
    for x_ in(-1.72,1.72):
        for i_ in range(n): y_=y0+i_*2.9; bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=1.15,location=(x_+.03*math.sin(i_*9),y_,.60),rotation=(.05*math.sin(i_*5),.06*math.sin(i_*3+x_),0)); bpy.context.object.data.materials.append(stk); bpy.ops.mesh.primitive_cylinder_add(radius=.0145,depth=.10,location=(x_+.03*math.sin(i_*9)+.5*.06*math.sin(i_*3+x_),y_,1.08)); bpy.context.object.data.materials.append(tip)
def ridge(X,Y,gr,y0=-.92,ht=.66): return (ht*np.exp(-np.abs((Y-y0)/.56)**2.6)+.10*np.exp(-((Y-y0-.82)/.55)**2))*(1+.34*gr.n2+.17*gr.n3+.30*gr.n1)
def blocks(gr,h,n,xr,yr,seed=3,skip=None,r=(.035,.15)):
    # hard broken slabs of plowed snow, sitting in the ridge
    rs=np.random.default_rng(seed); vs,fs=[],[]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); b=bpy.context.object; bv=np.array([v.co for v in b.data.vertices]); bf=[tuple(p.vertices) for p in b.data.polygons]; bpy.data.objects.remove(b)
    for i in range(n):
        x,y=rs.uniform(*xr),rs.uniform(*yr)
        if skip and skip(x,y): continue
        q=r[0]+(r[1]-r[0])*rs.random()**2.2; c_=rs.normal(0,1,(9,3)); c_/=np.linalg.norm(c_,axis=1,keepdims=True); m_=np.min(rs.uniform(.55,.95,9)[None]/np.maximum(bv@c_.T,.18),1); v=bv*np.minimum(m_,1.15)[:,None]*np.array([1,rs.uniform(.6,1),rs.uniform(.45,.8)]); v=v*(1+.16*np.array([noise.noise(V(p*2.2)+V((i*7.,0,0))) for p in bv])[:,None]+.10*np.array([noise.noise(V(p*7)+V((i*3.,0,0))) for p in bv])[:,None]); M=np.array(Matrix.Rotation(rs.uniform(0,6.28),3,'Z')@Matrix.Rotation(rs.normal(0,.45),3,'X')); j=np.abs(gr.ys-y).argmin(); k=np.abs(gr.xs-x).argmin(); fs+=[tuple(a+len(vs) for a in f) for f in bf]; vs+=[tuple(p) for p in v@M.T*q+np.array([x,y,h[j,k]+q*.18])]
    return mesh('blocks',vs,fs,BLOCK,True)
BLOCK=SNOW.copy(); BLOCK.name='packed'
def _pack(m):
    N=m.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.10; tc=N.nodes.new('ShaderNodeTexCoord'); n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.7; N.links.new(tc.outputs['Object'],n.inputs['Vector']); r=N.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(.40,.43,.48,1); e[1].position=.60; e[1].color=(.80,.85,.93,1); N.links.new(n.outputs[0],r.inputs[0]); N.links.new(r.outputs[0],b.inputs['Base Color'])
    for q in N.nodes:
        if q.type=='BUMP': q.inputs['Strength'].default_value=min(1,q.inputs['Strength'].default_value*1.7)
_pack(BLOCK)
class Chips:
    """bits that fly off a hit: hits = [(time, point, direction, how many)]"""
    def __init__(s,hits,seed=2,size=(.003,.016),mat=None,up=1.5,sp=.8):
        rs=np.random.default_rng(seed); s.p,s.v,s.t,s.r=[],[],[],[]
        for t,p,d,n in hits: s.p.append(np.array(p)+rs.normal(0,.035,(n,3))); s.v.append(np.array(d)*rs.uniform(.3,1.2,(n,1))+rs.normal(0,sp,(n,3))+np.c_[np.zeros((n,2)),rs.uniform(.2,1,n)*up]); s.t.append(np.full(n,t)+rs.uniform(0,.05,n)); s.r.append(size[0]+(size[1]-size[0])*rs.random(n)**3)
        s.p,s.v,s.t,s.r=map(np.concatenate,(s.p,s.v,s.t,s.r)); n=len(s.r); s.me=bpy.data.meshes.new('chips'); s.me.from_pydata([(0,0,0)]*n,[],[]); s.me.attributes.new('r','FLOAT','POINT'); inst(link('chips',s.me,None),mat or SNOW,1)
    def at(s,t,floor=.03):
        dt=t-s.t; on=dt>0; d=np.maximum(dt,0); th=(s.v[:,2]+np.sqrt(np.maximum(s.v[:,2]**2+19.6*np.maximum(s.p[:,2]-floor,0),0)))/9.8; q=np.minimum(d,th); p=s.p+s.v*q[:,None]; p[:,2]-=4.9*q*q; p[~on]=(0,0,-9); s.me.vertices.foreach_set('co',p.astype('f').ravel()); s.me.attributes['r'].data.foreach_set('value',np.where(on,s.r,0).astype('f')); s.me.update()
def camera(lens,fs):
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True; cd.lens=lens; cd.dof.aperture_fstop=fs; return cam
def aim(cam,p,a,foc): p,a=V(p),V(a); cam.location=p; cam.rotation_euler=(a-p).to_track_quat('-Z','Y').to_euler(); cam.data.dof.focus_distance=(V(foc)-p).length
def settings(w,h,sp,exp=.35):
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=sp; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=4; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=exp; sc.render.use_persistent_data=True; sc.render.fps=24
def pin(W,pose,f):   # snow lies where it would settle in this one pose, then it moves with the cloth
    sc.frame_set(f); pose(f,f/24); dg=bpy.context.evaluated_depsgraph_get(); dg.update()
    for o in W.obs:
        if not o.name.startswith(('Hat','Body')): continue
        e=o.evaluated_get(dg); q=e.data; n=len(o.data.vertices); print('pin',o.name,n,len(q.vertices),flush=True)
        if len(q.vertices) not in(n,2*n): raise SystemExit('vertex count differs')   # 2n: the hat has thickness, the outside comes first
        a=np.empty(len(q.vertices)*3,'f'); q.vertex_normals.foreach_get('vector',a); a=a.reshape(-1,3)[:n]@np.array(e.matrix_world.to_3x3()).T; a=a[:,2]/np.maximum(np.linalg.norm(a,axis=1),1e-6)
        at=o.data.attributes.get('snowup') or o.data.attributes.new('snowup','FLOAT','POINT'); at.data.foreach_set('value',a.astype('f')); o.data.update()
        N=o.data.materials[0].node_tree
        for k in [k for k in N.links if k.from_node.type=='SEPXYZ' and k.from_socket.name=='Z' and k.to_node.type=='MAP_RANGE']:
            if k.from_node.inputs[0].links and k.from_node.inputs[0].links[0].from_node.type=='NEW_GEOMETRY': t=N.nodes.new('ShaderNodeAttribute'); t.attribute_name='snowup'; ti=k.to_socket; N.links.remove(k); N.links.new(t.outputs['Fac'],ti); print('linked',o.name,flush=True)
def around(W,m=.05):   # render only the part of the picture Walt is in
    from bpy_extras.object_utils import world_to_camera_view as wv
    dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in W.obs:
        if o.name.startswith(('Hat','Body')): e=o.evaluated_get(dg); P+=[wv(sc,sc.camera,e.matrix_world@v.co) for v in list(e.data.vertices)[::37]]
    r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x=max(0,min(p.x for p in P)-m*1.8); r.border_max_x=min(1,max(p.x for p in P)+m*1.8); r.border_min_y=max(0,min(p.y for p in P)-m); r.border_max_y=min(1,max(p.y for p in P)+m)
def run(out,F0,F1,STEP,pose,W=None,pinf=None):
    if pinf is not None: pin(W,pose,pinf)
    for f in range(F0,F1,STEP):
        sc.frame_set(f); gap=pose(f,f/24); sc.cycles.seed=f
        if os.environ.get('PATCH'): bpy.context.view_layer.update(); around(W); r=sc.render; open(out+'%04d.box'%f,'w').write(' '.join(str(v) for v in(r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y)))
        if f==F0 or STEP>1: print('frame',f,{q:v for q,v in (gap or {}).items() if abs(v)>.004},round(time.time()-T0,1),flush=True)
        sc.render.filepath=out+'%04d.png'%f; bpy.ops.render.render(write_still=True)
    print('done',round(time.time()-T0,1))
def args(): a=sys.argv; return a[1],a[2],*map(int,a[3:8]),(int(a[8]) if len(a)>8 else 1)
