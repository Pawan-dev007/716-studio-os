# young.py : Walt about 25 years ago. dark beard and hair, driver's cap, navy uniform jacket, light blue shirt, bare hands. from young import *; W=young(); cap comes with it
from ep2 import *
def grain(k,c,sc_,st,rough=.7,sheen=0,stretch=(1,1,1)):
    m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); N,b=pr(m); L=N.links.new; b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(tc.outputs['Object'],mp.inputs[0]); n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=6; L(mp.outputs[0],n.inputs['Vector']); u=N.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=.4/sc_; L(n.outputs[0],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal']); x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; L(n.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*[v*.75 for v in c],1); x.inputs[7].default_value=(*[v*1.25 for v in c],1); L(x.outputs[2],b.inputs['Base Color']); return m
def make_cap():
    # the same cap that hangs in his kitchen in episode 1
    cap=bpy.data.objects.new('Cap',None); sc.collection.objects.link(cap); navy=grain('navy',(.016,.022,.045),520,.55,.85,.35); band=grain('band',(.010,.012,.020),700,.6,.8,.2,(1,1,.25)); pat=solid('patent',(.006,.006,.007),.10,Coat_Weight=1.); silver=solid('silver',(.62,.62,.60),.24,Metallic=1.)
    def rng(prof,m,n=96):
        vs=[]
        for rx,ry,z,pk,pt in prof:
            for i in range(n): a=i*2*math.pi/n; e=1+pt*abs(math.cos(4*a))**3*.05; fr=max(0,-math.sin(a)); vs.append((rx*math.cos(a)*e,ry*math.sin(a)*e,z+pk*fr**1.5+.0016*pt*math.sin(a*7+1)))
        k=len(prof); o=mesh('capm',vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,True); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1; o.parent=cap; return o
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
    bd=[(0,.024),(.010,.019),(.020,.020),(.021,.002),(.014,-.014),(0,-.023),(-.014,-.014),(-.021,.002),(-.020,.020),(-.010,.019)]
    bm_=mesh('badge',[(x,-.1055-.002,z+.040) for x,z in bd]+[(x*.82,-.1055-.0065,z*.82+.040) for x,z in bd],[tuple(range(10,20))]+[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)],silver); bm_.parent=cap; bm_.modifiers.new('b','BEVEL').width=.0008
    for tx_,z_,sz in(('DRIVER',.0445,.0082),('31',.0300,.0110)): cu=bpy.data.curves.new('t','FONT'); cu.body=tx_; cu.size=sz; cu.align_x='CENTER'; cu.extrude=.0005; o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); o.location=(0,-.1123,z_); o.rotation_euler=(math.pi/2,0,0); cu.materials.append(solid('enamel',(.02,.03,.07),.3)); o.parent=cap
    return cap
