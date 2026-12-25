# shot4.py out w h samples first last [step] : Walt straightens up at the end of the driveway, the city plow goes by and buries it again. 104 frames
import bpy,sys,math,time,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'/tmp/claude-0/s/371896340450/scratchpad/tsg'); from yard import *; from actor import Walt,FLOOR; from cityplow import plow
out,W_,H_,sp,F0,F1=sys.argv[1],*map(int,sys.argv[2:7]); STEP=int(sys.argv[7]) if len(sys.argv)>7 else 1; T0=time.time()
WX,WY=.0,.75; W=Walt(D+'walt2.blend'); W.G.location=(WX,WY,FLOOR+.02); W.G.rotation_euler=(0,0,R(-6))
AMT=[]
for o_ in W.obs:
    if o_.name.startswith('Hat'): AMT.append((settle(o_.data.materials[0],.25,.85,.34),.34,.80))
    if o_.name.startswith('Body'): AMT.append((settle(o_.data.materials[0],.30,.92,.26),.26,.86))
gr=Ground(-9,9,-13,17,fine=(-2.6,2.6,-2.4,1.6)); E,load=shovel(); load.hide_render=True
house(-3.6,17,7.6,(.42,.50,.62),'cdpb'); house(-13.2,18,7.4,(.52,.36,.30),'a',seed=1); house(6.6,18,7.6,(.42,.50,.40),'c',seed=2)
tree(-6.0,9.5,8,3); tree(6.2,11,7.5,5); tree(-9.5,4,8,8); lamp(-3.4,.4,1); lamp(12,.2,-1,300)
stk=solid('stake',(.95,.30,.03),.45); tip=glow('tip',(1.,.75,.35),1.2)
for x_ in(-1.72,1.72):
    for i_ in range(6):
        y_=.3+i_*2.9; bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=1.15,location=(x_+.03*math.sin(i_*9),y_,.60),rotation=(.05*math.sin(i_*5),.06*math.sin(i_*3+x_),0)); bpy.context.object.data.materials.append(stk); bpy.ops.mesh.primitive_cylinder_add(radius=.0145,depth=.10,location=(x_+.03*math.sin(i_*9)+.5*.06*math.sin(i_*3+x_),y_,1.08)); bpy.context.object.data.materials.append(tip)
