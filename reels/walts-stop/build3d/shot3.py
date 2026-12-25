# shot3.py a|b out w h samples first last [step] : Walt shovels. a = the whole sixty feet, b = close enough to see the work
import bpy,sys,math,time,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'/tmp/claude-0/s/371896340450/scratchpad/tsg'); from yard import *; from actor import Walt,FLOOR
kind,out,W_,H_,sp,F0,F1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); STEP=int(sys.argv[8]) if len(sys.argv)>8 else 1; T0=time.time(); A_=kind=='a'
WX,WY=(0.0,12.6) if A_ else (0.0,4.6); T=2.15; W=Walt(D+'walt2.blend'); W.G.location=(WX,WY,FLOOR+.02)
def settle(m,lo,hi,amt,scale=70):
    N=m.node_tree; L=N.links.new; b=N.nodes['Principled BSDF']; g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],s.inputs[0]); tc=N.nodes.new('ShaderNodeTexCoord'); n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=5; n.inputs['Roughness'].default_value=.7; L(tc.outputs['Object'],n.inputs['Vector'])
    r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; L(s.outputs[2],r.inputs[0]); q=N.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=amt; q.inputs[2].default_value=-.62; L(r.outputs[0],q.inputs[0]); q2=N.nodes.new('ShaderNodeMath'); L(q.outputs[0],q2.inputs[0]); L(n.outputs[0],q2.inputs[1]); k=N.nodes.new('ShaderNodeMapRange'); k.inputs[1].default_value=0; k.inputs[2].default_value=.06; L(q2.outputs[0],k.inputs[0])
    x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; L(k.outputs[0],x.inputs[0]); i=b.inputs['Base Color']
    if i.links: L(i.links[0].from_socket,x.inputs[6])
    else: x.inputs[6].default_value=i.default_value
    x.inputs[7].default_value=(.84,.88,.95,1); L(x.outputs[2],i)
for o_ in W.obs:
    if o_.name.startswith('Hat'): settle(o_.data.materials[0],.25,.85,.34)
    if o_.name.startswith('Body'): settle(o_.data.materials[0],.55,.95,.26)
gr=Ground(fine=(-1.7,1.7,WY-2.3,WY+.8)); E,load=shovel()
house(-3.6,17,7.6,(.42,.50,.62),'cdpb'); house(-13.2,18,7.4,(.52,.36,.30),'a',seed=1); house(6.6,18,7.6,(.42,.50,.40),'c',seed=2)
tree(-6.0,9.5,8,3); tree(6.2,11,7.5,5); tree(-9.5,4,8,8); lamp(-3.4,.4,1); lamp(12,.2,-1,300)
stk=solid('stake',(.95,.30,.03),.45); tip=glow('tip',(1.,.75,.35),1.2)
for x_ in(-1.72,1.72):
    for i_ in range(6):
        y_=.3+i_*2.9
        if A_ or abs(y_-WY)>1.0: bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=1.15,location=(x_+.03*math.sin(i_*9),y_,.60),rotation=(.05*math.sin(i_*5),.06*math.sin(i_*3+x_),0)); bpy.context.object.data.materials.append(stk); bpy.ops.mesh.primitive_cylinder_add(radius=.0145,depth=.10,location=(x_+.03*math.sin(i_*9)+.5*.06*math.sin(i_*3+x_),y_,1.08)); bpy.context.object.data.materials.append(tip)
