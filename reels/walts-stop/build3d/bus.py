# bus.py : Walt's city bus about 25 years ago, in metres. it faces -y, floor at z=0, street at z=GZ. driver sits at x>0, front door on the -x side
from young import *; sys.path.insert(0,'/home/user/716-studio-os/reels/fall-cleanup'); import crewpose as CP
GZ=-.80; DY0,DY1=-1.16,-.12; YB=8.6; SEAT=V((.64,.02,0)); WC=V((.64,-.60,.83)); WT=R(24); LEV=V((.245,-.60,.70)); MIR=V((.20,-1.16,1.90)); MH='/tmp/claude-0/s/371896340450/scratchpad/mh/'
def glass(k,lo,hi,sc_=2.2,dens=1.,tint=(.80,.86,.95),low=None):
    """window with breath on it: clear in places, milky in others. low=(z0,z1): thicker towards z0"""
    m=bpy.data.materials.new(k); m.use_nodes=True; N=m.node_tree; t=T(m); out=N.nodes['Material Output']; tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=6; n.inputs['Roughness'].default_value=.62; t.L(tc.outputs['Object'],n.inputs['Vector']); f=t.rg(n.outputs[0],lo,hi,0,dens)
    if low: p=t.n('ShaderNodeSeparateXYZ'); t.L(tc.outputs['Object'],p.inputs[0]); f=t.ma('MINIMUM',t.ma('ADD',f,t.rg(p.outputs[2],low[0],low[1],.75,0.)),dens)
    a=N.nodes.get(k) or t.at('clear'); f=t.ma('MULTIPLY',f,t.ma('SUBTRACT',1.,a)); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.95,.96,1); d=t.n('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(*tint,1); e=t.n('ShaderNodeBsdfDiffuse'); e.inputs[0].default_value=(*[v*.8 for v in tint],1); mx=lambda f,a,b:(lambda q:(t.put(q.inputs[0],f),t.L(a,q.inputs[1]),t.L(b,q.inputs[2]),q.outputs[0])[-1])(t.n('ShaderNodeMixShader'))
    g=t.n('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.04; fr=t.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.35; s=mx(t.ma('MULTIPLY',fr.outputs[0],.6),tr.outputs[0],g.outputs[0]); s=mx(f,s,mx(.42,d.outputs[0],e.outputs[0])); t.L(s,out.inputs[0]); return m
def rbox(k,c,s,m,bev=.03,seg=4,rot=None):
    o=box(k,-s[0]/2,s[0]/2,-s[1]/2,s[1]/2,-s[2]/2,s[2]/2,m,0); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=seg; o.data.shade_smooth(); o.location=c
    if rot: o.rotation_euler=rot
    return o
def tube_(k,pts,r,m,par=None):
    cu=bpy.data.curves.new(k,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO' if len(pts)>2 else 'VECTOR'
    cu.use_fill_caps=True; o=bpy.data.objects.new(k,cu); sc.collection.objects.link(o); cu.materials.append(m); return o
def text(k,s,size,loc,rot,m,ext=.001,al='CENTER'): cu=bpy.data.curves.new(k,'FONT'); cu.body=s; cu.size=size; cu.align_x=al; cu.align_y='CENTER'; cu.extrude=ext; o=bpy.data.objects.new(k,cu); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; cu.materials.append(m); return o
wsp=lambda u,v:np.array([u*1.16,-1.44+.15*v+.16*abs(u)**5,.90+1.13*v])
PIV=[(.92,-.03),(-.06,-.03)]   # wiper pivots in windshield u,v. both sweep the same way
def sweep(U,Vv):
    s=np.zeros(np.shape(U),bool)
    for a,b in PIV: dx,dz=(U-a)*1.16,(Vv-b)*1.13; d=np.hypot(dx,dz); an=np.degrees(np.arctan2(dz,-dx)); s|=(d<.90)&(d>.12)&(an>6)&(an<112)
    return s
class Bus:
    def __init__(s,riders=(),fogin=1.,street=True):
        s.E=bpy.data.objects.new('BUS',None); sc.collection.objects.link(s.E); old=set(bpy.data.objects); s.build(); s.new=[o for o in bpy.data.objects if o not in old]
        for o in s.new:
            if o.parent is None: o.parent=s.E
        s.R=[]
        for key,x,y,seed in riders: s.R.append(Rider(key,x,y,seed,s.E))
    def build(s):
        wal=grain('laminate',(.36,.37,.36),30,.05,.5); flo=grain('rubber',(.055,.058,.062),40,.35,.55); alu=solid('alu',(.55,.56,.57),.34,Metallic=1.); steel=solid('steel',(.70,.70,.70),.18,Metallic=1.); blk=grain('dashp',(.024,.025,.028),160,.35,.55); rub=solid('rub',(.012,.012,.013),.7); fab=grain('moquette',(.030,.060,.17),260,.7,.95,.3); sfr=solid('sfr',(.09,.095,.10),.45); white=solid('bodyw',(.62,.64,.65),.28,Coat_Weight=.6); blue=solid('bodyb',(.03,.11,.34),.28,Coat_Weight=.6); dkg=solid('dkgap',(.008,.009,.011),.5); s.steel=steel
        # floor, stairwell, ceiling, walls
        SX=-.52   # stairwell runs from the door to here
        box('fl',SX,1.22,-1.35,DY1,-.06,0,flo,0); box('fl2',-1.22,1.22,DY1,YB,-.06,0,flo,0); box('fl3',-1.22,SX,-1.35,DY0,-.06,0,flo,0)
        for i,z in enumerate((-.53,-.265)): x0=-1.20+.33*i; box('step',x0,SX,DY0,DY1,z-.03,z,flo,.004); box('riser',x0+.33,x0+.345,DY0,DY1,z,z+.265,wal,0); box('nose',x0-.004,x0+.03,DY0,DY1,z-.012,z+.004,solid('nose',(.80,.55,.03),.5),.003)
        box('nose',SX-.004,SX+.03,DY0,DY1,-.012,.004,solid('nose',(.80,.55,.03),.5),.003); box('wella',-1.2,SX,DY0-.02,DY0,-.62,0,wal,0); box('wellb',-1.2,SX,DY1,DY1+.02,-.62,0,wal,0)
        cl=[(-1.21,1.82),(-1.10,2.02),(-.86,2.13),(-.4,2.17),(.4,2.17),(.86,2.13),(1.10,2.02),(1.21,1.82)]; mesh('ceil',[(x,y,z) for y in(-1.22,YB) for x,z in cl],[(i,i+1,i+9,i+8) for i in range(7)],wal)
        for g_ in(-1,1):
            y0=DY1+.02 if g_<0 else -1.25; X0,X1=(1.19,1.25) if g_>0 else (-1.25,-1.19)
            box('wlow',X0,X1,y0,YB,-.05,.80,wal,0); box('wtop',X0,X1,y0,YB,1.68,1.86,wal,0); box('rail',g_*1.19-.012,g_*1.19+.012,y0,YB,.79,.83,alu,.004)
            ys=[y0,.62,2.05,3.48,4.91,6.34,7.77,YB]
            for i,y in enumerate(ys): box('mul',X0,X1,y-.045,y+.045,.80,1.70,dkg if i else blk,.006)
            for a,b in zip(ys,ys[1:]): mesh('win',[(g_*1.22,a,.80),(g_*1.22,b,.80),(g_*1.22,b,1.70),(g_*1.22,a,1.70)],[(0,1,2,3)],s.side(a<.3 and g_>0)); box('sash',g_*1.215-.012,g_*1.215+.012,a,b,1.40,1.425,dkg,0)
            # outside skin
            q=g_*1.262; sk=lambda z0,z1,m,a=y0:box('skin',q-.012,q+.012,a,YB+.1,z0,z1,m,.004); sk(-.55,.80,white); sk(1.70,2.30,white); [box('strp',q-.0145,q+.0145,y0-.001,YB+.1,z0_,z1_,blue,.003) for z0_,z1_ in((.20,.42),(-.02,.05))]; sk(-.66,-.55,rub); box('drip',q-.02,q+.02,y0,YB+.1,1.86,1.885,alu,.004); box('sealb',q-.013,q+.013,y0,YB,.785,.81,rub,0); box('sealt',q-.013,q+.013,y0,YB,1.69,1.715,rub,0)
        box('roof',-1.27,1.27,-1.30,YB+.1,2.28,2.36,white,.05); lump('roofsnow',-1.25,1.25,-1.28,YB+.1,2.35,.12,SNOW,16); box('back',-1.25,1.25,YB,YB+.1,-.6,2.3,wal,0)
        # ceiling lights: two rows of tubes behind a milky cover, off above the driver
        s.tube=glow('tubes',(1.,.86,.66),5.0)
        for g_ in(-1,1):
            for i in range(4): rbox('cover',(g_*.80,1.55+i*1.95,2.105),(.17,1.62,.035),s.tube,.014,3)
            tube_('grab',[(g_*.62,.75,1.86),(g_*.62,YB-.3,1.86)],.016,steel); [tube_('gh',[(g_*.62,y,1.86),(g_*.70,y,2.13)],.011,steel) for y in(.9,2.8,4.7,6.6)]
            for y in(1.35,2.85,4.35): box('ad',g_*1.135-.005,g_*1.135+.005,y,y+1.05,1.76,1.99,solid('ad%d'%int(y*3+g_),[(.50,.42,.28),(.20,.34,.38),(.46,.24,.16),(.33,.38,.24),(.42,.40,.36),(.17,.24,.40)][int(y*2+g_)%6],.35),.003).rotation_euler=(0,0,0)
        s.lights=[light('AREA',(0,1.9,2.06),(1.,.85,.64),44,1.3,(0,1.9,0)),light('AREA',(0,4.9,2.06),(1.,.85,.64),44,1.3,(0,4.9,0)),light('AREA',(-.80,-.62,2.03),(1.,.84,.60),16,.30,(-.95,-.66,0))]
        for l in s.lights: l.visible_camera=False; l.visible_glossy=False
        # seats: pairs facing forward
        def seat(x,y,w=.86):
            rbox('cush',(x,y,.445),(w,.44,.11),fab,.035); rbox('bck',(x,y+.235,.79),(w,.075,.62),fab,.034,4,(R(-7),0,0)); rbox('shell',(x,y+.275,.77),(w+.02,.03,.66),sfr,.012,3,(R(-7),0,0)); rbox('frame',(x,y,.37),(w-.05,.40,.04),sfr,.01); [tube_('leg',[(x+u,y+.1,.36),(x+u,y+.1,0)],.018,steel) for u in(-.3,.3)]; tube_('hand',[(x-w/2+.08,y+.30,1.05),(x-w/2+.10,y+.33,1.16),(x+w/2-.10,y+.33,1.16),(x+w/2-.08,y+.30,1.05)],.014,steel)
        for i in range(8): y=1.55+i*.84; seat(-.77,y); seat(.77,y)
        for x,y in((-.40,.10),(.30,.98),(-.33,1.22),(-.33,3.75),(.33,3.75),(-.33,6.2),(.33,6.2)): tube_('pole',[(x,y,0),(x,y,2.15)],.0165,steel)
        # wall behind the driver
        rbox('part',(.72,.60,.62),(.98,.035,1.20),wal,.012); tube_('prail',[(.23,.60,.05),(.23,.60,1.95)],.017,steel); mesh('pplex',[(.25,.60,1.24),(1.18,.60,1.24),(1.18,.60,1.88),(.25,.60,1.88)],[(0,1,2,3)],glass('plexi',.55,.8,1.2,.25)); tube_('door rail',[(-.50,DY1,.0),(-.50,DY1,.92),(-.62,DY1,1.0),(-1.12,DY1,.72)],.016,steel); tube_('door rail2',[(-.47,DY0+.06,.0),(-.47,DY0+.06,.86),(-.60,DY0+.05,.93),(-1.12,DY0+.05,.62)],.016,steel)
        # driver's seat
        x,y=SEAT.x,SEAT.y+.05; vin=grain('vinyl',(.035,.036,.040),90,.4,.6); rbox('dcush',(x,y,.44),(.50,.50,.12),vin,.05,5); rbox('dback',(x,y+.27,.86),(.47,.11,.74),vin,.05,5,(R(-8),0,0)); rbox('dped',(x,y,.20),(.30,.32,.38),sfr,.03)
        # dash
        dv=[(-1.33,.86),(-1.05,.88),(-.93,.84),(-.90,.70),(-.98,.40),(-1.02,0)]; xs=(-.30,1.20); mesh('dash',[(x_,y_,z_) for x_ in xs for y_,z_ in dv],[(i,i+1,i+7,i+6) for i in range(5)],blk).modifiers.new('b','BEVEL').width=.02; mesh('dside',[(-.30,y_,z_) for y_,z_ in dv]+[(-.30,-1.33,0)],[tuple(range(7))],blk)
        rbox('dash2',(-.80,-1.24,.60),(.92,.20,.52),blk,.03); rbox('bino',(.64,-.99,.93),(.62,.20,.13),blk,.045,5,(R(12),0,0)); rbox('gpan',(.64,-.895,.915),(.52,.012,.095),solid('gp',(.012,.013,.015),.25),.01,3,(R(12),0,0))
        ga=glow('gauge',(1.,.72,.34),2.2); gd=solid('gdial',(.02,.02,.022),.3)
        for i,(gx,r_) in enumerate(((.46,.030),(.58,.040),(.70,.040),(.82,.030))):
            bpy.ops.mesh.primitive_torus_add(major_radius=r_,minor_radius=.0022,location=(gx,-.886,.914),rotation=(R(102),0,0)); bpy.context.object.data.materials.append(ga); b=box('ndl',-.0012,.0012,0,r_*.8,-.0008,.0008,glow('ndl',(1.,.25,.08),3),0); b.location=(gx,-.884,.914); b.rotation_euler=(R(102),0,0); b.rotation_euler.rotate_axis('Z',R((40,-20,35,10)[i]))
        for i in range(6): rbox('sw',(.20+i*.035,-.898,.79),(.022,.018,.034),solid('sw%d'%(i%3),((.05,.05,.055),(.30,.03,.02),(.04,.16,.05))[i%3],.35),.005,3)
        light('POINT',(.64,-.80,1.0),(1.,.70,.38),.30,.05)
        # farebox by the door
        rbox('fbox',(-.36,-1.02,.52),(.20,.24,1.04),solid('fare',(.20,.21,.22),.35,Metallic=.7),.02); rbox('fbtop',(-.36,-1.00,1.09),(.17,.20,.12),solid('ftop',(.42,.50,.55),.08,Transmission_Weight=.7),.02); rbox('fslot',(-.36,-.915,.93),(.10,.012,.02),rub,.004)
        # wheel
        s.wheel=bpy.data.objects.new('wheel',None); sc.collection.objects.link(s.wheel); W0=set(bpy.data.objects); bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=20,major_radius=.235,minor_radius=.0145); bpy.context.object.data.shade_smooth(); bpy.context.object.data.materials.append(solid('wheelr',(.016,.016,.018),.38)); rbox('hub',(0,0,-.03),(.13,.13,.05),blk,.025,5)
        for a in(90,210,330): tube_('spoke',[(0,0,-.028),(.12*math.cos(R(a)),.12*math.sin(R(a)),-.024),(.232*math.cos(R(a)),.232*math.sin(R(a)),0)],.010,blk)
        for o in set(bpy.data.objects)-W0: o.parent=s.wheel
        s.wheel.location=WC; s.wheel.rotation_euler=(-WT*-1,0,0); tube_('column',[tuple(WC+V((0,0,-.04))),(.64,-.92,.18)],.036,blk)
        # the door lever: a bent chrome bar with a black grip, pivoting on the dash
        s.lever=bpy.data.objects.new('lever',None); sc.collection.objects.link(s.lever); a=tube_('lv',[(0,0,0),(0,.035,.14),(0,.045,.24)],.0095,steel); b=tube_('lg',[(0,.044,.215),(0,.049,.335)],.0175,solid('lgr',(.014,.014,.015),.42)); c_=rbox('lb',(0,0,-.01),(.07,.09,.05),sfr,.012); a.parent=b.parent=s.lever; s.lever.location=LEV; c_.location=LEV+V((0,0,-.015)); rbox('lbase',(LEV.x,LEV.y-.13,LEV.z-.09),(.11,.30,.15),blk,.03)
        # inside mirror
        s.mir=bpy.data.objects.new('mir',None); sc.collection.objects.link(s.mir); hw,hh=.205,.105; n1,n2=28,16; RC=2.1
        vs=[(hw*(i/n1*2-1),-((hw*(i/n1*2-1))**2+(hh*(j/n2*2-1))**2)/(2*RC)*-1*-1,hh*(j/n2*2-1)) for j in range(n2+1) for i in range(n1+1)]; g=mesh('mglass',vs,[(j*(n1+1)+i,j*(n1+1)+i+1,(j+1)*(n1+1)+i+1,(j+1)*(n1+1)+i) for j in range(n2) for i in range(n1)],solid('mirrorm',(.86,.88,.88),.0,Metallic=1.),True); h_=rbox('mhouse',(0,-.028,0),(.435,.045,.235),blk,.022,4); g.parent=h_.parent=s.mir; g.location=(0,.011,0); s.mg=g; s.mir.location=MIR; tube_('mstem',[tuple(MIR+V((0,-.03,.09))),tuple(MIR+V((0,.02,.26)))],.011,steel)
        # windshield, frame, wipers, stuck snow
        nu,nv=48,24; vs=[tuple(wsp(i/nu*2-1,j/nv)) for j in range(nv+1) for i in range(nu+1)]; ws=mesh('wshield',vs,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],glass('wsm',.40,.62,3.2,.62,low=(.90,1.10)),True)
        U=np.array([i/nu*2-1 for j in range(nv+1) for i in range(nu+1)]); Vv=np.array([j/nv for j in range(nv+1) for i in range(nu+1)]); ce=np.maximum(np.maximum(1-np.hypot((U-.05)/.95,(Vv-.55)/.75)**3,0),sweep(U,Vv)*.92); ws.data.attributes.new('clear','FLOAT','POINT').data.foreach_set('value',np.clip(ce,0,1).astype('f')); s.ws=ws
        box('hdr',-1.24,1.24,-1.40,-1.16,2.02,2.18,blk,.03); tube_('wrub',[tuple(wsp(u,0)+np.array([0,.0,-.01])) for u in np.linspace(-1,1,15)],.022,rub); [tube_('wsid',[tuple(wsp(g_*1.0,0)+np.array([g_*.02,0,0])),tuple(wsp(g_*1.0,1)+np.array([g_*.02,0,0]))],.045,blk) for g_ in(-1,1)]; tube_('wmid',[tuple(wsp(.0,0)),tuple(wsp(0,1))],.013,rub); mesh('visor',[(.14,-1.21,2.03),(1.12,-1.21,2.03),(1.12,-1.27,1.90),(.14,-1.27,1.90)],[(0,1,2,3)],blk).modifiers.new('s','SOLIDIFY').thickness=.012
        n=5200; rn=np.random.default_rng(4); u=rn.uniform(-1,1,n); v=rn.uniform(0,1,n); sw=sweep(u,v); s.ss=(u,v,sw,rn.random(n),rn.uniform(0,1.5,n)); sm=bpy.data.meshes.new('stuck'); sm.from_pydata([tuple(wsp(a,b)+np.array([0,-.012,.004])) for a,b in zip(u,v)],[],[]); sm.attributes.new('r','FLOAT','POINT').data.foreach_set('value',np.where(sw,0,.0009+.0024*rn.random(n)**2.5).astype('f')); inst(link('stuck',sm,None),SNOW,1); s.sm=sm
        s.wp=[]
        for a,b in PIV: e=bpy.data.objects.new('wp',None); sc.collection.objects.link(e); o=box('warm',.02,.80,-.007,.007,-.008,.008,rub,.002); o2=box('wbl',.16,.90,-.005,.016,.006,.022,rub,.001); o.parent=e; o2.parent=e; s.wp.append((e,a,b))
        # nose of the bus
        box('nose1',-1.25,1.25,-1.50,-1.36,-.52,.88,white,.05); box('nose2',-1.255,1.255,-1.508,-1.37,.20,.42,blue,.01); rbox('bump',(0,-1.53,-.50),(2.52,.16,.24),rub,.05); lump('bumpsnow',-1.2,1.2,-1.61,-1.50,-.385,.05,SNOW,16); box('brow',-1.25,1.25,-1.34,-1.20,2.03,2.33,white,.05); rbox('sign',(0,-1.345,2.175),(1.80,.02,.23),rub,.01); amb=glow('amber',(1.,.52,.06),6); text('dest','31  DOWNTOWN',.185,(0,-1.358,2.175),(math.pi/2,0,0),amb)
        s.head=[]
        for g_ in(-1,1):
            for k in(0,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=(g_*(.92-.19*k),-1.49,-.12)); q=bpy.context.object; q.scale=(1,.35,1); q.data.shade_smooth(); q.data.materials.append(glow('hlamp',(1.,.90,.72),18)); bpy.ops.mesh.primitive_torus_add(major_radius=.092,minor_radius=.010,location=(g_*(.92-.19*k),-1.505,-.12),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(alu)
            rbox('turn',(g_*1.10,-1.505,-.12),(.09,.03,.12),glow('turnl',(1.,.42,.05),2.),.01); l=light('SPOT',(g_*.85,-1.60,-.12),(1.,.90,.72),900,.09,(g_*.95,-14,-.9),62); s.head.append(l); bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,location=(g_*.7,-1.30,2.345)); bpy.context.object.data.materials.append(amb)
            tube_('marm',[(g_*1.20,-1.42,1.95),(g_*1.42,-1.62,1.86),(g_*1.44,-1.62,1.55)],.016,rub); rbox('omir',(g_*1.44,-1.61,1.45),(.20,.06,.36),rub,.03)
        # wheels
        for g_ in(-1,1):
            for y in(.95+.6,6.6): bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.48,depth=.29,location=(g_*1.14,y,GZ+.47),rotation=(0,math.pi/2,0)); q=bpy.context.object; q.data.materials.append(rub); q.data.shade_smooth(); q.modifiers.new('b','BEVEL').width=.04; bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.25,depth=.02,location=(g_*1.284,y,GZ+.47),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(alu); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.60,depth=.03,location=(g_*1.264,y,GZ+.45),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(dkg)
        text('num','3116',.12,(-1.276,.40,.62),(math.pi/2,0,-math.pi/2),solid('numb',(.02,.03,.06),.4)); box('routes',-1.279,-1.272,.50,1.10,1.735,1.85,rub,.004); text('rt','31',.10,(-1.282,.80,1.79),(math.pi/2,0,-math.pi/2),amb)
        # front door: two leaves, each hinged at the outer edge and folding in the middle is simplified to two leaves that swing in
        s.leaf=[]; dg=glass('doorg',.42,.66,2.6,.55,low=(-.25,.15)); w=(DY1-DY0)/2
        for i in(0,1):
            e=bpy.data.objects.new('leaf%d'%i,None); sc.collection.objects.link(e); d=1 if i==0 else -1; y0_=0; a,b=sorted((0,d*w)); K0=set(bpy.data.objects)
            for q in((a,a+.055,-.60,1.98),(b-.055,b,-.60,1.98),(a,b,1.91,1.98),(a,b,-.60,-.42)): box('dfr',-.02,.02,*q,alu if 0 else dkg,.008)
            mesh('dgl',[(0,a+.05,-.42),(0,b-.05,-.42),(0,b-.05,1.91),(0,a+.05,1.91)],[(0,1,2,3)],dg); box('dru',-.018,.018,*((b-.004,b+.016) if d>0 else (a-.016,a+.004)),-.60,1.98,rub,.004); tube_('dhan',[(.05,d*w*.72,.35),(.07,d*w*.72,.45),(.07,d*w*.72,1.05),(.05,d*w*.72,1.15)],.012,steel)
            for o in set(bpy.data.objects)-K0: o.parent=e
            e.location=(-1.235,DY0 if i==0 else DY1,0); s.leaf.append(e)
        box('dtop',-1.27,-1.19,DY0-.05,DY1+.05,1.98,2.30,white,.004); box('dja',-1.27,-1.19,DY0-.09,DY0-.01,-.62,2.0,white,.01); box('dfc',-1.26,-1.20,-1.42,DY0-.05,-.52,.90,white,.01); box('dfw',-1.25,-1.21,-1.30,DY0-.05,.90,2.0,dkg,.01); s.doors(0); s.wipe(0)
    def side(s,clear): return bpy.data.materials.get('sidec' if clear else 'sidef') or (glass('sidec',.36,.64,2.4,.80,low=(.80,1.35)) if clear else glass('sidef',.30,.60,1.7,.93,low=(.80,1.25)))
    def doors(s,k):
        """0 shut, 1 folded open"""
        s.leaf[0].rotation_euler=(0,0,R(-96*k)); s.leaf[1].rotation_euler=(0,0,R(96*k)); s.lever.rotation_euler=(R(-34*k),0,0)
    def wipe(s,t,T_=1.35):
        ph=(t/T_)%1; an=8+100*(.5-.5*math.cos(2*math.pi*ph))
        for e,a,b in s.wp:
            o=V(wsp(a,b))+V((0,-.022,0)); x=V(wsp(a,b+1.))-V(wsp(a,b)); up=x.normalized(); x=(V((-1,0,0))*math.cos(R(an))+up*math.sin(R(an))).normalized(); nr=V((0,1,0)); nr=(nr-up*nr.dot(up)).normalized(); y=nr.cross(x).normalized(); e.matrix_basis=Matrix.Translation(o)@Matrix((x,y,nr)).transposed().to_4x4()
        return an
    def spin(s,a): s.wheel.rotation_euler=(WT,0,0); s.wheel.rotation_euler.rotate_axis('Z',a)
    def aim_mirror(s,eye,see):
        a=(V(eye)-MIR).normalized(); b=(V(see)-MIR).normalized(); n=(a+b).normalized(); x=n.cross(V((0,0,1))).normalized()*-1; z=x.cross(n).normalized(); x=n.cross(z).normalized(); s.mir.matrix_basis=Matrix.Translation(MIR)@Matrix((x,n,z)).transposed().to_4x4()
