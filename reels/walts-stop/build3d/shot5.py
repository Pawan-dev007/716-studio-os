# close.py out.png w h samples [frame] : episode 1, last shot. Walt's face before dawn, snow falling
import bpy,sys,math,random,numpy as np; from mathutils import Vector as V,Matrix,noise; from mathutils.bvhtree import BVHTree
out,Wd,Hg,sp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); F0,F1=int(sys.argv[5]),int(sys.argv[6]); STEP=int(sys.argv[7]) if len(sys.argv)>7 else 1; fr=0
D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; P='/tmp/claude-0/s/371896340450/scratchpad/assets/ph/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.wm.ply_import(filepath=D+'walt-head.ply'); o=bpy.context.object; me=o.data; me.transform(Matrix.Rotation(math.pi/2,4,'X')); me.shade_smooth(); d=np.load(D+'walt-head-c.npz'); n=len(me.vertices); co=np.empty(n*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,'f'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); X,F,H=np.abs(co[:,0]),-co[:,1],co[:,2]
rimz=lambda f:.475+(f+.60)*.20   # hat edge: higher over the brow than at the back
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); S=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
li=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',li); me.uv_layers.new(name='front').data.foreach_set('uv',np.stack([d['u'],d['v']],1)[li].astype('f').ravel())
me.attributes.new('fill','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[lin(d['c']),np.ones(n)].astype('f').ravel()); fl=lambda k,v:me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f'))
cloth=np.maximum(d['cloth'],(H<-.50)&(F>-.1)); fl('w',d['ok']); fl('cloth',cloth); fl('wet',S(1,.75,((X-.170)/.072)**2+((H-.375)/.034)**2)*(F>.1)); fl('cold',np.maximum(S(.16,.05,np.sqrt(X**2+(H-.24)**2))*(F>.3),S(.36,.42,X)*(H>-.1)*(H<.45)))
def nodes(m): m.use_nodes=True; return m.node_tree,m.node_tree.nodes['Principled BSDF']
m=bpy.data.materials.new('walt'); N,b=nodes(m); A=lambda k,s='Fac':(lambda a:(setattr(a,'attribute_name',k),a.outputs[s])[1])(N.nodes.new('ShaderNodeAttribute')); L=N.links.new
def mix(f,a,c,t='MIX'):
    x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=t
    for i,v in ((0,f),(6,a),(7,c)):
        if hasattr(v,'node'): L(v,x.inputs[i])
        else: x.inputs[i].default_value=v
    return x.outputs[2]
def math_(op,a,c=0.):
    x=N.nodes.new('ShaderNodeMath'); x.operation=op
    for i,v in ((0,a),(1,c)):
        if hasattr(v,'node'): L(v,x.inputs[i])
        else: x.inputs[i].default_value=v
    return x.outputs[0]
