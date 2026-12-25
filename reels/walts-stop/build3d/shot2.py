# shot2.py out w h samples first last [step] : from the dark hall. Walt opens the front door and the whole street is under snow. 128 frames
import bpy,sys,math,time,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'/tmp/claude-0/s/371896340450/scratchpad/tsg'); from yard import *; from actor import Walt,FLOOR
out,W_,H_,sp,F0,F1=sys.argv[1],*map(int,sys.argv[2:7]); STEP=int(sys.argv[7]) if len(sys.argv)>7 else 1; T0=time.time()
# indoors is y>17, the door sits at x .0 .. 1.0 like the house in the other shots is shifted so the driveway is straight ahead
white=solid('white',(.50,.49,.45),.45); wall=solid('hallw',(.20,.235,.205),.85); floor=tex('floor','weathered_plank_siding',1.3,(.55,.33,.20),.35); dk=solid('doorc',(.05,.08,.12),.35,Coat_Weight=.3); brass=solid('brass',(.55,.37,.14),.28,Metallic=1.)
FZ=.60; Dx0,Dx1,Dz=-.50,.50,FZ+2.08
gr=Ground(-15,15,-16,15.2,.075,fine=(-2.3,2.3,8,15.2)); h=gr.base(.34,.16); 
# faint dip where the walk and driveway are, all of it covered
h=h-.05*(1-smooth(1.4,1.9,np.abs(gr.X)))*smooth(-1.0,.5,gr.Y); gr.set(h,0*h)
old=set(bpy.data.objects); house(-3.6,0,7.6,(.50,.36,.30),'ap',seed=1); house(-13.4,1,7.4,(.42,.50,.62),'c',seed=2); house(6.6,1,7.6,(.42,.50,.40),'',seed=3)
bpy.context.view_layer.update(); M_=Matrix.Translation((0,-14.5,0))@Matrix.Rotation(math.pi,4,'Z')
for o in set(bpy.data.objects)-old: o.matrix_world=M_@o.matrix_world
lamp(3.25,-8.6,-1,1100); bpy.ops.mesh.primitive_uv_sphere_add(radius=.15,location=(1.85,-8.6,5.93)); bpy.context.object.data.materials.append(glow('halo',(1.,.55,.22),30)); lamp(9,-6.2,-1,300); tree(3.9,3.2,7.5,5); tree(-5.4,6.5,8,3); tree(7.5,-9,8,8); tree(-7.5,-9.5,8,11)
stk=solid('stake',(.95,.30,.03),.45); tip=glow('tip',(1.,.75,.35),1.2)
for x_ in(-1.72,1.72):
    for i_ in range(5): y_=.3+i_*2.9; bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=1.15,location=(x_+.03*math.sin(i_*9),y_,.62),rotation=(.05*math.sin(i_*5),.06*math.sin(i_*3+x_),0)); bpy.context.object.data.materials.append(stk); bpy.ops.mesh.primitive_cylinder_add(radius=.0145,depth=.10,location=(x_+.03*math.sin(i_*9)+.5*.06*math.sin(i_*3+x_),y_,1.10)); bpy.context.object.data.materials.append(tip)
box('mpost',2.42,2.51,-.35,-.26,0,1.05,solid('mp',(.16,.12,.09),.8)); bpy.ops.mesh.primitive_cylinder_add(radius=.12,depth=.46,location=(2.465,-.30,1.17),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(solid('mbox',(.05,.06,.07),.35,Metallic=.6)); lump('msnow',2.34,2.59,-.54,-.06,1.25,.13,SNOW,10)
# a car shape under the snow across the street
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24,location=(3.6,-6.4,.55)); o=bpy.context.object; o.scale=(2.2,.95,.62); o.data.materials.append(SNOW); o.data.shade_smooth(); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24,location=(3.75,-6.4,1.10)); o=bpy.context.object; o.scale=(1.25,.80,.55); o.data.materials.append(SNOW); o.data.shade_smooth()
# porch
PY=14.9; box('deck',-2.6,3.2,PY,17,.42,FZ,solid('deck',(.14,.13,.13),.7)); lump('decksnow',-2.55,3.15,PY-.02,16.55,FZ,.13,SNOW,30); box('beam',-2.7,3.3,PY,PY+.2,2.98,3.18,white); box('ceil',-2.7,3.3,PY,17,3.0,3.05,white,0)
for x in(-1.15,1.25): box('post',x-.07,x+.07,PY+.02,PY+.16,FZ,2.98,white); box('cap',x-.10,x+.10,PY-.01,PY+.19,2.86,2.98,white)
for a,b in((-2.6,-1.22),(1.32,3.2)):
    box('rail',a,b,PY+.05,PY+.13,1.42,1.50,white); lump('railsnow',a,b,PY+.02,PY+.16,1.50,.09,SNOW,14)
    for i in range(int((b-a)/.13)): q=a+.065+i*.13; box('bal',q-.018,q+.018,PY+.07,PY+.11,.62,1.42,white,0)
