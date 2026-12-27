"""People for episode 3, built with crew716.py's tools. python people3.py KEY out.blend | KEY test out.png     KEY: p1..p5 passengers, k the girl"""
import sys,os,numpy as np; sys.path.insert(0,'/home/user/716-studio-os/reels/fall-cleanup'); import crew716 as C, bpy, glob, math, time
from crew716 import *
C.SCALE=1.; A_=sys.argv[1:]
base=dict(brow='eyebrow006',beard=None,freck=.2,ruddy=.5,shape={},eyes='brown',mus=.5,race=(0,0,1),brows=(.06,.04,.028),tan=(.95,.9,.86))
NP={
 'p1':dict(base,g=1.,age=.74,w=.60,h=.55,skin='old_caucasian_male',hair=dict(n=16000,l=.014,col=(.20,.19,.18),grey=.6),suit='male_casualsuit04',coat=(.055,.045,.035),hat=(.05,.05,.055)),
 'p2':dict(base,g=0.,age=.62,w=.55,h=.45,race=(1,0,0),skin='middleage_african_female',hair=dict(n=26000,l=.03,col=(.012,.010,.009),grey=0),suit='female_casualsuit02',coat=(.16,.022,.026),scarf=(.55,.50,.42),hat=None,tan=(1,1,1)),
 'p3':dict(base,g=1.,age=.48,w=.5,h=.6,race=(0,1,0),skin='young_asian_male',hair=dict(n=60000,l=.045,col=(.010,.009,.009),grey=0),suit='male_casualsuit05',coat=(.03,.05,.07),hat=None),
 'p4':dict(base,g=0.,age=.80,w=.6,h=.4,skin='old_caucasian_female',hair=dict(n=26000,l=.035,col=(.40,.38,.36),grey=.6),suit='female_casualsuit02',coat=(.10,.12,.09),scarf=(.13,.035,.055),hat=(.12,.03,.05)),
 'p5':dict(base,g=1.,age=.55,w=.7,h=.6,race=(.5,0,.5),skin='middleage_african_male',hair=dict(n=20000,l=.006,col=(.012,.010,.009),grey=0),suit='male_casualsuit04',coat=(.02,.022,.028),hat=(.02,.05,.10)),
 'k':dict(base,g=0.,age=.165,w=.5,h=.5,race=(0,.12,.88),skin='young_caucasian_female',hair=None,suit='female_casualsuit02',coat=(.20,.045,.12),hat=None)}
def D2(p): return sorted(glob.glob(os.path.join(D,p)))[0]
def person(key):
    P=NP[key]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; rng=np.random.default_rng(sum(map(ord,key))); m=T.get_default_macro_info_dict(); m.update(gender=P['g'],age=P['age'],muscle=P['mus'],weight=P['w'],height=P['h'],proportions=.6); m['race']=dict(zip(('african','asian','caucasian'),P['race'])); b=H.create_human(macro_detail_dict=m); rig=H.add_builtin_rig(b,'game_engine')
    A=lambda p,t,s=1:H.add_mhclo_asset(f1(p),b,asset_type=t,subdiv_levels=s,material_type='MAKESKIN'); O=dict(body=b,eyes=A('eyes/high-poly/*.mhclo','Eyes'),lash=A('eyelashes/eyelashes02/*.mhclo','Eyelashes'),suit=A('clothes/%s/*.mhclo'%P['suit'],'Clothes'),boots=A('clothes/toigo_ankle_boots_male/*.mhclo','Clothes'))
    if key!='k': O['brow']=A('eyebrows/%s/*.mhclo'%P['brow'],'Eyebrows')
    for k,o in O.items(): o.name=f'{key}_{k}'; [setattr(p,'use_smooth',True) for p in o.data.polygons]
    rig.name=key+'_rig'; R0={}
    for k,o in O.items():
        n=len(o.data.vertices); c=np.empty(n*3,'f')
        if o.data.shape_keys:
            K=o.data.shape_keys.key_blocks; B0=np.empty(n*3,'f'); K[0].data.foreach_get('co',B0); c=B0.copy()
            for q in K[1:]: z=np.empty(n*3,'f'); q.data.foreach_get('co',z); c+=(z-B0)*q.value
        else: o.data.vertices.foreach_get('co',c)
        R0[k]=c.reshape(-1,3); attr(o,'rest',c,'FLOAT_VECTOR')
    print(key,'height',R0['body'][group(b,'body')>0][:,2].max().round(3),{k:len(v) for k,v in R0.items()},'groups',len(b.vertex_groups)); return P,b,rig,O,R0,rng