class T:   # small node helper on an existing material
    def __init__(s,m): s.N=m.node_tree; s.b=s.N.nodes['Principled BSDF']; s.n=s.N.nodes.new; s.L=s.N.links.new
    def put(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.L(v,i)
        else: i.default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and i.type=='RGBA' else v
    def ma(s,op,a,b=0.,c=0.): q=s.n('ShaderNodeMath'); q.operation=op; [s.put(q.inputs[i],v) for i,v in enumerate((a,b,c))]; return q.outputs[0]
    def rg(s,v,a,b,c=0.,d=1.): q=s.n('ShaderNodeMapRange'); [s.put(q.inputs[i],x) for i,x in enumerate((v,a,b,c,d))]; return q.outputs[0]
    def mix(s,f,a,b,bt='MIX'): q=s.n('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=bt; s.put(q.inputs[0],f); s.put(q.inputs[6],a); s.put(q.inputs[7],b); return q.outputs[2]
    def at(s,k): q=s.n('ShaderNodeAttribute'); q.attribute_name=k; return q.outputs['Fac']
def fullbeard(W):
    # the grey chin and moustache were painted on. find them in the paint, mark them, and grow real dark hair there
    h=next(o for o in W.obs if o.name.startswith('Head')); me=h.data; n=len(me.vertices); co=np.empty(n*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,'f'); me.vertices.foreach_get('normal',no) if False else me.vertex_normals.foreach_get('vector',no); no=no.reshape(-1,3); q=Face.q(co)
    im=bpy.data.images['walt-head.png']; w,hh=im.size; px=np.empty(w*hh*4,'f'); im.pixels.foreach_get(px); px=px.reshape(hh,w,4); li=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',li); uv=np.empty(len(me.loops)*2,'f'); me.uv_layers['front'].data.foreach_get('uv',uv); U=np.zeros((n,2)); U[li]=uv.reshape(-1,2); c=px[(np.clip(U[:,1],0,.999)*hh).astype(int),(np.clip(U[:,0],0,.999)*w).astype(int),:3]
    sat=(c.max(1)-c.min(1))/(c.max(1)+1e-4); X,y,z=np.abs(q[:,0]),q[:,1],q[:,2]; S_=lambda a,b,t:np.clip((t-a)/(b-a),0,1); lip=np.exp(-((X/.105)**4+((y+.062)/.040)**4)); reg=S_(.0,.12,z)*S_(.135-.0,.095,y+.35*np.maximum(0,.09-X)*0)*S_(-.62,-.50,y)*S_(.40,.30,X)*(1-lip)
    k=np.clip(reg*np.maximum(S_(.62,.40,sat),S_(-.13,-.20,y)*S_(.27,.20,X)),0,1); k=k.astype('f'); me.attributes.new('chin','FLOAT','POINT').data.foreach_set('value',k)
    rs=np.random.default_rng(8); i=rs.choice(n,15000,p=k/k.sum()); p=co[i]; m=no[i]; g=m*.55+np.array([0,-.10,-.75])+rs.normal(0,.16,(len(i),3)); g/=np.linalg.norm(g,axis=1,keepdims=True); L_=(.0075*rs.uniform(.5,1.2,len(i))*np.where(q[i,1]>-.02,.75,1.15))[:,None]; new=np.stack([p,p+g*L_*.5+m*.0008,p+g*L_],1).reshape(-1,3)
    b=next(o for o in W.obs if o.name.startswith('beard')); old=b.data; mt=len(old.attributes['position'].data); a=np.empty(mt*3,'f'); old.attributes['position'].data.foreach_get('vector',a); P=np.r_[a.reshape(-1,3),new].astype('f'); ra=np.empty(mt,'f'); old.attributes['radius'].data.foreach_get('value',ra); print('beard',mt//3,'radius',ra[:3],'chin verts',int((k>.5).sum()))
    d=bpy.data.hair_curves.new('beard2'); d.add_curves([3]*(len(P)//3)); d.attributes['position'].data.foreach_set('vector',P.ravel()); (d.attributes.get('radius') or d.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.r_[ra,np.tile([.00016,.00014,.00006],len(i))].astype('f')); [d.materials.append(x) for x in old.materials]; b.data=d
def young(blend='walt3.blend'):
    W=Walt(D+blend); fullbeard(W); W.face=Face(W); g=lambda k:next(o for o in W.obs if o.name.startswith(k)); W.body,W.headm=g('Body'),g('Head'); g('Hat').hide_render=True
    for k in('beard','hair'):   # dark, a few lighter strands
        e=bpy.data.materials[k].node_tree.nodes['Color Ramp'].color_ramp.elements; e[0].color=(.014,.010,.008,1); e[1].color=(.085,.062,.047,1); bpy.data.materials[k].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.42
    # painted grey under the beard and at the temples goes dark, the skin gets a little more even
    t=T(g('Head').data.materials[0]); c=t.b.inputs['Base Color'].links[0].from_socket; k=t.ma('MAXIMUM',t.ma('MAXIMUM',t.at('beard'),t.at('hair')),t.at('chin')); d=t.mix(1.,c,(.10,.078,.066),'MULTIPLY'); c=t.mix(t.rg(k,.08,.6),c,d); t.L(c,t.b.inputs['Base Color'])
    # jacket: same cut, navy uniform cloth. the shirt turns light blue
    m=W.body.data.materials[0]; t=T(m); c=t.b.inputs['Base Color'].links[0].from_socket; sp=t.n('ShaderNodeSeparateColor'); t.L(c,sp.inputs[0]); r,gr,bl=sp.outputs[:3]; lum=t.ma('ADD',t.ma('MULTIPLY',r,.4),t.ma('ADD',t.ma('MULTIPLY',gr,.5),t.ma('MULTIPLY',bl,.1)))
    warm=t.rg(t.ma('DIVIDE',r,t.ma('ADD',bl,.004)),1.25,1.7); green=t.rg(t.ma('DIVIDE',gr,t.ma('ADD',r,.004)),1.10,1.35); tc=t.n('ShaderNodeTexCoord'); ps=t.n('ShaderNodeSeparateXYZ'); t.L(tc.outputs['Object'],ps.inputs[0])
    chest=t.ma('MULTIPLY',t.rg(ps.outputs[2],.12,.16),t.rg(t.ma('ABSOLUTE',ps.outputs[0]),.13,.09)); vec=lambda col,a,b:t.mix(1.,(*col,),t.mix(t.rg(lum,a,b),(.35,.35,.35),(1.5,1.5,1.5)),'MULTIPLY')
    navy=vec((.018,.028,.060),.05,.45); trou=vec((.014,.018,.030),.01,.08); shirt=vec((.22,.33,.50),.004,.05)
    x=t.mix(warm,trou,navy); x=t.mix(t.ma('MULTIPLY',t.ma('SUBTRACT',1.,warm),chest),x,shirt); up_=t.rg(ps.outputs[2],.525,.560); lim=t.rg(up_,0,1,.056,.100); sk0=t.ma('MULTIPLY',t.ma('MULTIPLY',t.rg(t.at('bareskin'),t.rg(up_,0,1,.30,.10),t.rg(up_,0,1,.50,.28)),t.ma('MULTIPLY',t.rg(ps.outputs[2],.485,.505),t.rg(t.ma('SUBTRACT',t.ma('ABSOLUTE',ps.outputs[0]),lim),0.,-.010))),t.ma('MULTIPLY',t.ma('SUBTRACT',1.,green),t.ma('MAXIMUM',up_,warm))); x=t.mix(sk0,x,t.mix(1.,c,(.92,.88,.86),'MULTIPLY')); hand=t.at('glove'); ns=t.n('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=38; ns.inputs['Detail'].default_value=5; t.L(tc.outputs['Object'],ns.inputs['Vector']); sk=t.mix(ns.outputs[0],(.25,.105,.058),(.38,.185,.108)); x=t.mix(hand,x,sk); t.L(x,t.b.inputs['Base Color']); t.put(t.b.inputs['Roughness'],t.rg(hand,0,1,.82,.5)); t.b.inputs['Sheen Weight'].default_value=.12
    W.cap=make_cap(); W.cap.parent=W.G; W.cap.parent_type='BONE'; W.cap.parent_bone='head'; b=W.G.data.bones['head']; hm=b.matrix_local.copy(); hm.translation=b.tail_local
    W.cap.matrix_parent_inverse=hm.inverted(); W.cap.matrix_basis=Matrix.Translation((-.001,.050,.882))@Matrix.Rotation(R(-9),4,'X')@Matrix.Diagonal((1.21,1.16,1.10,1)); return W
if __name__=='__main__':
    W=young(); W.solve(hands={'R':(-.29,-.08,-.24),'L':(.29,-.08,-.24)},feet={'L':(.13,0,0,R(8)),'R':(-.13,0,0,R(-8))}); W.face.set(smile=.3)
    sky(.6); light('AREA',(1.2,-1.6,1.6),(1.,.85,.7),40,.6,(0,0,.75)); light('AREA',(-1.6,-1.2,1.2),(.6,.75,1.),45,1,(0,0,.7)); light('AREA',(0,1.5,1.8),(.6,.75,1.),30,1,(0,0,.8)); box('bg',-3,3,1.6,1.7,-1,3,solid('bg',(.25,.25,.27),.9),0)
    cam=camera(60,8); settings(420,560,12,.4)
    for i,(p,a) in [q for q in enumerate((((.45,-1.35,.86),(0,0,.80)),((-1.4,-.35,.86),(0,.03,.80)),((.5,-3.6,.5),(0,0,.15)))) if len(sys.argv)<2 or str(q[0]) in sys.argv[1]]: aim(cam,p,a,(0,-.08,.8)); sc.render.filepath=D+'yg%d.png'%i; bpy.ops.render.render(write_still=True)