class Rider(CP.Body):
    """a passenger or the girl, 1 unit = 1 m"""
    def __init__(s,key,x,y,seed,par,seated=True):
        super().__init__(MH+'ep3_%s.blend'%key,key); s.rs=np.random.default_rng(seed); s.X,s.Y=x,y; s.par_=par; s.ph=s.rs.uniform(0,6,4); s.put(x,y,0,0)
        if par: s.rig.parent=par
    def put(s,x,y,z,yaw): m=np.eye(4); m[:3,:3]=CP.rot(CP.Z,CP.R_(yaw)); m[:3,3]=(x,y,z); s.M=m; s.rig.matrix_basis=Matrix(m.tolist())
    def sit(s,t=0,look=(4,0,0),lean=3,sway=1.):
        q=s.ph; h=s.h; bl=h['ball_l'][2]; a=.4*sway*math.sin(t*2.1+q[0]); L=np.linalg.norm(h['thigh_l']-h['calf_l']); W_=lambda g:('hang',np.array([g*.085,-.255,.535+.13+.0]),np.array([-g*.75,-1,-.25]),np.array([-g*.2,-.3,1.]))
        return s.pose(hip=(0,.04,.555-s.H),hrot=(-6,a*.4,0),bend=(lean+a,a,0),look=(look[0]+.8*math.sin(t*.9+q[1]),look[1]+1.5*math.sin(t*.7+q[2]),look[2]),feet=[((.10,-L-.03,bl),0,6),((-.10,-L+.05,bl),0,-6)],hands=[W_(1),W_(-1)],elbows=[np.array([.6,.6,-.5]),np.array([-.6,.6,-.5])])