SM=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(t,float)-a)/(b-a),0,1))
def wool(name,col,sc=420,quilt=False):
    g=G(name); n=g.noise(28,5,.65); c=g.mix(g.rng(n,.3,.7,0.,.55),(*col,1),(*[x*.62 for x in col],1)); f=g.noise(sc,3,.7); return g.out(Base_Color=c,Roughness=.5 if quilt else .92,Specular_IOR_Level=.35 if quilt else .2,Sheen_Weight=.0 if quilt else .25,Normal=g.bump(g.noise(60,4,.65),.45 if quilt else .2,.004,g.bump(f,.35,.0006)))
def coat_on(key,b,rig,R0,col,puff=.030,quilt=0.,long_=.02,name='coat',legs=False,soft=9,shaft=False):
    """A winter coat grown from the body: torso and arms, smoothed, pushed out, stitched in bands if quilted."""
    V=R0['body']; n=len(V); hb=rig.data.bones; hd=lambda q:np.array(hb[q].head_local); w={q:np.zeros(n) for q in('arm','fore','hand','torso','leg','neck')}
    names={g.index:g.name for g in b.vertex_groups}; body=group(b,'body')>0
    for v in b.data.vertices:
        for g in v.groups:
            k=names[g.group]; t='arm' if k.startswith('upperarm') else 'fore' if k.startswith('lowerarm') else 'hand' if k.startswith(('hand_','index','middle','ring','pinky','thumb')) else 'leg' if k.startswith(('thigh','calf','foot','ball')) else 'torso' if k.startswith(('spine','clavicle','pelvis')) else 'neck' if k.startswith(('neck','head')) and k in('neck_01','head') else None
            if t: w[t][v.index]+=g.weight
    zb=hd('thigh_l')[2]-long_; zt=hd('neck_01')[2]+.012*(hd('head')[2]/1.5); ok=body&(V[:,2]>zb)&(w['hand']<.55)&(w['neck']<.80)&((V[:,2]<zt+.03)|(w['arm']+w['fore']>.3)); ok=(body&(V[:,2]<hd('pelvis')[2]+.09)&(w['hand']+w['arm']+w['fore']<.1)&(V[:,2]>hd('foot_l')[2]+.015)) if legs else ok
    if shaft: ok=body&(V[:,2]>hd('foot_l')[2]-.018)&(V[:,2]<hd('foot_l')[2]+.50*(hd('calf_l')[2]-hd('foot_l')[2]))&(w['leg']>.5)
    F=[tuple(p.vertices) for p in b.data.polygons if all(ok[i] for i in p.vertices)]; use=np.unique(np.concatenate([np.array(f) for f in F])); ix=-np.ones(n,int); ix[use]=np.arange(len(use)); P=V[use].copy(); F=[tuple(int(ix[i]) for i in f) for f in F]
    E=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); E=np.unique(np.sort(E,1),axis=0); cnt=np.zeros(len(P)); np.add.at(cnt,E[:,0],1); np.add.at(cnt,E[:,1],1)
    def lap(P,k):
        for _ in range(k): A=np.zeros_like(P); np.add.at(A,E[:,0],P[E[:,1]]); np.add.at(A,E[:,1],P[E[:,0]]); P=P*.4+.6*A/cnt[:,None]
        return P
    P=lap(P,soft); me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],F); me.update(); N=np.empty(len(P)*3,'f'); me.vertex_normals.foreach_get('vector',N); N=lap(N.reshape(-1,3).astype(float),3); N/=np.linalg.norm(N,axis=1,keepdims=True)
    H_=hd('head')[2]; arm=(w['arm']+w['fore'])[use]; a0,a1=hd('upperarm_l'),hd('hand_l'); u=(a1-a0)/np.linalg.norm(a1-a0); Q=P.copy(); Q[:,0]=np.abs(Q[:,0]); s_=((Q-a0)@u); down=(H_-P[:,2]); co=np.where(arm>.5,s_,down); fl=SM(zb+.22*H_,zb,P[:,2])*(arm<.4)
    if shaft: pf=np.full(len(P),puff)*(1-.40*np.exp(-((((P[:,2]-hd('foot_l')[2])/.048)%1.-.5)/.14)**2))
    elif legs: pf=puff*(1+.9*SM(hd('calf_l')[2],hd('foot_l')[2]+.05,P[:,2])*(np.abs(P[:,0])>.02))+.0045*np.sin(P[:,2]*95+P[:,0]*30+3*np.sin(P[:,1]*40))*(np.exp(-((P[:,2]-hd('calf_l')[2])/.06)**2)+np.exp(-((P[:,2]-hd('foot_l')[2]-.06)/.06)**2))
    else: pf=puff*(1-.35*SM(zt-.03,zt+.02,P[:,2]))*(1+.55*fl); band=.062 if H_<1.2 else .095
    if quilt and not shaft: pf=pf*(1-quilt*np.exp(-((((co/band)%1.)-.5)/.13)**2))
    P=P+N*pf[:,None]; me.vertices.foreach_set('co',P.astype('f').ravel()); me.update(); o=bpy.data.objects.new(f'{key}_{name}',me); bpy.context.scene.collection.objects.link(o); me.shade_smooth()
    gs={i:o.vertex_groups.new(name=x) for i,x in names.items() if x in hb}
    for j,i in enumerate(use):
        for g in b.data.vertices[int(i)].groups:
            if g.group in gs and g.weight>.001: gs[g.group].add([j],g.weight,'REPLACE')
    attr(o,'rest',P,'FLOAT_VECTOR'); q=o.modifiers.new('a','ARMATURE'); q.object=rig; q=o.modifiers.new('sm','CORRECTIVE_SMOOTH') if False else None; q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.010; q.offset=-1; q=o.modifiers.new('s','SUBSURF'); q.levels=0; q.render_levels=2; o.parent=rig; me.materials.append(wool(name,col,quilt=quilt>0)); return o,zt