ex=(X-.170)/.074; ez=(H-.372)/.040; inF=(F>.1).astype('f'); fl('ex',ex); fl('ez',np.clip(ez,-6,6)); fl('eyein',inF*S(3.2,1.1,ex**2+ez**2)); fl('gz',inF*S(1.7,.35,ex**2+ez**2))
BL=N.nodes.new('ShaderNodeValue'); BL.name='blink'; GX=N.nodes.new('ShaderNodeValue'); GX.name='gaze'; uvn=N.nodes.new('ShaderNodeUVMap'); uvn.uv_map='front'; cx=N.nodes.new('ShaderNodeCombineXYZ'); L(math_('MULTIPLY',A('gz'),GX.outputs[0]),cx.inputs[0]); va=N.nodes.new('ShaderNodeVectorMath'); L(uvn.outputs[0],va.inputs[0]); L(cx.outputs[0],va.inputs[1])
arc=math_('SQRT',math_('MAXIMUM',math_('SUBTRACT',1.,math_('MULTIPLY',A('ex'),A('ex'))),0.)); edge=math_('SUBTRACT',arc,math_('MULTIPLY',math_('MULTIPLY',arc,1.80),BL.outputs[0])); dist=math_('SUBTRACT',A('ez'),edge)
def ramp(v,a,b_):
    x=N.nodes.new('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'; L(v,x.inputs[0]); x.inputs[1].default_value=a; x.inputs[2].default_value=b_; return x.outputs[0]
onn=ramp(BL.outputs[0],0.,.06); inside=ramp(A('eyein'),.35,.75); lid=math_('MULTIPLY',math_('MULTIPLY',ramp(dist,-.05,.05),inside),onn); lash=math_('MULTIPLY',math_('MULTIPLY',ramp(math_('ABSOLUTE',math_('ADD',dist,-.02)),.17,.04),inside),onn)
t=N.nodes.new('ShaderNodeTexImage'); L(va.outputs[0],t.inputs[0]); t.image=bpy.data.images.load(D+'walt-head.png'); c=mix(A('w'),A('fill','Color'),t.outputs[0]); c=mix(math_('MULTIPLY',A('cold'),.30),c,(1.,.55,.50,1),'MULTIPLY'); c=mix(lid,c,(.225,.105,.060,1)); c=mix(math_('MULTIPLY',lash,.8),c,(.02,.012,.010,1)); L(c,b.inputs['Base Color']); wetn=math_('MULTIPLY',A('wet'),math_('SUBTRACT',1.,lid))
tc=N.nodes.new('ShaderNodeTexCoord'); nt=N.nodes.new('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value=130; nt.inputs['Detail'].default_value=3; L(tc.outputs['Object'],nt.inputs['Vector']); bp=N.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; L(math_('ADD',math_('MULTIPLY',A('cloth'),.55),.10),bp.inputs['Strength']); L(nt.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
rough=math_('ADD',.55,math_('MULTIPLY',A('cloth'),.38)); L(math_('SUBTRACT',rough,math_('MULTIPLY',wetn,.47)),b.inputs['Roughness']); L(math_('MULTIPLY',math_('SUBTRACT',1.,A('cloth')),.16),b.inputs['Subsurface Weight']); b.inputs['Subsurface Scale'].default_value=.03; me.materials.append(m)
def solid(k,c,r=.6,**q):
    m=bpy.data.materials.new(k); N,b=nodes(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    for a,v in q.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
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
# hair curves
def fur(name,pos,nor,w,cnt,long,rad,c0,c1,down,seed,spread=.16,stand=.55):
    r=np.random.default_rng(seed); w=np.clip(w,0,1).astype('d'); i=r.choice(len(w),cnt,p=w/w.sum()); g=nor[i]*stand+np.asarray(down)*.75+r.normal(0,spread,(cnt,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); l=(long*r.uniform(.5,1.25,cnt)*(.4+.6*w[i]))[:,None]; b0=pos[i]+r.normal(0,.002,(cnt,3)); Q=np.stack([b0-nor[i]*.002,b0+g*l*.5+nor[i]*l*.1,b0+g*l],1); h=bpy.data.hair_curves.new(name); h.add_curves([3]*cnt); h.attributes['position'].data.foreach_set('vector',Q.astype('f').ravel()); (h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.tile([rad,rad*.8,rad*.15],cnt).astype('f'))
    m=bpy.data.materials.new(name); N,b=nodes(m); b.inputs['Roughness'].default_value=.5; hi=N.nodes.new('ShaderNodeHairInfo'); cr=N.nodes.new('ShaderNodeValToRGB'); N.links.new(hi.outputs['Random'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); cr.color_ramp.elements[0].color=(*c0,1); cr.color_ramp.elements[1].color=(*c1,1); h.materials.append(m); x=bpy.data.objects.new(name,h); sc.collection.objects.link(x)
under=H<rimz(F)+.02; fur('hair',co,no,d['hair']*under,70000,.020,.0011,(.045,.042,.04),(.42,.41,.40),(0,.25,-.55),1); lipz=.03
chin=S(.32,.18,X)*S(-.15,-.20,H)*S(-.40,-.33,H)*S(.1,.25,F); must=S(.17,.12,X)*S(.055,.075,H)*S(.15,.125,H)*(F>.3); fur('beard',co,no,np.maximum(d['beard'],np.maximum(chin,must*.0)),65000,.020,.0010,(.09,.085,.08),(.72,.70,.67),(0,-.05,-.85),2)
hv=np.array([tuple(v) for v in vs]); hn=np.empty(len(vs)*3,'f'); hm.vertices.foreach_get('normal',hn); hn=hn.reshape(-1,3); hn*=np.sign((hn*(hv-np.array(C))).sum(1,keepdims=True)); fur('fuzz',hv,hn,np.ones(len(vs)),60000,.022,.00035,(.03,.05,.12),(.09,.13,.26),(0,0,0),3,.9,.5)
# snow that has settled: many small clumps on whatever faces up, a few in the beard and brows
rs=np.random.default_rng(5); clump=[]
for k in range(3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); x=bpy.context.object
    for v in x.data.vertices: v.co*=1+.45*noise.noise(v.co*1.7+V((k*9,0,0)))
    x.data.shade_smooth(); x.data.materials.append(solid('snow%d'%k,(.86,.90,.96),.55,Subsurface_Weight=.4,Subsurface_Scale=.02)); clump.append(x)
def settle(pos,nor,w,cnt,r0,r1,sink=.3):
    w=np.clip(w,0,1).astype('d'); i=rs.choice(len(w),cnt,p=w/w.sum()); rr=r0+(r1-r0)*rs.random(cnt)**2.6
    for t in range(3):
        idx=np.arange(t,cnt,3); q=bpy.data.meshes.new('pts'); q.from_pydata([tuple(pos[i[j]]+nor[i[j]]*rr[j]*sink) for j in idx],[],[]); q.attributes.new('r','FLOAT','POINT').data.foreach_set('value',rr[idx].astype('f')); g=bpy.data.objects.new('settled',q); sc.collection.objects.link(g); G=bpy.data.node_groups.new('g','GeometryNodeTree'); G.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); G.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); I=G.nodes.new('NodeGroupInput'); O=G.nodes.new('NodeGroupOutput'); P_=G.nodes.new('GeometryNodeInstanceOnPoints'); OI=G.nodes.new('GeometryNodeObjectInfo'); OI.inputs['Object'].default_value=clump[t]; at=G.nodes.new('GeometryNodeInputNamedAttribute'); at.data_type='FLOAT'; at.inputs['Name'].default_value='r'; rv=G.nodes.new('FunctionNodeRandomValue'); rv.data_type='FLOAT_VECTOR'; rv.inputs[1].default_value=(6.28,6.28,6.28); K=G.links.new; K(I.outputs[0],P_.inputs['Points']); K(OI.outputs['Geometry'],P_.inputs['Instance']); K(at.outputs[0],P_.inputs['Scale']); K(rv.outputs[0],P_.inputs['Rotation']); K(P_.outputs[0],O.inputs[0]); mo=g.modifiers.new('g','NODES'); mo.node_group=G
patch=np.array([noise.noise(V(p*5.)) for p in co[::1]]) if 0 else np.sin(co[:,0]*17+3*np.sin(co[:,1]*9))*np.sin(co[:,1]*13+2*np.sin(co[:,0]*11)); up=S(.45,.85,no[:,2])
settle(co,no,cloth*up*S(-.5,.6,patch)*(H<-.25)*((X>.27)|(F<0)),26000,.002,.0085,.15); settle(hv,hn,S(.25,.8,hn[:,2])*S(-.6,.7,np.sin(hv[:,0]*13+2)*np.sin(hv[:,1]*15)+.3),17000,.002,.008,.15); brow=(X>.05)&(X<.30)&(H>.50)&(H<.60)&(F>.2); settle(co,no,np.maximum(d['beard'],chin)*.8+brow*1.2,190,.0014,.0036,.35)
for x in clump: x.location=(0,40,-40)
# falling snow: three layers that drop at their own speed
STAY=[x for x in sc.objects if x.type in('MESH','CURVES') and x not in clump]; FALL=[]
for t_,(ct,vz,vx) in enumerate(((1700,.060,.012),(1500,.078,-.006),(1100,.095,.018))):
    q=np.c_[rs.uniform(-4.5,4.5,ct*3),rs.uniform(-3.8,12,ct*3),rs.uniform(-2.6,13,ct*3)]; q=q[~((np.abs(q[:,0])<1.7)&(np.abs(q[:,1])<.95))]; q=q[~((q[:,1]<-1.6)&(np.hypot(q[:,0]*.8,0)<.20))]; before=set(sc.objects); settle(q,q*0,np.ones(len(q)),len(q),.005,.016,0); FALL.append(([x for x in sc.objects if x not in before],vz,vx))
# world, lamp and lens
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; WN=w.node_tree; e=WN.nodes.new('ShaderNodeTexEnvironment'); import glob; hd=sorted(glob.glob(P+'snowy_park_01*/*.hdr')+glob.glob(P+'snowy_park_01*.hdr')+glob.glob(P+'snowy_park_01*/*.exr')+glob.glob(P+'snowy_park_01*.exr')); print('HDRI',hd); e.image=bpy.data.images.load(hd[0]); hs=WN.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.75; mxw=WN.nodes.new('ShaderNodeMix'); mxw.data_type='RGBA'; mxw.blend_type='MULTIPLY'; mxw.inputs[0].default_value=1; mxw.inputs[7].default_value=(.40,.62,1.15,1); mp=WN.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,0); tc=WN.nodes.new('ShaderNodeTexCoord'); WN.links.new(tc.outputs['Generated'],mp.inputs[0]); WN.links.new(mp.outputs[0],e.inputs[0]); WN.links.new(e.outputs[0],hs.inputs['Color']); WN.links.new(hs.outputs[0],mxw.inputs[6]); WN.links.new(mxw.outputs[2],WN.nodes['Background'].inputs[0]); WN.nodes['Background'].inputs[1].default_value=.11
def area(loc,to,size,col,en):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.color=col; l.energy=en; x=bpy.data.objects.new('a',l); x.location=loc; x.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(x)
area((3.4,-1.7,2.9),(0,-.2,.2),1.0,(1.,.66,.36),250); area((-3.0,2.6,2.2),(0,0,.3),1.6,(.42,.64,1.),330); area((-2.8,-3.6,1.2),(0,0,.1),3.,(.46,.66,1.),105)
# the street behind him. one unit is about 23 cm, so his feet are at z -7.4
rb=random.Random(4); GZ=-7.4; T=lambda *p:V(p)
def mesh(k,v,f,m,bev=0):
    q=bpy.data.meshes.new(k); q.from_pydata([tuple(x) for x in v],[],f); q.materials.append(m); x=bpy.data.objects.new(k,q); sc.collection.objects.link(x); return x
def box(k,x0,x1,y0,y1,z0,z1,m): return mesh(k,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
snow=solid('groundsnow',(.80,.86,.95),.7); trim=solid('trim',(.55,.56,.58),.7); bark=solid('bark',(.03,.027,.025),.9)
def glow(k,col,s):
    m=bpy.data.materials.new(k); N,b=nodes(m); b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=s; b.inputs['Base Color'].default_value=(*col,1); return m
win=glow('window',(1.,.58,.22),3.2); lampm=glow('lamp',(1.,.55,.20),90.); porch=glow('porch',(1.,.60,.26),26.)
gv=[(x*6-90,y*6-10,GZ+1.0*noise.noise(V((x*.4,y*.4,0)))+(3.2*math.exp(-((y*6-10-34)/4)**2))) for y in range(40) for x in range(31)]; mesh('ground',gv,[(y*31+x,y*31+x+1,(y+1)*31+x+1,(y+1)*31+x) for y in range(39) for x in range(30)],snow).data.shade_smooth()
for hx,hy,wd,ht,cl in ((-31,78,20,24,(.10,.13,.17)),(-6,82,19,26,(.17,.10,.08)),(19,78,20,24,(.09,.13,.11)),(44,82,20,25,(.15,.14,.11))):
    m=solid('siding',cl,.85); z1=GZ+ht*.72; box('house',hx,hx+wd,hy,hy+30,GZ,z1,m); top=GZ+ht*1.12; mesh('gable',[(hx,hy,z1),(hx+wd,hy,z1),(hx+wd/2,hy,top)],[(0,1,2)],m); o_=1.3
    for sx in(-1,1):
        e0=(hx+wd/2+sx*(wd/2+o_),z1-1.4); mesh('roof',[(hx+wd/2,hy-1.5,top+.9),(e0[0],hy-1.5,e0[1]+.9),(e0[0],hy+30,e0[1]+.9),(hx+wd/2,hy+30,top+.9),(hx+wd/2,hy-1.5,top-.3),(e0[0],hy-1.5,e0[1]-.3)],[(0,1,2,3),(0,4,5,1)],snow)
    box('porchroof',hx-.5,hx+wd+.5,hy-6,hy,GZ+8.6,GZ+9.8,snow)
    for px in(0,.33,.66,1): box('post',hx+px*wd-.3,hx+px*wd+.3,hy-5.6,hy-5,GZ,GZ+8.6,trim)
    for wx,wz in ((.2,12.2),(.62,12.2),(.16,3.4),(.66,3.4)):
        lit=rb.random()<.45; box('trim',hx+wx*wd-.4,hx+wx*wd+4.0,hy-.35,hy-.05,GZ+wz-.4,GZ+wz+5.2,trim); box('win',hx+wx*wd,hx+wx*wd+3.6,hy-.5,hy-.3,GZ+wz,GZ+wz+4.8,win if lit else solid('dark',(.02,.03,.05),.2))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.42,location=(hx+wd*.48,hy-1,GZ+7.6)); bpy.context.object.data.materials.append(porch)
def branch(p,dr,l,r,dep):
    q=p+dr*l; a=dr.orthogonal().normalized(); b_=dr.cross(a); vv=[p+(a*math.cos(t*1.2566)+b_*math.sin(t*1.2566))*r for t in range(5)]+[q+(a*math.cos(t*1.2566)+b_*math.sin(t*1.2566))*r*.68 for t in range(5)]; i=len(TV); TV.extend(vv); TF.extend([(i+t,i+(t+1)%5,i+5+(t+1)%5,i+5+t) for t in range(5)])
    if dep: [branch(q,(dr+V((rb.uniform(-.75,.75),rb.uniform(-.75,.75),rb.uniform(-.1,.45)))).normalized(),l*rb.uniform(.62,.85),r*.66,dep-1) for _ in range(3 if dep>2 else 2)]
TV,TF=[],[]
for tx,ty in ((-13,60),(24,64),(3.5,96),(-26,56)): branch(V((tx,ty,GZ)),V((rb.uniform(-.05,.05),0,1)),9,.75,6)
mesh('trees',TV,TF,bark)
for lx,ly in ((9.5,52),(-19,66),(31,70)):
    box('pole',lx-.22,lx+.22,ly-.22,ly+.22,GZ,GZ+22,bark); box('arm',lx-4,lx,ly-.15,ly+.15,GZ+21.6,GZ+22,bark); bpy.ops.mesh.primitive_uv_sphere_add(radius=.62,location=(lx-4,ly,GZ+21.2)); bpy.context.object.data.materials.append(lampm); l=bpy.data.lights.new('sl','POINT'); l.energy=5200; l.color=(1.,.58,.24); l.shadow_soft_size=.6; x=bpy.data.objects.new('sl',l); x.location=(lx-4,ly-.9,GZ+20); sc.collection.objects.link(x)
cd=bpy.data.cameras.new('c'); cd.lens=88; cd.dof.use_dof=True; cd.dof.focus_distance=5.0; cd.dof.aperture_fstop=.75; k=bpy.data.objects.new('c',cd); a=math.radians(-17); push=5.75; k.location=(math.sin(a)*push*-1,-math.cos(a)*push,.22); aim=V((.0,-.15,.27)); k.rotation_euler=(aim-k.location).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(V((.12,-.42,.37))-k.location).length; sc.collection.objects.link(k); sc.camera=k
BODY=bpy.data.objects.new('body',None); BODY.location=(0,.12,-.75); sc.collection.objects.link(BODY); bpy.context.view_layer.update()
for x in STAY: x.parent=BODY; x.matrix_parent_inverse=BODY.matrix_world.inverted()
bl=bpy.data.lights.new('beacon','AREA'); bl.size=.9; bl.color=(1.,.42,.06); bo=bpy.data.objects.new('beacon',bl); sc.collection.objects.link(bo)
ease=lambda t:max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
def blink(f,at):
    d_=f-at; return ease(d_/3) if d_<3 else (1. if d_<4 else 1-ease((d_-4)/5))
def pose(f):
    s=f/24; breath=math.sin(s*2*math.pi/3.4); look=ease((f-8)/9)-ease((f-46)/10)
    BODY.rotation_euler=(math.radians(.55*breath+1.6*ease((f-44)/26)),math.radians(-.7*look),math.radians(3.4*look-1.2)); BODY.location.z=-.75+.004*breath
    N_=bpy.data.materials['walt'].node_tree.nodes; N_['blink'].outputs[0].default_value=max(blink(f,43) if f>=43 else 0,blink(f,84) if f>=84 else 0); N_['gaze'].outputs[0].default_value=.0085*(ease((f-4)/4)-ease((f-44)/4))*-1
    for xs,vz,vx in FALL:
        for x in xs: x.location=(vx*f+.05*math.sin(f*.06+vz*90),0,-vz*f)
    # the city plow goes by: its amber beacon sweeps his face, then fades down the street
    p_=(f-2)/30; vis=max(0,math.sin(math.pi*min(1,max(0,p_)))); flash=max(0,math.cos(f*2*math.pi/11))**2; bl.energy=430*vis*flash; bo.location=(4.2-6.0*p_,-3.4,1.0); bo.rotation_euler=(V((0,0,.2))-bo.location).to_track_quat('-Z','Y').to_euler()
    push=5.35-.45*ease(f/110)-.0012*f; k.location=(math.sin(a)*push*-1,-math.cos(a)*push,.22); k.rotation_euler=(aim-k.location).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(V((.10,-.44,.36))-k.location).length
sc.render.engine='CYCLES'; sc.cycles.samples=sp; sc.cycles.use_denoising=True; sc.render.resolution_x=Wd; sc.render.resolution_y=Hg; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=True
for f in range(F0,F1,STEP):
    pose(f); sc.cycles.seed=f; sc.render.filepath=out+'%04d.png'%f; bpy.ops.render.render(write_still=True)