box('mpost',2.42,2.51,-.35,-.26,0,1.05,solid('mp',(.16,.12,.09),.8)); bpy.ops.mesh.primitive_cylinder_add(radius=.12,depth=.46,location=(2.465,-.30,1.17),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(solid('mbox',(.05,.06,.07),.35,Metallic=.6)); lump('msnow',2.34,2.59,-.54,-.06,1.25,.13,SNOW,10)
# the truck. blade nose reaches x at time t
root,wheels,lb,be,TR=plow(); VX=9.2; TP=1.62; YR=-3.05   # truck middle passes Walt at TP
tx=lambda t:-(t-TP)*VX
f0,f1=-40,160
for f in(f0,f1):
    root.location=(tx(f/24),YR,.05); root.keyframe_insert('location',frame=f)
    for w_ in wheels: w_.rotation_euler=(0,tx(f/24)/.52,0); w_.keyframe_insert('rotation_euler',frame=f)
for o in [root]+wheels:
    a=o.animation_data.action
    for fc in a.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
key=lambda ks,u:(lambda i:(lambda a,b:np.array(a[1],float)+(np.array(b[1],float)-np.array(a[1],float))*float(smooth(a[0],b[0],u)))(ks[i],ks[i+1]))(max(i for i in range(len(ks)-1) if ks[i][0]<=u))
# t : bend spine,chest,neck, look down, look yaw, hip x y z, shrug
BODY=[(0,(24,18,-10,10,0,0,-.05,-.07,0)),(.25,(24,18,-10,10,0,0,-.05,-.07,0)),(1.05,(-7,-4,-2,-8,4,0,-.03,0,0)),(1.22,(-7,-4,-1,-4,30,0,-.03,0,1)),(1.52,(-9,-3,8,8,18,0,.03,-.03,9)),(2.05,(-6,0,8,8,-10,0,.03,-.03,9)),(2.75,(-1,3,4,2,-48,0,-.02,0,2)),(3.25,(0,3,4,2,-50,0,-.02,0,1)),(3.80,(3,7,16,21,-3,0,-.02,-.005,-1)),(6,(4,8,17,22,-2,0,-.02,-.01,-2))]
GRIP=[(0,(-.10,-.40,1.02)),(.25,(-.10,-.40,1.02)),(1.05,(-.15,-.36,1.335)),(6,(-.15,-.36,1.335))]; DIR=[(0,(.04,-.50,-.90)),(.25,(.04,-.50,-.90)),(1.05,(-.03,-.10,-1)),(6,(-.03,-.10,-1))]
X_,Y_=gr.X,gr.Y; H0=gr.base(); H0=np.where(Y_<-1.6,H0,H0); w0=.06*gr.n2
CLR=(1-smooth(DX1-.12,DX1+.10,np.abs(X_)+w0))*smooth(-1.75,-1.55,Y_+.10*gr.n2); bank=.17*np.exp(-((np.abs(X_)-DX1-.38)/.30)**2)*smooth(-1.4,-.6,Y_)*(1+.9*gr.n2+.35*gr.n3)*smooth(17,15,Y_); PATH=.012+.022*np.clip(gr.n2+.3,0,1)+.010*gr.n3
RID=(.66*np.exp(-np.abs((Y_+.92)/.56)**2.6)+.10*np.exp(-((Y_-.1)/.55)**2))*(1+.34*gr.n2+.17*gr.n3+.30*gr.n1); LANE=smooth(-4.75,-4.55,Y_+.08*gr.n2)*smooth(-1.30,-1.55,Y_+.08*gr.n2)
def shape(t):
    h=H0+bank; rim=.035*np.exp(-((CLR-.35)/.25)**2)*(1+gr.n3); h=h*(1-CLR)+PATH*CLR+rim*(CLR<.9); bare=CLR*smooth(.10,-.35,gr.n2+.4*gr.n3)*.8
    b=tx(t)-3.9; done=smooth(b+.3,b+1.3,X_); done2=smooth(b+1.0,b+3.6,X_)
    h=h*(1-LANE*done)+LANE*done*(.018+.02*np.clip(gr.n2,0,1)+.008*gr.n3); bare=np.maximum(bare*(1-smooth(.05,.25,RID*done2)),LANE*done*smooth(.30,-.25,gr.n2+.4*gr.n3)*.85); return np.maximum(h,h*.35+RID*done2),bare
# the wave of snow off the blade
rs=np.random.default_rng(8)
def spray(n,k,g,sp_,rr,side,up,seed,mat):
    r_=np.random.default_rng(seed); e=r_.uniform(TP-1.7,TP+1.5,n); v=np.stack([-VX*.42+r_.normal(0,sp_,n),side*r_.uniform(.35,1.25,n)+r_.normal(0,sp_*.35,n),up*r_.uniform(.35,1.2,n)],1); p=np.stack([tx(e)-3.75+r_.normal(0,.25,n),YR+1.45+r_.normal(0,.12,n),r_.uniform(.1,.85,n)],1); me=bpy.data.meshes.new('spray'); me.from_pydata([(0,0,0)]*n,[],[]); me.attributes.new('r','FLOAT','POINT'); o=link('spray',me,None); inst(o,mat,0 if n>4000 else 1); rad=rr[0]+(rr[1]-rr[0])*r_.random(n)**2.4; return dict(e=e,v=v,p=p,k=k,g=g,me=me,r=rad,o=o)
def fly(s,t):
    dt=t-s['e']; on=dt>0; d=np.maximum(dt,0)[:,None]; k=s['k']; G_=np.array([0,0,-s['g']]); q=s['p']+(s['v']-G_/k)*(1-np.exp(-k*d))/k+G_/k*d; q[:,0]+=.25*d[:,0]; gz=np.where((np.abs(q[:,1]+.92)<.6),.45,.03); vz=(s['v'][:,2]-G_[2]/k)*np.exp(-k*d[:,0])+G_[2]/k; dead=(q[:,2]<gz)&(vz<0); r=np.where(on&~dead,s['r'],0); q[~on|dead]=(0,0,-9); s['me'].vertices.foreach_set('co',q.astype('f').ravel()); s['me'].attributes['r'].data.foreach_set('value',r.astype('f')); s['me'].update()
pow_=solid('powder',(.9,.93,1.),.7,Emission_Color=(.6,.7,1.,1),Emission_Strength=.03)
SP=[spray(3200,.45,9.8,.9,(.008,.055),2.3,3.6,1,SNOW),spray(30000,1.9,9.8*.55,1.3,(.0022,.008),4.2,6.0,2,pow_),spray(110000,2.9,1.25,1.7,(.0014,.0046),9.0,6.4,3,pow_)]
light('AREA',(-2.5,WY-6,3.2),(1.,.70,.42),75,1.6,(0,WY,1.2)); sky(.30); light('AREA',(4,2,9),(.42,.58,1.),420,6,(0,17,3)); light('AREA',(-9,-6,9),(.45,.62,1.),420,7,(0,6,0)); light('AREA',(5.5,9,5.5),(.40,.58,1.),300,3,(0,1,1))
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True; cd.lens=56; cd.dof.aperture_fstop=1.6
fl=Flakes(4600,((-7,-8,0),(7,14,8)),(.005,.011),clear=((1.0,-8.4,1.4),1.9))
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=sp; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; sc.render.resolution_x=W_; sc.render.resolution_y=H_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.use_persistent_data=True; sc.render.fps=24
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.45
TS=set(o.name for o in TR)
for o in bpy.data.objects:
    if o.type in('MESH','CURVES','FONT') and o.name not in TS: o.cycles.use_motion_blur=False
    elif o.type=='MESH': o.cycles.use_deform_motion=False
for f in range(F0,F1,STEP):
    sc.frame_set(f); t=f/24; b=key(BODY,t); G=key(GRIP,t); d=key(DIR,t); d/=np.linalg.norm(d); rig=W.G.matrix_world; base=Matrix.Translation((WX,WY,.02))@Matrix.Rotation(R(-6),4,'Z'); w=lambda q:V(np.array(q)-np.array([0,0,FLOOR])); br=math.sin(t*2.6)*.8
    gap=W.solve(hip=(b[5],b[6],b[7]),bend=(b[0]+br,b[1],b[2]),twist=b[4]*.22,look=(b[3],b[4]*.62),shrug=b[8],hands={'R':w(G),'L':w(G+d*(.27 if t>1.05 else 0.30-.03*float(smooth(.25,1.05,t))))},shaft=V(d),feet={'L':(.16,-.10,0,R(10)),'R':(-.17,.06,0,R(-16))},elbow=(.95,.15,-.35))
    y=V(d); q=V((0,-1,0)) if abs(d[2])>.8 else V((0,0,1)); z=(q-y*y.dot(q)).normalized(); x=y.cross(z); E.matrix_world=base@Matrix.Translation(V(G))@Matrix((x,y,z)).transposed().to_4x4()
    hit=float(smooth(TP-.25,TP+.55,t)); 
    for s_,a,z_ in AMT: s_.default_value=a+(z_-a)*hit
    h,bare=shape(t); gr.set(h,bare); [fly(s,t) for s in SP]; fl.at(t+5)
    flash=max(0,math.cos(f*2*math.pi/11))**2; lb.data.energy=900*flash; be.default_value=2+30*flash
    k=float(smooth(-.5,5,t)); sh=.020*math.exp(-((t-TP)/.5)**2); p=V((.95-.18*k+sh*math.sin(f*2.3),-8.5+.55*k,1.42+sh*math.sin(f*3.1))); a=V((.02,WY,1.08)); cam.location=p; cam.rotation_euler=(a-p).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(V((WX,WY,1.2))-p).length; c.seed=f
    if f==F0 or STEP>1: print('frame',f,{q:v for q,v in gap.items() if abs(v)>.004},round(time.time()-T0,1),flush=True)
    sc.render.filepath=out+'%04d.png'%f; bpy.ops.render.render(write_still=True)
print('done',round(time.time()-T0,1))