def on_head(rig,o): hb=rig.data.bones['head']; hm=hb.matrix_local.copy(); hm.translation=hb.tail_local; o.parent=rig; o.parent_type='BONE'; o.parent_bone='head'; o.matrix_parent_inverse=hm.inverted()
def on_bone(rig,o,bone): hb=rig.data.bones[bone]; hm=hb.matrix_local.copy(); hm.translation=hb.tail_local; o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone; o.matrix_parent_inverse=hm.inverted()
def knit_hat(key,c,rx,ry,h,col0,col1,bobble=True,nu=420,nv=130,tilt=0.):
    """The ribbed hat with the turned-up cuff from episode 2, now on a head. c = middle of the rim."""
    m=bpy.data.materials.new('ywool'); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.3; tc=N.nodes.new('ShaderNodeTexCoord'); nn=N.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=16; nn.inputs['Detail'].default_value=5; N.links.new(tc.outputs['Object'],nn.inputs['Vector']); cr=N.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=(*col0,1); e[1].position=.68; e[1].color=(*col1,1); N.links.new(nn.outputs[0],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color'])
    from mathutils import noise; vs=[]; rib=34
    for j in range(nv):
        k=j/(nv-1); prof=max((1-max(0,(k-.30)/.70)**2.4),0)**.5 if k<.9999 else 0; prof=max(prof,.03); cuff=1/(1+math.exp((k-.30)*80))
        for i in range(nu):
            a=i/nu*2*math.pi; rb=abs(math.sin(a*rib/2))**.65; st=math.sin(j*1.45+math.sin(a*rib)*.8); fold=.004*noise.noise(Vector((math.cos(a)*1.6,math.sin(a)*1.6,k*3))); d=.0042*rb*(1-k**4)+cuff*.0085-.0030*math.exp(-((k-.30)*35)**2)+.0011*st*(1-k**5)+fold; vs.append(((rx*prof+d)*math.cos(a),(ry*prof+d)*math.sin(a)+.012*k*k,h*k))
    me=bpy.data.meshes.new('hat'); me.from_pydata(vs,[],[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]); me.shade_smooth(); me.materials.append(m); o=bpy.data.objects.new(key+'_hat',me); bpy.context.scene.collection.objects.link(o); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.004; q.offset=-1
    M=Matrix.Translation(c)@Matrix.Rotation(tilt,4,'X'); o.matrix_basis=M; out=[o]
    if bobble:
        r=np.random.default_rng(3); n=9000; g=r.normal(0,1,(n,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); t=np.array([0,.012,h+.018]); l=.026*r.uniform(.6,1.15,n)[:,None]; P=np.stack([t+g*.008,t+g*.008+g*l*.5+r.normal(0,.0025,(n,3)),t+g*.008+g*l+r.normal(0,.004,(n,3))],1); q=strands(key+'_bob',P,.00045,bpy.data.materials.new('bob')); mm=q.data.materials[0]; mm.use_nodes=True; N=mm.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.85; hi=N.nodes.new('ShaderNodeHairInfo'); cr=N.nodes.new('ShaderNodeValToRGB'); N.links.new(hi.outputs['Random'],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color']); cr.color_ramp.elements[0].color=(*col0,1); cr.color_ramp.elements[1].color=(*col1,1); q.matrix_basis=M; out.append(q)
    return out
def backpack(key,rig,c,col,s=1.):
    import bmesh; m=wool('pack',col,700,True); dk=wool('strap',(.03,.03,.035),700); out=[]
    def rb(nm,x,y,z,sx,sy,sz,bev,mt,seg=5): me=bpy.data.meshes.new(nm); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))) for v in bm.verts]; bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.5); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(mt); o=bpy.data.objects.new(key+'_'+nm,me); bpy.context.scene.collection.objects.link(o); o.matrix_basis=Matrix.Translation(np.array(c)+np.array([x,y,z])*s)@Matrix.Scale(s,4); out.append(o); a=np.array([v.co for v in me.vertices]); attr(o,'rest',a,'FLOAT_VECTOR'); return o
    rb('pack',0,.075,0,.235,.115,.31,.045,m); rb('pocket',0,.143,-.065,.185,.045,.145,.021,m); rb('zip',0,.136,.055,.17,.012,.010,.004,dk); rb('zip2',0,.168,-.004,.15,.008,.008,.003,dk); rb('loop',0,.075,.165,.07,.014,.03,.006,dk); rb('tab',.055,.170,-.018,.007,.007,.028,.003,solidc('refl',(.75,.75,.70)))
    rb('refl',0,.168,-.115,.15,.004,.016,.0015,solidc('refl',(.75,.75,.70)))
    for sg in(-1,1):
        cu=bpy.data.curves.new('st','CURVE'); cu.dimensions='3D'; cu.extrude=.016*s; cu.bevel_depth=.003*s; sp=cu.splines.new('BEZIER'); pts=[(sg*.075,.02,.14),(sg*.078,-.035,.182),(sg*.082,-.165,.09),(sg*.10,-.135,-.03),(sg*.098,.045,-.10)]; sp.bezier_points.add(len(pts)-1)
        for p,q in zip(sp.bezier_points,pts): p.co=np.array(q)*s+np.array(c); p.handle_left_type=p.handle_right_type='AUTO'
        cu.twist_mode='Z_UP'; o=bpy.data.objects.new(key+'_strap%d'%(sg>0),cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(dk); out.append(o)
    [on_bone(rig,o,'spine_03') for o in out]; return out
def solidc(n,c):
    m=bpy.data.materials.get(n)
    if not m: m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35
    return m
def finish(key):
    P,b,rig,O,R0,rng=person(key); V=R0['body']; x,y,z=V.T; hb=rig.data.bones; body=group(b,'body')>0; eye=R0['eyes'].mean(0); ears=group(b,'ears'); lw=group(b,'lips'); mouth=(V*lw[:,None]).sum(0)/lw.sum(); hz=float(hb['head'].head_local.z); hd=body&(z>mouth[2]-.05*hz)&(np.abs(x)<.13); top=V[hd][:,2].max(); hw=np.abs(V[hd&(z>eye[2]+.02)][:,0]).max(); ym,yM=V[hd&(z>eye[2]+.02)][:,1].min(),V[hd&(z>eye[2]+.02)][:,1].max(); print('eye',eye.round(3),'top',top.round(3),'half',hw.round(3),ym.round(3),yM.round(3))
    attr(b,'lipsm',lw); attr(b,'tee',np.zeros(len(V))); attr(b,'ruddy',(np.exp(-((np.abs(x)-.043)/.022)**2-((z-(mouth[2]+eye[2])/2)/.020)**2)+.8*ears)*hd); coat(b,skin(P)); q=b.modifiers.new('sub','SUBSURF'); q.levels=0; q.render_levels=1
    child=key=='k'; O['coat'],zt=coat_on(key,b,rig,R0,P['coat'],.034 if child else .050,.62 if child else P.get('q',.5),.03 if child else .035,soft=9 if child else 40); O['trs'],_=coat_on(key,b,rig,R0,(.035,.055,.11) if child else (.03,.03,.036),.013,0.,0.,'trs',True,5)
    # collar: a soft roll round the neck
    nk=V[body&(np.abs(z-zt-.01)<.012)&(np.abs(x)<.12)&(group(b,'upperarm_l')+group(b,'upperarm_r')<.05)]; cx=np.array([0,nk[:,1].mean(),zt+.010]); rx_,ry_=np.abs(nk[:,0]).max(),np.ptp(nk[:,1])/2; rx_=min(rx_,.085); bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=20,major_radius=1,minor_radius=.3); o=bpy.context.object; o.name=key+'_collar'; a=np.array([v.co for v in o.data.vertices]); r=np.hypot(a[:,0],a[:,1]); th=np.arctan2(a[:,1],a[:,0]); a=np.c_[(rx_+.016+(r-1)*.05)*np.cos(th),(ry_+.012+(r-1)*.05)*np.sin(th),a[:,2]*(.075 if child else .14 if P.get('scarf') else .10)]; o.data.vertices.foreach_set('co',a.astype('f').ravel()); o.data.shade_smooth(); attr(o,'rest',a,'FLOAT_VECTOR'); o.data.materials.append(wool('scarf',P['scarf'],300) if P.get('scarf') else O['coat'].data.materials[0]); o.matrix_basis=Matrix.Translation(cx); on_bone(rig,o,'neck_01'); O['collar']=o
    coat(O['boots'],plain('boots',(.13,.045,.09) if child else (.045,.032,.025),.6,None,.4,30,(.30,.28,.27,1),.4,.5)); su=O['suit']; tx=[q for q in su.data.materials]; tm=wool('trs',(.035,.055,.11) if child else (.03,.03,.036),900); coat(su,tm)
    su.hide_render=True
    if child:   # padded snow boots: rounded foot, light rubber sole, quilted shaft, fleece at the top
        bo=O['boots']; q=bo.modifiers.new('sm','SMOOTH'); q.factor=.6; q.iterations=9; q=bo.modifiers.new('puff','DISPLACE'); q.strength=.013; q.mid_level=0; g=G('snowboot'); zz=g.n('ShaderNodeSeparateXYZ',{0:g.at('rest').outputs['Vector']}).outputs[2]; lo=float(R0['boots'][:,2].min()); g.out(Base_Color=g.mix(g.rng(zz,lo+.014,lo+.017,0.,1.),(.42,.40,.37,1),(.020,.020,.024,1)),Roughness=.55,Normal=g.bump(g.noise(60,4,.65),.3,.003)); coat(bo,bpy.data.materials['snowboot'])
        O['shaft'],_=coat_on(key,b,rig,R0,(.020,.020,.024),.022,.6,0.,'shaft',False,4,True); fz=float(hb['foot_l'].head_local.z); kz=float(hb['calf_l'].head_local.z); zc=fz+.50*(kz-fz)
        for sd,sg in(('l',1),('r',-1)):
            ring=V[body&(np.abs(z-zc)<.016)&(x*sg>.02)]; c0=ring.mean(0); rr=np.hypot(*(ring-c0)[:,:2].T).max()+.016; k=np.random.default_rng(5+sg); m_=7000; a=k.uniform(0,6.28,m_); p2=k.uniform(0,6.28,m_); n_=np.c_[np.cos(a)*np.cos(p2),np.sin(a)*np.cos(p2),np.sin(p2)]; p=c0+np.c_[np.cos(a)*rr,np.sin(a)*rr,0*a]+n_*.007; l=.013*k.uniform(.6,1.2,m_)[:,None]; o=strands(key+'_fl'+sd,np.stack([p,p+n_*l*.5+k.normal(0,.0022,(m_,3)),p+n_*l+k.normal(0,.0035,(m_,3))],1),.0006,wool('fleece',(.62,.58,.50),300)); o.name=key+'_fleece_'+sd; on_bone(rig,o,'calf_'+sd); O['fl'+sd]=o
    sv=R0['suit']; vg=su.vertex_groups.new(name='low'); vg.add(np.nonzero(sv[:,2]<hb['thigh_l'].head_local.z+.01)[0].tolist(),1.,'REPLACE'); q=su.modifiers.new('low','MASK'); q.vertex_group='low'
    gl=H.add_mhclo_asset(f1('clothes/toigo_gloves_short/*.mhclo'),b,asset_type='Clothes',subdiv_levels=1,material_type='MAKESKIN'); gl.name=key+'_gloves'; c=np.empty(len(gl.data.vertices)*3,'f'); gl.data.vertices.foreach_get('co',c); attr(gl,'rest',c,'FLOAT_VECTOR'); coat(gl,wool('glv',(.62,.33,.03) if child else (.03,.026,.024),500)); O['gloves']=gl
    sc=group(b,'scalp'); q=b.data.copy(); nr=np.empty(len(V)*3,'f'); q.vertices.foreach_set('co',V.astype('f').ravel()); q.update(); q.vertex_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3).astype(float); q.calc_loop_triangles(); t=np.empty(len(q.loop_triangles)*3,'i'); q.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); t=t[hd[t].all(1)]; S=[]
    rim=eye[2]+(.022 if child else .030); hc=np.array([0,(ym+yM)/2+.004,rim])
    if child:   # long wavy dark hair, out from under the hat and down over the pack
        M=hairmat((.030,.015,.009),0.); w=sc*(ears<.1)*(z<rim+.03)*(y>ym+.045); bs,ns=sample(V,nr,t,w,17000,rng); s=np.linspace(0,1,16); L0=rng.uniform(.20,.30,len(bs)); th=np.arctan2(bs[:,0],bs[:,1]-hc[1]); lock=np.floor(rng.uniform(0,46,len(bs))); la=rng.uniform(-1.9,1.9,46)[lock.astype(int)]; th=np.where(rng.random(len(bs))<.85,la+rng.normal(0,.05,len(bs)),th); ph=rng.uniform(0,6.28,46)[lock.astype(int)]+rng.normal(0,.35,len(bs)); R1=np.interp(np.abs(th),[0,1.2,1.9],[1,1.,1.]); Zs=bs[:,2][:,None]-L0[:,None]*s; dn=np.clip((bs[:,2][:,None]-Zs)/.10,0,1); rx2=hw+.012+.022*dn+rng.uniform(0,.020,len(bs))[:,None]*(.3+dn); ry2=(yM-ym)/2+.010+.030*dn+rng.uniform(0,.022,len(bs))[:,None]*(.3+dn); wv=.012*np.sin(Zs*70+ph[:,None])*dn; X=np.sin(th)[:,None]*rx2+wv*np.cos(th)[:,None]; Y=hc[1]+np.cos(th)[:,None]*ry2-wv*np.sin(th)[:,None]*.8; e=np.clip(s*7,0,1)[None]; X=bs[:,0][:,None]*(1-e)+X*e; Y=bs[:,1][:,None]*(1-e)+Y*e; o=strands('hair',np.stack([X,Y,Zs],-1),.00009,M); o.name=key+'_hair'; S.append(o)
        S+=knit_hat(key,hc,hw+.006,(yM-ym)/2+.007,.150,(.56,.27,.012),(.86,.52,.045),tilt=-.16)
        O['pack']=backpack(key,rig,(0,float(V[body&(np.abs(x)<.05)&(np.abs(z-hb['spine_03'].head_local.z)<.05)][:,1].max())+.030,float(hb['spine_03'].head_local.z)-.035),(.035,.10,.26),.92)
    elif P['hair']:
        h=P['hair']; w=sc*(ears<.1)
        if P['hat']: w=w*(z<rim+.02)
        bs,ns=sample(V,nr,t,w,h['n'],rng); o=curves('hair',bs,ns,h['l'],.00016,(0,.35,-.55),.5,.25,hairmat(h['col'],h['grey']),rng); o.name=key+'_hair'; S.append(o)
        if P['hat']: S+=knit_hat(key,hc,hw+.006,(yM-ym)/2+.007,.135,tuple(v*.6 for v in P['hat']),P['hat'],False,240,90,-.14)
    [on_head(rig,o) for o in S]
    vgp=b.vertex_groups.new(name='show'); vgp.add(np.nonzero(body&(z>zt-.015)&(np.abs(x)<.12))[0].tolist(),1.,'REPLACE')
    for q in b.modifiers:
        if q.type=='MASK' and q.name.startswith('Hide'): q.vertex_group='show'
        elif q.type=='MASK': q.show_render=q.show_viewport=False
    for q in O['eyes'].data.materials:
        p=next((n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if p: p.inputs['Roughness'].default_value=.08
    rig['eye']=[float(a) for a in eye]; return P,rig,O,eye,top
if __name__=='__main__':
    t0=time.time(); P,rig,O,eye,top=finish(A_[0]); print('built',round(time.time()-t0,1))
    if A_[1]=='test':
        sc=world((300,460),10); H_=float(top); shot(sc,(0,0,H_*.52),H_*2.6,.55,.05,50,A_[2]+'_f.png'); shot(sc,(0,0,H_*.52),H_*2.6,2.75,.12,50,A_[2]+'_b.png'); shot(sc,(0,0,H_*(.13 if A_[0]=="k" else .86)),H_*(.75 if A_[0]=="k" else 1.15),2.5 if A_[0]=='k' else .4,.10,50,A_[2]+'_h.png'); print('done',round(time.time()-t0,1))
    else: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A_[1]))
