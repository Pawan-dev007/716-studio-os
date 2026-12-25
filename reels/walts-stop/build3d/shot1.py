# shot1.py out w h samples first last [step] : dark kitchen before dawn. a hand takes the coat off its hook, the bus driver's cap stays. 104 frames
import bpy,sys,math,time,numpy as np,bmesh; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'/tmp/claude-0/s/371896340450/scratchpad/tsg'); from yard import *; from actor import Walt,FLOOR
out,W_,H_,sp,F0,F1=sys.argv[1],*map(int,sys.argv[2:7]); STEP=int(sys.argv[7]) if len(sys.argv)>7 else 1; T0=time.time(); HZ=1.60; CX,HX=.115,-.185
def cyl(r,d,loc,rot,m,n=40,bev=.002,par=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=loc,rotation=rot); o=bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    if par: o.parent=par
    return o
def grain(k,c,sc_,st,rough=.7,sheen=0,stretch=(1,1,1),c2=None):
    m=bpy.data.materials.new(k); N,b=pr(m); L=N.links.new; b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(tc.outputs['Object'],mp.inputs[0]); n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=6; L(mp.outputs[0],n.inputs['Vector']); u=N.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=.4/sc_; L(n.outputs[0],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal']); x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; L(n.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*[v*.75 for v in c],1); x.inputs[7].default_value=(*(c2 or [v*1.25 for v in c]),1); L(x.outputs[2],b.inputs['Base Color']); return m
plaster=grain('plaster',(.36,.38,.33),14,.12,.85); wood=grain('wood',(.20,.105,.05),26,.25,.45,0,(1,14,14)); white=grain('paint',(.55,.54,.50),40,.06,.42); brass=solid('brass',(.55,.37,.14),.28,Metallic=1.); iron=solid('iron',(.05,.05,.055),.4,Metallic=.9)
# wall with the hooks, cased opening on the left into the kitchen
box('wall',-.40,3,0,.14,1.18,2.9,plaster,0); box('wall2',-.40,3,0,.14,0,1.18,plaster,0); box('casing',-.485,-.385,-.022,.16,0,2.2,white,.006); box('casein',-.51,-.485,-.012,.15,0,2.2,white,.004)
for i in range(42): box('bead',-.385+i*.08,-.307+i*.08,-.014,0,0,1.10,white,.006)
box('cap',-.385,3,-.034,0,1.10,1.135,white,.008); box('rail',-.355,1.6,-.024,0,HZ-.075,HZ+.055,wood,.010)
def hook(x):
    cyl(.021,.008,(x,-.028,HZ-.012),(math.pi/2,0,0),brass); cu=bpy.data.curves.new('hk','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0052; cu.bevel_resolution=5; cu.use_fill_caps=True
    for P_ in([(0,-.03,-.012),(0,-.055,-.030),(0,-.082,-.016),(0,-.088,.012)],[(0,-.03,-.005),(0,-.070,.020),(0,-.108,.036),(0,-.122,.066)]):
        s=cu.splines.new('BEZIER'); s.bezier_points.add(3)
        for p,q in zip(s.bezier_points,P_): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new('hook',cu); sc.collection.objects.link(o); o.location=(x,0,HZ); cu.materials.append(brass); [bpy.ops.mesh.primitive_uv_sphere_add(radius=.0088,location=(x,y,HZ+z)) or bpy.context.object.data.materials.append(brass) or bpy.context.object.data.shade_smooth() for y,z in((-.088,.014),(-.122,.068))]
[hook(x) for x in(HX,CX,CX+.30,CX+.60)]
# the cap: navy wool crown, band with a silver cord, patent peak, plain badge
cap=bpy.data.objects.new('Cap',None); sc.collection.objects.link(cap); navy=grain('navy',(.016,.022,.045),520,.55,.85,.35); band=grain('band',(.010,.012,.020),700,.6,.8,.2,(1,1,.25)); pat=solid('patent',(.006,.006,.007),.10,Coat_Weight=1.); silver=solid('silver',(.62,.62,.60),.24,Metallic=1.)
def rng(prof,m,n=96,sm=True):
    vs=[];
    for rx,ry,z,pk,pt in prof:
        for i in range(n):
            a=i*2*math.pi/n; e=1+pt*abs(math.cos(4*a))**3*.05; fr=max(0,-math.sin(a)); vs.append((rx*math.cos(a)*e,ry*math.sin(a)*e,z+pk*fr**1.5+.0016*pt*math.sin(a*7+1)))
    k=len(prof); o=mesh('capm',vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,sm); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1; o.parent=cap; return o
rng([(.079,.098,-.001,0,0),(.082,.101,0,0,0),(.083,.102,.004,0,0),(.083,.102,.040,.004,0),(.081,.100,.043,.004,0)],band)
rng([(.081,.100,.040,.004,0),(.088,.108,.046,.008,.3),(.108,.128,.060,.016,.8),(.124,.144,.072,.024,1),(.129,.149,.079,.029,1),(.127,.147,.085,.031,1),(.112,.130,.089,.031,.8),(.075,.09,.088,.026,.4),(.03,.035,.086,.02,0),(.001,.001,.086,.018,0)],navy)
rng([(.1275,.1475,.0755,.0265,1),(.1315,.1515,.0775,.0278,1),(.1315,.1515,.0805,.0292,1),(.1275,.1475,.0825,.0300,1)],navy)
vs=[]; nu,nv=40,10
for j in range(nv+1):
    for i in range(nu+1): a=-math.pi/2+(i/nu*2-1)*1.13; w=j/nv; q=math.cos((i/nu*2-1)*1.13)**.55; ext=.062*q*w; vs.append((( .083+ext*.80)*math.cos(a),(.102+ext)*math.sin(a),.006-.040*w*q-.012*w*w*q))
pk=mesh('peak',vs,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],pat,True); q=pk.modifiers.new('s','SOLIDIFY'); q.thickness=.0028; q=pk.modifiers.new('b','BEVEL'); q.width=.001; pk.parent=cap
cu=bpy.data.curves.new('cord','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0026; s=cu.splines.new('POLY'); K=60; s.points.add(K)
for i in range(K+1): a=-math.pi/2+(i/K*2-1)*1.25; s.points[i].co=(.0862*math.cos(a),.1055*math.sin(a),.010+.0016*math.sin(i*1.5),1)
co_=bpy.data.objects.new('cord',cu); sc.collection.objects.link(co_); cu.materials.append(silver); co_.parent=cap
for g in(-1,1): a=-math.pi/2+g*1.25; cyl(.0072,.006,(.0865*math.cos(a),.1055*math.sin(a),.012),(math.pi/2,0,a+math.pi/2),silver,24,.0015,cap)
bd=[(0,.024),(.010,.019),(.020,.020),(.021,.002),(.014,-.014),(0,-.023),(-.014,-.014),(-.021,.002),(-.020,.020),(-.010,.019)]
bm_=mesh('badge',[(x,-.1055-.002,z+.040) for x,z in bd]+[(x*.82,-.1055-.0065,z*.82+.040) for x,z in bd],[tuple(range(10,20))]+[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)],silver); bm_.parent=cap; bm_.modifiers.new('b','BEVEL').width=.0008
for tx_,z_,sz in(('DRIVER',.0445,.0082),('31',.0300,.0110)): cu=bpy.data.curves.new('t','FONT'); cu.body=tx_; cu.size=sz; cu.align_x='CENTER'; cu.extrude=.0005; o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); o.location=(0,-.1123,z_); o.rotation_euler=(math.pi/2,0,0); cu.materials.append(solid('enamel',(.02,.03,.07),.3)); o.parent=cap
cap.location=(HX,-.108,HZ-.020); cap.rotation_euler=(R(13),R(-3),R(9))
# the coat
with bpy.data.libraries.load(D+'coat.blend') as (a,b): b.objects=['Coat']
coat=b.objects[0]; sc.collection.objects.link(coat); cm=coat.data; b=bmesh.new(); b.from_mesh(cm); hk=np.array(coat['hook']); bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<hk[2]-.895],context='VERTS'); b.to_mesh(cm); b.free(); q=coat.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2
q=coat.modifiers.new('t','SOLIDIFY'); q.thickness=.003; q.offset=-1; q.use_quality_normals=False; coat.data.materials.append(solid('lining',(.055,.030,.018),.85)); q.material_offset=1; q.material_offset_rim=0
nC=len(cm.vertices); C0=np.empty(nC*3,'f'); cm.vertices.foreach_get('co',C0); C0=C0.reshape(-1,3)-hk; print('coat',nC,C0.min(0),C0.max(0)); C0[:,1]-=C0[:,1].max(); C0+=np.array([CX,-.030,HZ-.018+.012])
KO=set(bpy.data.objects)
# kitchen beyond the opening, soft
box('floor',-6,3,-4,5,-.05,0,wood,0); box('kwall',-5,3,3.4,3.5,0,1.15,plaster,0); box('kwallb',-5,-1.95,3.4,3.5,1.15,2.9,plaster,0); box('kwallc',-.75,3,3.4,3.5,1.15,2.9,plaster,0); box('kwalld',-1.95,-.75,3.4,3.5,2.25,2.9,plaster,0); box('side',-3.6,-3.5,-3,3.5,0,2.9,plaster,0); box('ceil',-5,3,-4,5,2.9,3,plaster,0)
box('nightsky',-2.4,-.3,3.9,3.95,.9,2.6,glow('night',(.10,.22,.60),1.1),0)
for x in(-1.95,-1.37,-.80): box('mull',x,x+.05,3.38,3.46,1.15,2.25,white,.004)
for z in(1.15,1.68,2.20): box('mull',-1.95,-.75,3.38,3.46,z,z+.05,white,.004)
lump('sill',-1.92,-.78,3.52,3.66,1.18,.12,SNOW,12); box('counter',-3.2,-.3,2.75,3.4,.88,.93,wood,.01); box('cupb',-3.2,-.3,2.80,3.4,.08,.88,white,.01); cyl(.10,.17,(-1.55,3.02,1.02),(0,0,0),iron,40,.03); cyl(.03,.03,(-1.55,3.02,1.12),(0,0,0),iron,24,.01); cyl(.045,.10,(-1.18,2.98,.98),(0,0,0),solid('mug',(.55,.16,.03),.35),32,.004)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,location=(-1.02,3.05,1.98)); 
bpy.context.object.data.materials.append(glow('stove',(1.,.55,.22),7)); bpy.context.object.scale=(1.6,.5,.35)
light('POINT',(-1.02,2.9,1.90),(1.,.55,.22),7,.06)
for o in set(bpy.data.objects)-KO: o.location.x-=1.25 if not o.name.startswith(('floor','ceil')) else 0
light('AREA',(-3.2,1.6,2.6),(.30,.48,1.),14,1.2,(-2.6,3.4,1.2))
# Walt, back to us at the right edge. sweater instead of the coat, bare hands
W=Walt(D+'walt2.blend'); B=next(o for o in W.obs if o.name.startswith('Body')); 
for o in W.obs:
    if o.name.startswith('Hat'): o.hide_render=True
