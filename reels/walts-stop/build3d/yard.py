# yard.py : Walt's street before dawn, in metres. the street is at y<0, his house at y=17, the driveway between
import bpy,math,random,sys,numpy as np; from mathutils import Vector as V,Matrix,noise; D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; PH='/tmp/claude-0/s/371896340450/scratchpad/assets/ph/'; R=math.radians
smooth=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(t,float)-a)/(b-a),0,1)); sc=bpy.context.scene; rb=random.Random(4)
def pr(m): m.use_nodes=True; return m.node_tree,m.node_tree.nodes['Principled BSDF']
def solid(k,c,r=.6,**q):
    m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); N,b=pr(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    for a,v in q.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def glow(k,col,s): return solid(k,col,.5,Emission_Color=(*col,1),Emission_Strength=s)
def tex(k,name,scale,tint=(1,1,1),bump=.4,rough=None,axis=None):
    m=bpy.data.materials.new(k); N,b=pr(m); L=N.links.new; tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(tc.outputs['Object'],mp.inputs[0])
    if axis: mp.inputs['Rotation'].default_value=axis
    def im(f,cs):
        t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(PH+name+'/'+f,check_existing=True); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.2; L(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); L(im('Diffuse.jpg','sRGB'),x.inputs[6]); L(x.outputs[2],b.inputs['Base Color']); L(im('Rough.jpg','Non-Color'),b.inputs['Roughness']); bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.02; L(im('Displacement.jpg','Non-Color'),bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
def snowmat():
    m=bpy.data.materials.new('snow'); N,b=pr(m); L=N.links.new; b.inputs['Base Color'].default_value=(.82,.87,.95,1); b.inputs['Roughness'].default_value=.62; b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Scale'].default_value=.03; tc=N.nodes.new('ShaderNodeTexCoord'); hs=[]
    for sc_,st in((28,.55),(150,.35)):
        n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=4; L(tc.outputs['Object'],n.inputs['Vector']); u=N.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=.6/sc_; L(n.outputs[0],u.inputs['Height'])
        if hs: L(hs[-1].outputs[0],u.inputs['Normal'])
        hs.append(u)
    L(hs[-1].outputs[0],b.inputs['Normal']); return m
def link(k,me,m,**q):
    o=bpy.data.objects.new(k,me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    for a,v in q.items(): setattr(o,a,v)
    return o
def mesh(k,v,f,m,sm=False): q=bpy.data.meshes.new(k); q.from_pydata([tuple(map(float,x)) for x in v],[],f); sm and q.shade_smooth(); return link(k,q,m)
def box(k,x0,x1,y0,y1,z0,z1,m,bev=.012):
    o=mesh(k,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=2
    return o
def fbm(x,y,s,o=4): return sum(noise.noise(V((x*s*2**i,y*s*2**i,i*7.3)))/2**i for i in range(o))
def lump(k,x0,x1,y0,y1,z,h,m,n=14):
    # snow lying on something flat: thick in the middle, rounded at the rim
    vs=[]; ny=max(4,int(n*(y1-y0)/(x1-x0))) if x1>x0 else n; nx=n
    for j in range(ny+1):
        for i in range(nx+1):
            u,w=i/nx,j/ny; e=min(u,1-u)*(x1-x0); g=min(w,1-w)*(y1-y0); r=min(1,min(e,g)/(h*.9)); X_,Y_=x0+u*(x1-x0),y0+w*(y1-y0); vs.append((X_,Y_,z+h*math.sqrt(max(0,1-(1-r)**2))*(1+.25*fbm(X_,Y_,1.3,2))))
    return mesh(k,vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],m,True)
def light(kind,loc,col,en,size=.2,to=None,spot=None):
    l=bpy.data.lights.new('l',kind); l.color=col; l.energy=en
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if spot: l.spot_size=R(spot); l.spot_blend=.6
    o=bpy.data.objects.new('l',l); o.location=loc; sc.collection.objects.link(o)
    if to is not None: o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def house(x0,y0,w,tint,lit,porch=True,seed=0,dep=9):
    r=random.Random(seed); S_=SNOW; sid=tex('siding%d'%seed,'weathered_plank_siding',.42,tint,.5); tr=solid('trim',(.62,.62,.60),.6); dk=solid('darkglass',(.015,.022,.035),.08); wn=[glow('win_a',(1.,.56,.22),2.6),glow('win_b',(1.,.64,.32),1.6)]; H=5.2; x1=x0+w; cx=(x0+x1)/2; top=H+w*.52
    box('walls',x0,x1,y0,y0+dep,0,H,sid,0); mesh('gable',[(x0,y0,H),(x1,y0,H),(cx,y0,top)],[(0,1,2)],sid)
    for s in(-1,1):
        e=(cx+s*(w/2+.45),H-.42); n_=16; vs=[]
        for j in range(9):
            for i in range(n_+1): u=i/n_; px=cx+(e[0]-cx)*u; pz=top+(e[1]-top)*u; py=y0-.45+(dep+.8)*j/8; edge=min(1,min(u*8+.6,(1-u)*7+.12))*min(1,j*2+.25); vs.append((px,py,pz+.10+.22*edge*(1+.3*fbm(px,py,.8,2))))
        mesh('roofsnow',vs,[(j*(n_+1)+i,j*(n_+1)+i+1,(j+1)*(n_+1)+i+1,(j+1)*(n_+1)+i) for j in range(8) for i in range(n_)],S_,True)
        mesh('barge',[(cx,y0-.45,top+.10),(e[0],y0-.45,e[1]+.10),(e[0],y0-.45,e[1]-.12),(cx,y0-.45,top-.12)],[(0,1,2,3)],tr); mesh('soffit',[(cx,y0-.45,top-.06),(e[0],y0-.45,e[1]-.06),(e[0],y0+.0,e[1]-.06),(cx,y0+.0,top-.06)],[(0,1,2,3)],tr)
        for k in range(9):
            u=.12+.85*r.random(); l_=.10+.28*r.random()**2; px,pz=cx+(e[0]-cx)*u,top+(e[1]-top)*u-.10; bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.004,radius2=.022,depth=l_,location=(px,y0-.44,pz-l_/2)); bpy.context.object.data.materials.append(solid('ice',(.75,.85,.95),.08,Transmission_Weight=.7))
    def win(wx,wz,ww,wh,on):
        box('casing',wx-.10,wx+ww+.10,y0-.07,y0+.02,wz-.10,wz+wh+.12,tr); box('glass',wx,wx+ww,y0-.085,y0-.06,wz,wz+wh,wn[r.random()<.4] if on else dk,0); box('rail',wx,wx+ww,y0-.10,y0-.06,wz+wh/2-.025,wz+wh/2+.025,tr,0); box('mull',wx+ww/2-.018,wx+ww/2+.018,y0-.10,y0-.06,wz,wz+wh,tr,0); lump('sill',wx-.12,wx+ww+.12,y0-.20,y0-.04,wz-.09,.07,S_,8); box('sillw',wx-.13,wx+ww+.13,y0-.20,y0,wz-.15,wz-.09,tr)
    win(x0+w*.17,3.45,.85,1.35,'a' in lit); win(x0+w*.62,3.45,.85,1.35,'b' in lit); win(x0+w*.10,1.35,1.5,1.35,'c' in lit)
    dx=x0+w*.63; box('doorframe',dx-.12,dx+1.12,y0-.06,y0+.02,.55,2.80,tr); box('door',dx,dx+1.0,y0-.09,y0-.04,.6,2.66,solid('door%d'%seed,(.10,.022,.018) if seed==1 else (.05,.08,.12),.4)); box('doorwin',dx+.2,dx+.8,y0-.10,y0-.085,1.75,2.45,wn[0] if 'd' in lit else dk,0)
    if porch:
        py=y0-2.1; box('deck',x0-.05,x1+.05,py,y0,.42,.60,solid('deck',(.14,.13,.13),.7)); lump('decksnow',x0,dx-.5,py-.02,y0-1.1,.60,.10,S_); box('skirt',x0,x1,py+.05,py+.10,0,.42,tr); box('beam',x0-.12,x1+.12,py-.02,py+.20,2.98,3.18,tr); mesh('porchroof',[(x0-.3,py-.28,3.16),(x1+.3,py-.28,3.16),(x1+.3,y0,3.42),(x0-.3,y0,3.42)],[(0,1,2,3)],tr); mesh('ceil',[(x0-.1,py,2.97),(x1+.1,py,2.97),(x1+.1,y0,2.97),(x0-.1,y0,2.97)],[(0,1,2,3)],tr); n_=26; vs=[(x0-.34+(w+.68)*i/n_,py-.32+2.4*j/6,3.17+.27*j/6+.20*min(1,(min(i,n_-i)*.7+.15))*min(1,j*1.2+.12)*(1+.3*fbm(i*.4,j*.5+seed,.9,2))) for j in range(7) for i in range(n_+1)]; mesh('psnow',vs,[(j*(n_+1)+i,j*(n_+1)+i+1,(j+1)*(n_+1)+i+1,(j+1)*(n_+1)+i) for j in range(6) for i in range(n_)],S_,True)
        for u in(0,.31,.60,1): px=x0+.1+(w-.2)*u; box('post',px-.07,px+.07,py+.02,py+.16,.6,2.98,tr); box('cap',px-.10,px+.10,py-.01,py+.19,2.86,2.98,tr)
        for a,b in((.0,.31),(.31,.60)):
            xa,xb=x0+.1+(w-.2)*a+.07,x0+.1+(w-.2)*b-.07; box('rail',xa,xb,py+.05,py+.13,1.42,1.50,tr); lump('railsnow',xa,xb,py+.03,py+.15,1.50,.06,S_,12)
            for i in range(int((xb-xa)/.13)): q=xa+.065+i*.13; box('bal',q-.018,q+.018,py+.07,py+.11,.62,1.42,tr,0)
        for i in range(3): box('step',dx-.25,dx+1.25,py-.28*(i+1),py-.28*i,0,.44-.14*(i+0),solid('conc',(.30,.30,.31),.85)); 
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.10,location=(dx+.5,y0-.9,2.80)); bpy.context.object.data.materials.append(glow('porchbulb',(1.,.60,.26),30 if 'p' in lit else .02)); 
        if 'p' in lit: light('POINT',(dx+.5,y0-.9,2.62),(1.,.62,.30),95,.10)
def tree(x,y,h=7,seed=0,r0=.17):
    r=random.Random(seed); TV,TF,SV,SF=[],[],[],[]
    def br(p,d,l,rad,dep):
        q=p+d*l; a=d.orthogonal().normalized(); b=d.cross(a); n=6
        for P_,r_ in((p,rad),(q,rad*.7)): TV.extend(P_+(a*math.cos(t*2*math.pi/n)+b*math.sin(t*2*math.pi/n))*r_ for t in range(n))
        i=len(TV)-2*n; TF.extend((i+t,i+(t+1)%n,i+n+(t+1)%n,i+n+t) for t in range(n))
        if d.z<.85 and rad>.008: # snow along the top of the branch
            u=V((0,0,1)); w_=d.cross(u).normalized(); j=len(SV); k=rad*.9; SV.extend([p+w_*k+u*rad*.6,p+u*(rad*1.0+.028),p-w_*k+u*rad*.6,q+w_*k*.7+u*rad*.45,q+u*(rad*.7+.022),q-w_*k*.7+u*rad*.45]); SF.extend([(j,j+1,j+4,j+3),(j+1,j+2,j+5,j+4)])
        if dep: [br(q,(d+V((r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(-.12,.4)))).normalized(),l*r.uniform(.62,.86),rad*.64,dep-1) for _ in range(3 if dep>3 else 2)]
    br(V((x,y,-.1)),V((r.uniform(-.05,.05),r.uniform(-.05,.05),1)),h*.27,r0,7); mesh('tree',TV,TF,solid('bark',(.035,.030,.027),.9),True); mesh('treesnow',SV,SF,SNOW,True)
def lamp(x,y,side=1,power=420):
    m=solid('pole',(.05,.055,.06),.5,Metallic=.6); bpy.ops.mesh.primitive_cylinder_add(radius=.065,depth=6.2,location=(x,y,3.1)); bpy.context.object.data.materials.append(m); box('arm',min(x,x+side*1.4),max(x,x+side*1.4),y-.035,y+.035,6.08,6.16,m); box('hood',x+side*1.4-.28,x+side*1.4+.28,y-.12,y+.12,6.02,6.14,m); lump('hoodsnow',x+side*1.4-.28,x+side*1.4+.28,y-.12,y+.12,6.14,.09,SNOW,8); box('bulb',x+side*1.4-.22,x+side*1.4+.22,y-.09,y+.09,5.98,6.02,glow('lampglow',(1.,.58,.24),40),0); return light('SPOT',(x+side*1.4,y,5.95),(1.,.62,.30),power*4,.16,(x+side*1.4,y-.01,0),150)
# the ground is one height field so it can be dug
DX0,DX1=-1.55,1.55   # driveway
class Ground:
    def __init__(s,x0=-9,x1=9,y0=-7,y1=17,st=.06,fine=None):
        s.xs=np.arange(x0,x1+.001,st*2.2); s.ys=np.arange(y0,y1+.001,st*2.2)
        if fine: a,b,c,d=fine; s.xs=np.unique(np.r_[s.xs[(s.xs<a)|(s.xs>b)],np.arange(a,b,st*.42)].round(4)); s.ys=np.unique(np.r_[s.ys[(s.ys<c)|(s.ys>d)],np.arange(c,d,st*.42)].round(4))
        s.X,s.Y=np.meshgrid(s.xs,s.ys); nx,ny=len(s.xs),len(s.ys); x,y=s.X.ravel(),s.Y.ravel(); s.n1=np.array([fbm(a,b,.35,3) for a,b in zip(x,y)]).reshape(s.X.shape); s.n2=np.array([fbm(a,b,2.6,3) for a,b in zip(x,y)]).reshape(s.X.shape); s.n3=np.array([fbm(a+9,b,9.,2) for a,b in zip(x,y)]).reshape(s.X.shape)
        me=bpy.data.meshes.new('ground'); i=np.arange(nx*ny).reshape(ny,nx); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me.from_pydata(np.c_[x,y,0*x].tolist(),[],f.tolist()); me.shade_smooth(); s.o=link('ground',me,s.mat()); s.wet=me.attributes.new('bare','FLOAT','POINT'); print('ground',len(x))
    def mat(s):
        m=SNOW.copy(); m.name='groundmat'; N=m.node_tree; b=N.nodes['Principled BSDF']; L=N.links.new; a=N.nodes.new('ShaderNodeAttribute'); a.attribute_name='bare'; tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.5,)*3; L(tc.outputs['Object'],mp.inputs[0]); t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(PH+'asphalt_snow/Diffuse.jpg'); L(mp.outputs[0],t.inputs[0]); d=N.nodes.new('ShaderNodeMix'); d.data_type='RGBA'; d.blend_type='MULTIPLY'; d.inputs[0].default_value=1; d.inputs[7].default_value=(.55,.60,.70,1); L(t.outputs[0],d.inputs[6]); x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; L(a.outputs['Fac'],x.inputs[0]); x.inputs[6].default_value=(.82,.87,.95,1); L(d.outputs[2],x.inputs[7]); L(x.outputs[2],b.inputs['Base Color']); return m
    def base(s,depth=.27,street=.10):
        X,Y_=s.X,s.Y; h=depth*(1+.30*s.n1+.16*s.n2+.03*s.n3)+.10*np.clip(s.n1,0,1); road=smooth(-1.0,-1.6,Y_); h=h*(1-road)+road*(street+.02*s.n2); h+=.30*np.exp(-((Y_+1.35)/.42)**2)*(1+.5*s.n2)*(1-smooth(1.9,1.5,np.abs(X))*.75); return h
    def set(s,h,bare): me=s.o.data; me.vertices.foreach_set('co',np.stack([s.X.ravel(),s.Y.ravel(),h.ravel()],1).astype('f').ravel()); s.wet.data.foreach_set('value',bare.ravel().astype('f')); me.update()