for i in range(3): lump('stepsnow',-.9,1.0,PY-.30*(i+1),PY-.30*i+.03,.44-.14*i,.13,SNOW,18)
light('POINT',(0,16.3,2.86),(1.,.62,.30),16,.10)
# hall
box('hf',-1.6,1.6,17,23,FZ-.05,FZ,floor,0); box('hc',-1.6,1.6,17,23,3.15,3.2,white,0); box('hl',-1.02,-.95,17,23,FZ,3.2,wall,0); box('hr',.95,1.02,17,23,FZ,3.2,wall,0)
box('fw1',-1.6,Dx0-.10,16.93,17.05,FZ,3.2,wall,0); box('fw2',Dx1+.10,1.6,16.93,17.05,FZ,3.2,wall,0); box('fw3',Dx0-.10,Dx1+.10,16.93,17.05,Dz+.10,3.2,wall,0)
for x in(Dx0-.12,Dx1): box('jamb',x,x+.12,16.88,17.08,FZ,Dz+.02,white,.008)
box('head',Dx0-.14,Dx1+.14,16.88,17.08,Dz,Dz+.13,white,.008); box('sillp',Dx0,Dx1,16.86,17.06,FZ-.01,FZ+.025,brass,.006); box('mat',-.42,.42,17.35,17.95,FZ,FZ+.012,solid('mat',(.05,.045,.04),.95),.004)
for g in(-1,1):
    box('base',min(g*.95,g*.93),max(g*.95,g*.93),17.05,23,FZ,FZ+.16,white,.004); box('chair',min(g*.95,g*.925),max(g*.95,g*.925),17.05,23,FZ+.92,FZ+.98,white,.006)
