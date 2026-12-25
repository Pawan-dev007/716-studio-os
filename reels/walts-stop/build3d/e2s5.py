# e2s5.py x out w h samples first last [step] : inside the truck. a child's yellow knit hat swings from the mirror, the street goes by. 84 frames
from ep2 import *; import random
_,out,W_,H_,sp,F0,F1,STEP=args(); rn=np.random.default_rng(4)
# the street runs along +y. houses face it from both sides, everything out there is out of focus
def put(M,fn):
    old=set(bpy.data.objects); fn()
    for o in [o for o in bpy.data.objects if o not in old]: o.matrix_world=M@o.matrix_world
for i,(s_,y_) in enumerate(((-1,16),(1,19),(-1,29),(1,33),(-1,43),(1,48))): put(Matrix.Translation((s_*9.5,y_,0))@Matrix.Rotation(s_*math.pi/2*-1+math.pi*0,4,'Z')@Matrix.Translation((0,0,0)),lambda:house(-3.6,0,7.6,((.42,.50,.62),(.52,.36,.30),(.42,.50,.40),(.60,.58,.52))[i%4],('ap','cd','bp','acp','d','cp')[i],seed=i))
for s_,y_ in((-1,11),(1,23),(-1,36),(1,50)): put(Matrix.Translation((s_*5.2,y_,0)),lambda:lamp(0,0,-s_,520))
for s_,y_ in((1,12),(-1,23),(1,27),(-1,38),(1,42)): tree(s_*6.4,y_,7.5,int(y_))
g=[(x,y,(.05 if abs(x)<3.4 else .34)+.10*fbm(x,y,.5,3)+(.38*math.exp(-((abs(x)-3.9)/.5)**2))) for y in np.arange(0,80,.35) for x in np.arange(-14,14.1,.35)]; nx=len(np.arange(-14,14.1,.35)); ny=len(np.arange(0,80,.35)); mesh('road',g,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],SNOW,True)
# inside of the cab
CAB=bpy.data.objects.new('cab',None); sc.collection.objects.link(CAB); old=set(bpy.data.objects)
blk=solid('plas',(.020,.021,.024),.55); hdl=solid('head',(.10,.10,.105),.9); pil=solid('pil',(.045,.046,.05),.8); fab=tex('dashtex','brown_leather',3.,(.10,.10,.11),.5)
box('header',-.95,.95,-.25,.12,1.905,2.02,hdl,.03); mesh('hl',[(-.95,-.3,1.94),(.95,-.3,1.94),(.95,-1.6,1.98),(-.95,-1.6,1.98)],[(0,1,2,3)],hdl)
for g_ in(-1,1): mesh('apil',[(g_*.80,.02,1.93),(g_*.92,.02,1.93),(g_*1.02,.62,1.25),(g_*.90,.62,1.25)],[(0,1,2,3)],pil).modifiers.new('s','SOLIDIFY').thickness=.06
box('dash',-1.0,1.0,.18,.80,1.02,1.235,fab,.06); box('dashb',-1.,1.,.10,.22,.75,1.17,fab,.05); box('vent',-.14,.14,.090,.105,1.06,1.13,blk,.01); [box('slat',-.13,.13,.082,.092,1.068+i*.013,1.072+i*.013,solid('sl',(.05,.05,.055),.4),0) for i in range(5)]; box('radio',-.13,.13,.090,.104,.93,1.03,glow('radio',(.25,.65,1.),.9),.008)
box('binn',-.62,-.26,.12,.34,1.17,1.30,blk,.05); box('gauges',-.58,-.30,.112,.119,1.19,1.27,glow('gau',(.95,.75,.45),1.3),.01); bpy.ops.mesh.primitive_torus_add(major_radius=.19,minor_radius=.015,location=(-.44,-.02,1.14),rotation=(R(64),0,0)); bpy.context.object.data.materials.append(blk)
# mirror: housing, glass, stem
hs=box('mirh',-.135,.135,-.026,.010,1.735,1.815,blk,.018); gl=box('mirg',-.124,.124,-.0285,-.0262,1.745,1.805,solid('mirr',(.75,.80,.85),.02,Metallic=1.),.006); bpy.ops.mesh.primitive_cylinder_add(radius=.011,depth=.12,location=(0,.035,1.86),rotation=(R(-28),0,0)); bpy.context.object.data.materials.append(blk)
# windshield: flakes stuck to it, two wipers
wsp=lambda u,v:np.array([u*(.82+.09*(1-v)),.62-.58*v,1.26+.67*v]); n=900; U=rn.uniform(-1,1,n); Vv=rn.uniform(0,1,n); PIV=[(-.55,-.02),(.18,-.02)]
swept=np.zeros(n,bool)
for a,b in PIV: d=np.hypot((U-a)*.86,(Vv-b)*.885); an=np.degrees(np.arctan2((Vv-b)*.885,(U-a)*.86)); swept|=(d<.62)&(d>.12)&(an>8)&(an<128)
sm=bpy.data.meshes.new('stuck'); sm.from_pydata([tuple(wsp(u,v)+np.array([0,.012,.01])) for u,v in zip(U,Vv)],[],[]); rr=np.where(swept,.0010+.0016*rn.random(n)**3,.0022+.0060*rn.random(n)**2); rr[swept&(rn.random(n)<.80)]=0; sm.attributes.new('r','FLOAT','POINT').data.foreach_set('value',rr.astype('f')); inst(link('stuck',sm,None),SNOW,1)
WP=[]
for a,b in PIV: e=bpy.data.objects.new('wp',None); sc.collection.objects.link(e); o=box('wiper',.02,.60,-.005,.005,-.006,.006,blk,.002); o2=box('blade',.12,.62,-.004,.012,.006,.016,blk,.001); o.parent=e; o2.parent=e; WP.append((e,a,b))
light('POINT',(-.44,.05,1.22),(.95,.78,.5),.35,.04); light('POINT',(0,.04,.98),(.3,.65,1.),.35,.05)
new=[o for o in bpy.data.objects if o not in old]
# the hat: ribbed knit, a bit soft and worn, bobble on top, hung by a loop of yarn
wool=bpy.data.materials.new('ywool'); N,b=pr(wool); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.3; tc=N.nodes.new('ShaderNodeTexCoord'); nn=N.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=16; nn.inputs['Detail'].default_value=5; N.links.new(tc.outputs['Object'],nn.inputs['Vector']); cr=N.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=(.56,.27,.012,1); e[1].position=.68; e[1].color=(.86,.52,.045,1); N.links.new(nn.outputs[0],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color'])
HAT=bpy.data.objects.new('hang',None); sc.collection.objects.link(HAT); nu,nv=420,150; vs=[]; rib=30; HH=.150
for j in range(nv):
    k=j/(nv-1)   # 0 rim, 1 crown
    prof=.083*(1-max(0,(k-.45)/.55)**2.3)**.5 if k<.9999 else .0; prof=max(prof,.004)*(1+.04*math.sin(k*5)); cuff=1/(1+math.exp((k-.27)*80))
    for i in range(nu):
        a=i/nu*2*math.pi; rb=abs(math.sin(a*rib/2))**.65; st_=math.sin(j*1.45+math.sin(a*rib)*.8); fold=.010*math.sin(a*3+k*4)*(k<.9)+.006*noise.noise(V((math.cos(a)*1.6,math.sin(a)*1.6,k*3))); r=prof+.0045*rb*(1-k**4)+cuff*.0085-.0035*math.exp(-((k-.27)*35)**2)+.0011*st_*(1-k**5)+fold*(.4+.6*min(1,prof/.08)); vs.append((r*math.cos(a)*1.02,r*math.sin(a)*.62,-.055-HH+HH*k+.005*math.sin(a*2+1)*(1-k)))
hat=mesh('yhat',vs,[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)],wool,True); q=hat.modifiers.new('s','SOLIDIFY'); q.thickness=.004; q.offset=-1
def fur(name,pos,nor,cnt,ln,rad,c0,c1,seed,spread=.5):
    r=np.random.default_rng(seed); i=r.integers(0,len(pos),cnt); g=nor[i]+r.normal(0,spread,(cnt,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); l=(ln*r.uniform(.5,1.2,cnt))[:,None]; b0=pos[i]+r.normal(0,.0008,(cnt,3)); Q=np.stack([b0,b0+g*l*.5+r.normal(0,.12,(cnt,3))*l,b0+g*l+r.normal(0,.2,(cnt,3))*l],1); h=bpy.data.hair_curves.new(name); h.add_curves([3]*cnt); h.attributes['position'].data.foreach_set('vector',Q.astype('f').ravel()); (h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.tile([rad,rad*.9,rad*.4],cnt).astype('f')); m=bpy.data.materials.new(name); N,b=pr(m); b.inputs['Roughness'].default_value=.8; hi=N.nodes.new('ShaderNodeHairInfo'); cr=N.nodes.new('ShaderNodeValToRGB'); N.links.new(hi.outputs['Random'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); cr.color_ramp.elements[0].color=(*c0,1); cr.color_ramp.elements[1].color=(*c1,1); h.materials.append(m); o=bpy.data.objects.new(name,h); sc.collection.objects.link(o); return o
hv=np.array(vs); hn=hv*np.array([1,1.6,0]); hn[:,2]=.2*(hv[:,2]>-.10); hn/=np.linalg.norm(hn,axis=1,keepdims=True)+1e-9; F1_=fur('hfuzz',hv,hn,26000,.0065,.00007,(.62,.33,.03),(.95,.66,.16),1)
sph=rn.normal(0,1,(4000,3)); sph/=np.linalg.norm(sph,axis=1,keepdims=True); pc=np.array([0,0,-.036]); F2_=fur('bobble',pc+sph*.010,sph,9000,.024,.00042,(.60,.30,.02),(.92,.60,.10),2,.18)
cu=bpy.data.curves.new('loop','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0016; sp_=cu.splines.new('POLY'); pts=[(0,0,-.036),(-.007,0,-.015),(-.010,.004,.006),(0,.010,.018),(.010,.004,.006),(.007,0,-.015),(0,0,-.036)]; sp_.points.add(len(pts)-1); [setattr(p,'co',(*c,1)) for p,c in zip(sp_.points,pts)]; loop=bpy.data.objects.new('loop',cu); sc.collection.objects.link(loop); cu.materials.append(wool)
for o in(hat,F1_,F2_,loop): o.parent=HAT
for o in new+[HAT]:
    if o.parent is None: o.parent=CAB
hl=[light('SPOT',(s_*.75,3.2,.95),(1.,.89,.70),2600,.1,(s_*.9,16,.1),58) for s_ in(-1,1)]; [setattr(o,'parent',CAB) for o in hl]
am=light('POINT',(0,.6,2.35),(1.,.42,.06),0,.14); am.parent=CAB
k1=light('AREA',(.55,-.35,1.80),(1.,.80,.58),1.5,.25,(0,-.02,1.62)); k2=light('AREA',(-.45,.45,1.80),(.45,.65,1.),2.2,.35,(0,-.02,1.62)); [setattr(o,'parent',CAB) for o in(k1,k2)]
sky(.34); fl=Flakes(9000,((-7,0,0),(7,46,7)),(.006,.014))
cam=camera(50,1.6); cam.parent=CAB; settings(W_,H_,sp,.45); sc.cycles.max_bounces=6
def pose(f,t):
    Y=2.0+3.9*t; bump=.004*math.sin(t*17)+.003*math.sin(t*29+1); CAB.location=(1.35,Y,bump+.0); CAB.rotation_euler=(R(.10*math.sin(t*6)),R(.18*math.sin(t*4.3)),0)
    sw=13*math.exp(-t*.22)*math.sin(2*math.pi*t/1.02+.5); HAT.location=(.0,-.034,1.742); HAT.rotation_euler=(R(4.5*math.sin(2*math.pi*t/.93+1.2)),R(sw),R(14*math.sin(t*1.7+.6)))
    ph=(t/1.55)%1; an=8+118*(.5-.5*math.cos(2*math.pi*min(1,ph/.80)))
    for e,a,b in WP:
        o=V(wsp(a,b))+V((0,.018,.012)); x=V(wsp(a+math.cos(R(an))*.5,b+math.sin(R(an))*.5))-V(wsp(a,b)); x.normalize(); nrm=V((0,-.67,-.58)).normalized(); y=nrm.cross(x).normalized(); e.matrix_basis=Matrix.Translation(o)@Matrix((x,-nrm,y)).transposed().to_4x4()
    fl_=max(0,math.cos(t*2*math.pi*1.7))**3; am.data.energy=55*fl_
    # falling snow comes at the glass
    fl.at(t+4); c=np.empty(len(fl.r)*3,'f'); fl.me.vertices.foreach_get('co',c); c=c.reshape(-1,3); r=np.where((c[:,1]>Y+1.6),fl.r,0); fl.me.attributes['r'].data.foreach_set('value',r.astype('f')); fl.me.update()
    k=float(smooth(-1,4,t)); p=V((.16-.05*k,-.78+.10*k,1.63)); a=V((0,-.03,1.635)); cam.location=p; cam.rotation_euler=(a-p).to_track_quat('-Z','Y').to_euler(); cam.data.dof.focus_distance=(V((0,-.075,1.65))-p).length
run(out,F0,F1,STEP,pose)