def shovel():
    # origin at the top grip, shaft runs down +Y, the scoop opens towards +Z
    m=solid('wood',(.28,.15,.06),.55); g=solid('gripblk',(.02,.02,.022),.5); bl=solid('scoop',(.03,.10,.26),.38,Coat_Weight=.3); bpy.ops.mesh.primitive_cylinder_add(radius=.0165,depth=1.0,location=(0,.55,0),rotation=(math.pi/2,0,0)); a=bpy.context.object; a.data.materials.append(m); P=[a]
    for u in(-1,1): bpy.ops.mesh.primitive_cylinder_add(radius=.012,depth=.115,location=(u*.036,.045,0),rotation=(math.pi/2,0,u*.62)); q=bpy.context.object; q.data.materials.append(g); P.append(q)
    bpy.ops.mesh.primitive_cylinder_add(radius=.0165,depth=.145,location=(0,0,0),rotation=(0,math.pi/2,0)); q=bpy.context.object; q.data.materials.append(g); P.append(q)
    nx,ny=14,10; vs=[]
    for j in range(ny+1):
        for i in range(nx+1): u=i/nx*2-1; w=j/ny; vs.append((u*.235*(1-.08*(1-w)),1.02+w*.36,.012+.055*abs(u)**3+.075*(1-w)**2.5-.02*w))
    q=mesh('blade',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],bl,True); t=q.modifiers.new('s','SOLIDIFY'); t.thickness=.006; P.append(q); bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.024,radius2=.034,depth=.20,location=(0,1.06,.030),rotation=(-math.pi/2-.42*-1,0,0)); nk=bpy.context.object; nk.scale=(1,.75,1); nk.data.materials.append(bl); nk.data.shade_smooth(); P.append(nk); E=bpy.data.objects.new('shovel',None); sc.collection.objects.link(E)
    for q in P: q.parent=E
    load=mesh('load',[((i/16*2-1)*.21,1.05+j/12*.30,.03+.115*max(0,(1-abs(i/16*2-1)**2.6)*(1-abs(j/12*2-1)**2.6))**.6*(1+.55*noise.noise(V((i*.45,j*.45,3))))) for j in range(13) for i in range(17)],[(j*17+i,j*17+i+1,(j+1)*17+i+1,(j+1)*17+i) for j in range(12) for i in range(16)],SNOW,True); load.parent=E; return E,load