# frames on the wall
for i,(z,y) in enumerate(((1.95,18.1),(2.02,18.75))): box('fr',-.95,-.925,y-.14,y+.14,z-.19,z+.19,solid('frm',(.10,.055,.03),.4),.006); box('ph',-.924,-.920,y-.10,y+.10,z-.15,z+.15,solid('pho%d'%i,(.32,.30,.26),.25),0)
# the door: hinged on the left as we look out (+x side is left when facing -y), swings in
HXG=Dx1; DR=bpy.data.objects.new('Door',None); sc.collection.objects.link(DR); DR.location=(HXG,17.0,0); P=[box('leaf',-1.0,0,-.022,.022,FZ+.03,Dz-.01,dk,.004)]
P+=[box('pan',a,b,-.030,.030,c_,d_,dk,.010) for a,b,c_,d_ in((-.86,-.55,FZ+.25,FZ+.95),(-.45,-.14,FZ+.25,FZ+.95))]
P+=[box('dw',-.80,-.20,-.026,.026,FZ+1.18,FZ+1.86,solid('dglass',(.02,.035,.07),.05,Emission_Color=(.16,.30,.75,1),Emission_Strength=.30),0)]+[box('dwf',a,b,-.034,.034,c_,d_,dk,.006) for a,b,c_,d_ in((-.84,-.80,FZ+1.14,FZ+1.90),(-.20,-.16,FZ+1.14,FZ+1.90),(-.84,-.16,FZ+1.14,FZ+1.18),(-.84,-.16,FZ+1.86,FZ+1.90),(-.51,-.49,FZ+1.18,FZ+1.86))]
for g in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.030,location=(-.93,g*.062,FZ+1.0)); o=bpy.context.object; o.data.materials.append(brass); o.data.shade_smooth(); P.append(o); bpy.ops.mesh.primitive_cylinder_add(radius=.012,depth=.06,location=(-.93,g*.035,FZ+1.0),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(brass); P.append(o)
for o in P: o.parent=DR
# Walt from behind: already in coat, hat and gloves. faces -y
W=Walt(D+'walt2.blend'); WX=.02
key=lambda ks,u:(lambda i:(lambda a,b:np.array(a[1],float)+(np.array(b[1],float)-np.array(a[1],float))*float(smooth(a[0],b[0],u)))(ks[i],ks[i+1]))(max(i for i in range(len(ks)-1) if ks[i][0]<=u))
DA=[(0,(0,)),(.45,(0,)),(1.75,(96,)),(2.1,(101,)),(2.6,(100,)),(9,(100,))]   # door angle
light('AREA',(.55,20.9,3.0),(1.,.74,.52),14,.5,(-.1,17.6,1.3)); light('POINT',(-2.6,.4,5.6),(1.,.62,.30),240,.2); light('AREA',(0,15.2,2.7),(.75,.80,1.),24,1.0,(0,18.2,1.6)); sky(.30); light('AREA',(-9,4,9),(.40,.58,1.),300,7,(0,2,0)); light('AREA',(6,12,8),(.42,.58,1.),260,5,(0,6,0)); light('AREA',(0,12.5,4.2),(.45,.62,1.),110,2.5,(0,17.5,1.0))
fl=Flakes(5200,((-6,2,0),(6,14.6,7)),(.005,.012)); 
rs=np.random.default_rng(4); NG=500; gu=bpy.data.meshes.new('gust'); gu.from_pydata([(0,0,0)]*NG,[],[]); gu.attributes.new('r','FLOAT','POINT'); go=link('gust',gu,None); inst(go,solid('flake2',(.9,.93,1.),.6,Emission_Color=(.6,.7,1.,1),Emission_Strength=.06)); gt=rs.uniform(.8,4.8,NG); gp=np.stack([rs.uniform(-.45,.45,NG),0*gt+16.9,FZ+rs.uniform(.1,2.0,NG)],1); gv=np.stack([rs.normal(0,.12,NG),rs.uniform(.25,1.3,NG),rs.normal(-.25,.15,NG)],1); grd=rs.uniform(.0016,.0042,NG)
def gust(t): dt=np.maximum(t-gt,0); q=gp+gv*(1-np.exp(-1.2*dt))[:,None]/1.2; q[:,2]-=.22*dt; r=np.where((t>gt)&(q[:,2]>FZ+.01)&(dt<2.4),grd,0); gu.vertices.foreach_set('co',q.astype('f').ravel()); gu.attributes['r'].data.foreach_set('value',r.astype('f')); gu.update()
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True; cd.lens=41; cd.dof.aperture_fstop=2.0
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=sp; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; sc.render.resolution_x=W_; sc.render.resolution_y=H_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45; sc.render.use_persistent_data=True
for f in range(F0,F1,STEP):
    t=f/24; a=float(key(DA,t)[0]); DR.rotation_euler=(0,0,-R(a)); bpy.context.view_layer.update()
    wy=float(key([(0,(17.70,)),(.45,(17.70,)),(1.7,(18.30,)),(2.6,(18.30,)),(3.9,(17.62,)),(9,(17.55,))],t)[0]); wx=WX+float(key([(0,(-.10,)),(.45,(-.10,)),(1.7,(-.22,)),(2.6,(-.20,)),(3.9,(-.10,)),(9,(-.10,))],t)[0])
    RIG=Matrix.Translation((wx,wy,FZ+FLOOR+.012)); W.G.matrix_world=RIG; INV=RIG.inverted(); kw=DR.matrix_world.copy(); TR=1.2
    if t>TR: kw=Matrix.Translation(DR.matrix_world.translation)@Matrix.Rotation(-R(float(key(DA,TR)[0])),4,'Z')@Matrix.Diagonal((*DR.matrix_world.to_scale(),1))  # Walt lets go of the knob here, before the arm would cross the body; the door swings on
    knob=INV@(kw@V((-.93,.085,FZ+1.0))); sd='R'; rest=V((-.29,-.08,-.24)); go_=float(smooth(TR,TR+.7,t)); h_=knob.lerp(rest,go_); restL=V((.29,-.06+.03*math.sin(t*2),-.24)); ax=(V((0,-.35,1)).lerp(V((0,-1,.1)),go_)).normalized()
    st=float(smooth(2.6,3.9,t)); ph=st*math.pi*2; lift=lambda p_:max(0,math.sin(p_))*.07*(0<st<1); br=math.sin(t*2.0)*1.0; look=float(key([(0,(8,)),(1.0,(4,)),(2.2,(-2,)),(3.2,(6,)),(4.4,(-3,)),(9,(-3,))],t)[0]); yaw=float(key([(0,(-8,)),(1.2,(-6,)),(2.3,(10,)),(3.4,(-4,)),(4.6,(-14,)),(9,(-14,))],t)[0])
    gap=W.solve(hip=(0,0,-.02),bend=(4+br*.6,3+br,2),look=(look,yaw),twist=yaw*.2,hands={'R':h_,'L':restL},shaft=ax,curl=60-28*float(smooth(TR,TR+.25,t)),feet={'L':(.13,.0,lift(ph),R(8)),'R':(-.13,.05,lift(ph+math.pi),R(-9))},elbow=(.6,.5,-.7),shrug=float(smooth(1.0,1.6,t))*5-float(smooth(2.0,3.2,t))*3)
    fl.at(t+4); gust(t); k=float(smooth(-.5,6,t)); p=V((.10-.04*k,21.4-.75*k,FZ+1.50)); aim=V((-.02,17,FZ+1.17)); cam.location=p; cam.rotation_euler=(aim-p).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(p-V((wx,wy-.1,1.9))).length+float(smooth(1.6,2.8,t))*1.2; c.seed=f
    if f==F0 or STEP>1: print('frame',f,{q:v for q,v in gap.items() if abs(v)>.004},round(time.time()-T0,1),flush=True)
    sc.render.filepath=out+'%04d.png'%f; bpy.ops.render.render(write_still=True)
print('done',round(time.time()-T0,1))