WZ=FLOOR
def seat_walt(W,bus):
    W.G.parent=bus.E; W.G.location=(SEAT.x,SEAT.y,WZ); W.base=Matrix.Translation(W.G.location); W.G.rotation_euler=(0,0,0)
def rim(a,bus_rot=0.):
    """point on the wheel rim and the direction along it. a in degrees, 0 = Walt's left (+x), 90 = far side"""
    M=Matrix.Rotation(WT,3,'X'); p=WC+M@V((.235*math.cos(R(a)),-.235*math.sin(R(a)),0)); d=M@V((-math.sin(R(a)),-math.cos(R(a)),0)); return p,d
def drive(W,t,look=(0,0),steer=0.,right=None,bend=(4,6,-4),lean=0,twist=0,face={},gap=None,curl=72):
    """both hands on the wheel unless right=(point, finger direction, shaft direction, curl) in bus space"""
    o=V(W.G.location); loc=lambda p:V(p)-o; br=math.sin(t*1.9)*.5; H_={}; fr={}
    for k,a in(('L',14+steer),('R',166+steer)): p,d=rim(a); s_=1 if k=='L' else -1; H_[k]=loc(p+V((0,.0,.012))); fr[k]=(V((-.25*s_,-1.,-.30)),d*(-s_) if 0 else d*s_*1.,curl,1)
    if right is not None: H_['R']=loc(right[0]); fr['R']=(V(right[1]),V(right[2]),right[3],1)
    g=W.solve(hip=(0,.055,.545-.913-.01),hiprot=Matrix.Rotation(R(-8),3,'X'),bend=(bend[0]+br,bend[1],bend[2]),lean=lean,twist=twist,look=(look[1],look[0]),hands=H_,free=fr,feet={'L':(.14,-.60,.03,R(8),-12),'R':(-.10,-.64,.07,R(-4),-20)},elbow=(.85,.30,-.62)); W.face.set(**(face or dict(smile=0))); return g