def sky(strength=.05,col=(.10,.19,.42)):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree; L=N.links.new; tc=N.nodes.new('ShaderNodeTexCoord'); s=N.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],s.inputs[0]); r=N.nodes.new('ShaderNodeValToRGB'); L(s.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.20,.25,.40,1); e[1].position=.55; e[1].color=(.018,.045,.13,1); L(r.outputs[0],N.nodes['Background'].inputs[0]); N.nodes['Background'].inputs[1].default_value=strength
class Flakes:
    def __init__(s,n,box_,r=(.004,.010),seed=1,clear=None):
        s.rs=np.random.default_rng(seed); s.b=np.array(box_,float); s.p=s.rs.random((n,3)); s.r=s.rs.uniform(*r,n); s.v=s.rs.uniform(.8,1.35,n); s.ph=s.rs.random(n)*6.28; s.clear=clear; me=bpy.data.meshes.new('flakes'); me.from_pydata([(0,0,0)]*n,[],[]); s.me=me; me.attributes.new('r','FLOAT','POINT').data.foreach_set('value',s.r.astype('f')); s.o=link('flakes',me,None); inst(s.o,solid('flake',(.9,.93,1.),.6,Emission_Color=(.6,.7,1.,1),Emission_Strength=.05))
    def at(s,t):
        a,b=s.b[0],s.b[1]; q=s.p*(b-a); q[:,2]=(q[:,2]-t*1.15*s.v)%(b-a)[2]; q[:,0]=(q[:,0]+t*.28*s.v+.05*np.sin(t*1.7+s.ph))%(b-a)[0]; q=q+a; r=s.r.copy()
        if s.clear is not None: c,d=s.clear; r[np.linalg.norm(q-np.array(c),axis=1)<d]=0
        s.me.vertices.foreach_set('co',q.astype('f').ravel()); s.me.attributes['r'].data.foreach_set('value',r.astype('f')); s.me.update()