box('mpost',2.42,2.51,-.35,-.26,0,1.05,solid('mp',(.16,.12,.09),.8)); bpy.ops.mesh.primitive_cylinder_add(radius=.12,depth=.46,location=(2.465,-.30,1.17),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(solid('mbox',(.05,.06,.07),.35,Metallic=.6)); lump('msnow',2.34,2.59,-.54,-.06,1.25,.13,SNOW,10)
key=lambda ks,u:(lambda i:(lambda a,b:np.array(a[1],float)+(np.array(b[1],float)-np.array(a[1],float))*float(smooth(a[0],b[0],u)))(ks[i],ks[i+1]))(max(i for i in range(len(ks)-1) if ks[i][0]<=u))
SIDE=1
def cyc(t):
    n=int(t//T); return n,(t/T)%1
def bite(n): return ((-.10,.24,.06)[n%3]) , -.62-.30*(n//2)*0-.05*(n%2)
def shovel_at(t):
    n,u=cyc(t); xb,_=bite(n); xn,_=bite(n+1); s=SIDE
    B=key([(0,(xb,-.80,.36)),(.16,(xb,-.84,.05)),(.36,(xb,-1.16,.045)),(.52,(xb*.6,-1.02,.40)),(.62,(.25*s,-1.0,.58)),(.72,(.95*s,-.72,.86)),(.80,(1.10*s,-.55,.88)),(1.0,(xn,-.80,.36))],u)
    G=key([(0,(-.24,.02,1.00)),(.16,(-.22,-.12,.95)),(.36,(-.20,-.30,.80)),(.52,(-.24,-.04,.80)),(.62,(-.28,.02,.86)),(.72,(-.12,-.28,1.02)),(.80,(-.06,-.30,1.04)),(1.0,(-.24,.02,1.00))],u); d=B-G; d/=np.linalg.norm(d); roll=float(key([(0,(0,)),(.62,(0,)),(.74,(62*s,)),(.82,(66*s,)),(1.0,(0,))],u)[0]); return G,d,roll
def body_at(t):
    n,u=cyc(t); K=[(0,(16,14,-12,-6,0,0,-.05)),(.16,(30,24,-24,-16,0,-.05,-.12)),(.36,(37,29,-32,-20,0,-.16,-.17)),(.52,(22,16,-14,-8,0,-.03,-.08)),(.62,(12,10,-4,12,.02,0,-.05)),(.74,(10,9,-2,36,.05,-.02,-.05)),(.82,(10,9,-4,38,.05,-.02,-.05)),(1.0,(16,14,-12,-6,0,0,-.05))]; return key(K,u)
SM=W.mods+[m for q in W.obs for m in q.modifiers]
def shape(t):
    # snow left on the driveway after the bites so far
    h=gr.base(); X_,Y_=gr.X,gr.Y; w=.06*gr.n2; clr=(1-smooth(DX1-.12,DX1+.10,np.abs(X_)+w))*smooth(WY-.70,WY-.58,Y_+.10*gr.n2+.06*np.sin(X_*7)); n,u=cyc(t)
    for k in range(-0,n+1):
        xb,_=bite(k); 
        if k<n: y1=1.36
        else: y1=-float(shovel_tip(t)[1]) if .13<u<.52 else (1.36 if u>=.36 else 0)
        if k==n and u>=.36: y1=1.36
        if y1>.6: clr=np.maximum(clr,(1-smooth(.215,.25,np.abs(X_-WX-xb)+.03*gr.n3))*smooth(WY-y1-.03,WY-y1+.02,Y_+.02*gr.n3)*(Y_<WY))
    bank=.17*np.exp(-((np.abs(X_)-DX1-.38)/.30)**2)*smooth(WY-1.6,WY-.2,Y_)*(1+.9*gr.n2+.35*gr.n3)*smooth(17,15,Y_); h=h+bank; path=.012+.022*np.clip(gr.n2+.3,0,1)+.010*gr.n3
    rim=.035*np.exp(-((clr-.35)/.25)**2)*(1+gr.n3); return h*(1-clr)+path*clr+rim*(clr<.9),clr*smooth(.10,-.35,gr.n2+.4*gr.n3)*.8
def shovel_tip(t): G,d,_=shovel_at(t); return G+d*1.36
# thrown snow
rs=np.random.default_rng(3); NC=520; ch=bpy.data.meshes.new('chunks'); ch.from_pydata([(0,0,0)]*NC*2,[],[]); ch.attributes.new('r','FLOAT','POINT'); co_=link('chunks',ch,None); inst(co_,SNOW,1); off=rs.normal(0,1,(NC,3))*(.09,.09,.03); vel=rs.normal(0,1,(NC,3))*(.55,.45,.40); cr=(.004+.021*rs.random(NC)**2.6)
def chunks(t):
    P=np.zeros((NC*2,3)); r=np.zeros(NC*2); n,_=cyc(t)
    for j,k in enumerate((n,n-1)):
        t0=(k+.705)*T; dt=t-t0
        if k<0 or dt<0: continue
        G,d,_=shovel_at(t0); p0=G+d*1.2+np.array([WX,WY,.10]); p=p0+off+(np.array([1.7*SIDE,.35,2.1])+vel)*dt; p[:,2]-=4.9*dt*dt; g=.40; hit=p[:,2]<g; p[hit,2]=g-.01; tt=np.where(hit)[0]
        for i in tt:
            vz=2.1+vel[i,2]; z0=p0[2]+off[i,2]-g; th=(vz+math.sqrt(max(0,vz*vz+19.6*max(z0,0))))/9.8; p[i,:2]=(p0+off[i]+(np.array([1.7*SIDE,.35,0])+vel[i])*th)[:2]
        P[j*NC:(j+1)*NC]=p; r[j*NC:(j+1)*NC]=cr
    ch.vertices.foreach_set('co',P.astype('f').ravel()); ch.attributes['r'].data.foreach_set('value',r.astype('f')); ch.update()
light('AREA',(-1.2,WY-5.5,2.6),(1.,.70,.42),(26 if not A_ else 0),1.2,(0,WY,1.2)); sky(.30); light('AREA',(4,2,9),(.42,.58,1.),(900 if A_ else 260),6,(0,17,3)); light('SPOT',(-2.2,WY-5,4.5),(1.,.72,.45),(900 if A_ else 0),.3,(0,WY,1),26); light('AREA',(-9,-6,9),(.45,.62,1.),420,7,(0,6,0)); light('AREA',(5.5,13,5.5),(.40,.58,1.),300,3,(0,5,1))
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True
fl=Flakes(3800 if A_ else 3000,((-7,-7,0),(7,16,8)) if A_ else ((-4,-1.5,0),(4,12,5)),(.005,.012) if A_ else (.004,.009),clear=((0.8,-5.0,1.2),2.3) if A_ else ((1.6,.2,1.5),1.25))
bw=[light('POINT',(0,0,-50),(1,1,1),0)]
def cam_at(t):
    if A_: k=float(smooth(-.5,4.5,t)); p=V((1.05-.25*k,-5.2+.9*k,1.18)); a=V((.10,9,1.75)); cd.lens=43; cd.dof.focus_distance=(V((WX,WY,1))-p).length; cd.dof.aperture_fstop=1.2
    else: k=float(smooth(-.5,5,t)); p=V((1.75-.25*k,-.10+.30*k,1.55)); a=V((.40,WY-.35,1.17)); cd.lens=45; cd.dof.focus_distance=(V((WX,WY-.3,1.1))-p).length; cd.dof.aperture_fstop=1.1
    cam.location=p; cam.rotation_euler=(a-p).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=sp; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; sc.render.resolution_x=W_; sc.render.resolution_y=H_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.use_persistent_data=True; OFF=float(0 if A_ else .15)
for f in range(F0,F1,STEP):
    t=f/24+OFF; G,d,roll=shovel_at(t); b=body_at(t); base=np.array([WX,WY,.02]); w=lambda q:V(np.array(q)-np.array([0,0,FLOOR])); n,u=cyc(t); br=math.sin(t*2.1)*.6
    LO=float(key([(0,(.42,)),(.16,(.36,)),(.36,(.34,)),(.52,(.46,)),(.62,(.40,)),(.82,(.46,)),(1,(.42,))],u)[0]); gap=W.solve(hip=(b[4],b[5],b[6]),bend=(b[0]+br,b[1],b[2]),twist=b[3],look=(6,b[3]*.25),hands={'R':w(G),'L':w(G+d*LO)},shaft=V(d),feet={'L':(.17,-.30,0,R(8)),'R':(-.18,.24,0,R(-24))})
    y=V(d); z=(V((0,0,1))-y*y.z).normalized(); x=y.cross(z); z=Matrix.Rotation(R(roll),3,y)@z; x=y.cross(z); E.matrix_world=Matrix.Translation(V(G)+V(base))@Matrix((x,y,z)).transposed().to_4x4()
    k=float(smooth(.20,.38,u))*(u<.71); load.scale=(1,1,max(k,.001)); load.hide_render=k<.02; h,bare=shape(t); gr.set(h,bare); chunks(t); fl.at(t+3); cam_at(t); c.seed=f
    if f==F0 or STEP>1: print('frame',f,'u',round(u,2),{q:v for q,v in gap.items() if abs(v)>.004},round(time.time()-T0,1),flush=True)
    sc.render.filepath=out+'%04d.png'%f; bpy.ops.render.render(write_still=True)
print('done',round(time.time()-T0,1))