m=bpy.data.materials.new('arm'); N,b=pr(m); L=N.links.new; kn=grain('knit',(.030,.050,.032),1,.0,.9,.5); at=N.nodes.new('ShaderNodeAttribute'); at.attribute_name='glove'; geo=N.nodes.new('ShaderNodeNewGeometry'); tc=N.nodes.new('ShaderNodeTexCoord')
def im(f,u): t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+f); q=N.nodes.new('ShaderNodeUVMap'); q.uv_map=u; L(q.outputs[0],t.inputs[0]); return t.outputs[0]
def mix(f,a,b_,bt='MIX'):
    x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=bt
    if isinstance(f,float): x.inputs[0].default_value=f
    else: L(f,x.inputs[0])
    for i,v in((6,a),(7,b_)):
        if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
        else: L(v,x.inputs[i])
    return x.outputs[2]
ns=N.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=38; ns.inputs['Detail'].default_value=5; L(tc.outputs['Object'],ns.inputs[0]); hand=mix(ns.outputs[0],(.40,.19,.115),(.56,.33,.225)); wv=N.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=30; wv.inputs['Distortion'].default_value=1.2; L(tc.outputs['Object'],wv.inputs[0]); knit=mix(wv.outputs[1],(.018,.030,.020),(.050,.080,.052)); L(mix(at.outputs['Fac'],knit,hand),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7; bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.003; L(wv.outputs[1],bu.inputs['Height']); inv=N.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=.45; L(at.outputs['Fac'],inv.inputs[1]); inv.use_clamp=True; L(inv.outputs[0],bu.inputs['Strength']); L(bu.outputs[0],b.inputs['Normal']); B.data.materials[0]=m
WP=V((.62,-.66,FLOOR)); yaw=R(180+14); W.G.location=WP; W.G.rotation_euler=(0,0,yaw); RIG=Matrix.Translation(WP)@Matrix.Rotation(yaw,4,'Z')
key=lambda ks,u:(lambda i:(lambda a,b:np.array(a[1],float)+(np.array(b[1],float)-np.array(a[1],float))*float(smooth(a[0],b[0],u)))(ks[i],ks[i+1]))(max(i for i in range(len(ks)-1) if ks[i][0]<=u))
# grip point in the world: comes in from the right, takes the collar, lifts it over the hook, away
GP=(CX+.012,-.125,HZ-.055); HK=[(0,(.62,-.42,1.02)),(1.05,(.62,-.42,1.02)),(1.85,GP),(2.15,GP),(2.55,(GP[0]+.005,GP[1]-.045,GP[2]+.105)),(2.85,(GP[0]+.05,GP[1]-.16,GP[2]+.075)),(3.55,(GP[0]+.60,GP[1]-.34,GP[2]-.42)),(6,(GP[0]+.8,GP[1]-.4,GP[2]-.7))]
CURL=[(0,(25,)),(1.4,(18,)),(1.85,(30,)),(2.10,(78,)),(6,(80,))]
LP=V((-2.1,-2.9,2.75)); light('SPOT',LP,(.26,.46,1.),150,.035,(-.02,0,1.48),44); dr=(V((-.02,0,1.48))-LP).normalized(); sx=dr.cross(Z_:=V((0,0,1))).normalized(); sy=sx.cross(dr); mid=LP+dr*1.75
def bar(u0,u1,v0,v1): o=mesh('gobo',[mid+sx*u+sy*v for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],[(0,1,2,3)],iron); o.visible_camera=False
hw,hh=.255,.43
[bar(*q) for q in((-3,-hw,-3,3),(hw,3,-3,3),(-hw,hw,-3,-hh),(-hw,hw,hh,3),(-.014,.014,-hh,hh),(-hw,hw,-.014,.014))]
light('AREA',(-1.6,-1.6,2.2),(.38,.55,1.),9,.7,(-.05,0,1.45)); light('AREA',(-.75,-.62,1.95),(.55,.70,1.),1.3,.18,(HX,-.12,HZ+.02)); light('AREA',(1.7,-1.05,1.9),(1.,.55,.22),10,.35,(0,0,1.45)); light('AREA',(-1.3,1.1,2.0),(1.,.60,.28),6,.5,(-.4,-.2,1.5)); sky(.05)
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True; cd.lens=44; cd.dof.aperture_fstop=1.7; cd.sensor_width=36
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=sp; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.025; sc.render.resolution_x=W_; sc.render.resolution_y=H_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.78; sc.render.use_persistent_data=True
lo=np.clip(-(C0[:,2]-HZ)/.85,0,1)
for f in range(F0,F1,STEP):
    t=f/24; ex=float(key([(0,(.55,)),(.15,(.55,)),(1.5,(0,)),(2.7,(0,)),(3.9,(.40,)),(9,(.5,))],t)[0]); RIG=Matrix.Translation(WP+V((ex,-.10*ex,.012*abs(math.sin(ex*9)))))@Matrix.Rotation(yaw,4,'Z'); W.G.matrix_world=RIG; INV=RIG.inverted(); g=key(HK,t)+np.array([ex if t<1.6 else 0,0,0]); cu_=float(key(CURL,t)[0]); w=INV@V(g); ax=(INV.to_3x3()@V((.15,-.55,.82))).normalized()
    side='R' if (RIG@V((-.2,0,.5))).x<(RIG@V((.2,0,.5))).x else 'L'; oth='L' if side=='R' else 'R'; s_=1 if oth=='L' else -1
    gap=W.solve(bend=(4,4,6),lean=0,look=(4,0),hands={side:w,oth:V((.30*s_,-.05,-.25))},shaft=ax,curl=cu_,feet={'L':(.15,0,0,0),'R':(-.15,0,0,0)},elbow=(.45,.2,-1.))
    P=C0.copy(); 
    if t>2.0:
        lag=t-lo*.16; d=np.stack([np.interp(lag,np.linspace(2,6,193),[key(HK,u)[i]-GP[i] for u in np.linspace(2,6,193)]) for i in range(3)],1); sw=.05*lo*math.sin((t-2.5)*5)*max(0,min(1,(t-2.4)*2)); d[:,1]=np.minimum(d[:,1],0); P=P+d; P[:,0]+=sw*.5; gx=np.exp(-(np.linalg.norm(C0-np.array(GP),axis=1)/.07)**2)*float(smooth(2.0,2.2,t)); P+=gx[:,None]*(np.array([0,-.012,.004]))
    cm.vertices.foreach_set('co',P.astype('f').ravel()); cm.update()
    j=float(smooth(2.35,2.5,t)); cap.rotation_euler=(R(13),R(-3+1.6*j*math.exp(-max(0,t-2.45)*2.2)*math.sin((t-2.45)*13)),R(9))
    k=float(smooth(-.5,5,t)); e2=float(smooth(2.6,4.8,t)); p=V((.60-.10*k-.06*e2,-1.62+.14*k+.16*e2,1.52)); a=V((-.165-.03*k-.02*e2,0,1.455+.01*k+.045*e2)); cam.location=p; cam.rotation_euler=(a-p).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(V((HX+.05,-.16,HZ))-p).length; c.seed=f
    if f==F0 or STEP>1: print('frame',f,side,{q:v for q,v in gap.items() if abs(v)>.004},round(time.time()-T0,1),flush=True)
    sc.render.filepath=out+'%04d.png'%f; bpy.ops.render.render(write_still=True)
print('done',round(time.time()-T0,1))