def inst(o,m,sub=1,rough=2.2):
    G=bpy.data.node_groups.new('g','GeometryNodeTree'); G.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); G.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); n=G.nodes.new; I,O=n('NodeGroupInput'),n('NodeGroupOutput'); P=n('GeometryNodeInstanceOnPoints'); S=n('GeometryNodeMeshIcoSphere'); S.inputs['Subdivisions'].default_value=sub+1; M=n('GeometryNodeSetMaterial'); M.inputs['Material'].default_value=m; a=n('GeometryNodeInputNamedAttribute'); a.data_type='FLOAT'; a.inputs['Name'].default_value='r'; K=G.links.new; K(I.outputs[0],P.inputs['Points']); J=n('GeometryNodeSetPosition'); nz=n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.4; sb=n('ShaderNodeVectorMath'); sb.operation='SUBTRACT'; sb.inputs[1].default_value=(.5,.5,.5); sl=n('ShaderNodeVectorMath'); sl.operation='SCALE'; sl.inputs['Scale'].default_value=rough; K(nz.outputs['Color'],sb.inputs[0]); K(sb.outputs[0],sl.inputs[0]); K(sl.outputs[0],J.inputs['Offset']); K(S.outputs[0],J.inputs['Geometry']); rv=n('FunctionNodeRandomValue'); rv.data_type='FLOAT_VECTOR'; rv.inputs[1].default_value=(6.28,6.28,6.28); K(rv.outputs[0],P.inputs['Rotation']); K(J.outputs[0],M.inputs['Geometry']); K(M.outputs[0],P.inputs['Instance']); K(a.outputs[0],P.inputs['Scale']); K(P.outputs[0],O.inputs[0]); o.modifiers.new('g','NODES').node_group=G
SNOW=snowmat()

def settle(m,lo,hi,amt,scale=70):
    N=m.node_tree; L=N.links.new; b=N.nodes['Principled BSDF']; g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],s.inputs[0]); tc=N.nodes.new('ShaderNodeTexCoord'); n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=5; n.inputs['Roughness'].default_value=.7; L(tc.outputs['Object'],n.inputs['Vector'])
    r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; L(s.outputs[2],r.inputs[0]); q=N.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=amt; q.inputs[2].default_value=-.62; L(r.outputs[0],q.inputs[0]); q2=N.nodes.new('ShaderNodeMath'); L(q.outputs[0],q2.inputs[0]); L(n.outputs[0],q2.inputs[1]); k=N.nodes.new('ShaderNodeMapRange'); k.inputs[1].default_value=0; k.inputs[2].default_value=.06; L(q2.outputs[0],k.inputs[0])
    x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; L(k.outputs[0],x.inputs[0]); i=b.inputs['Base Color']
    if i.links: L(i.links[0].from_socket,x.inputs[6])
    else: x.inputs[6].default_value=i.default_value
    x.inputs[7].default_value=(.84,.88,.95,1); L(x.outputs[2],i); return q.inputs[1]
