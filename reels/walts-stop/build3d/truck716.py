# truck716.py : the green 716 pickup with a yellow plow. it drives towards -x, wheels on z=0. builds once and saves truck716.blend
from yard import *; from cityplow import dirty; import bmesh
AS='/home/user/716-studio-os/reels/snow-day-3d/assets/'
def build():
    old=set(bpy.data.objects); grn=dirty('paint716',(.010,.150,.030),.26,-.10,.95); grn.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.8; grn.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.08
    blk=solid('tblk7',(.014,.015,.017),.55); rub=dirty('rub7',(.012,.012,.013),.85,-1.2,.3); chrome=solid('chrome7',(.62,.64,.66),.16,Metallic=1.); st=solid('steel7',(.32,.33,.35),.4,Metallic=.85); seat=solid('seat7',(.045,.045,.05),.85); wht=solid('white7',(.80,.81,.80),.45); red=glow('tail7',(.55,.0,.0),.55); head=glow('head7',(1.,.90,.72),26); amb=glow('mark7',(1.,.25,.005),1.6)
    gls=bpy.data.materials.new('glass7'); N,b=pr(gls); b.inputs['Base Color'].default_value=(.75,.85,.85,1); b.inputs['Roughness'].default_value=.02; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.12; b.inputs['Specular IOR Level'].default_value=.9
    def clean(o,ang=32):
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=R(ang)); return o
    def cut(o,cs,op='DIFFERENCE'):
        for c in cs:
            m=o.modifiers.new('c','BOOLEAN'); m.object=c; m.operation=op; m.solver='EXACT'; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(c)
        return clean(o)
    def cyl(r,d,loc,rot,m,n=48,bev=.01):
        bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=loc,rotation=rot); o=bpy.context.object
        if m: o.data.materials.append(m)
        o.data.shade_smooth()
        if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
        return o
    def tube(k,pts,r,m):
        c=bpy.data.curves.new(k,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts): q.co=(*p,1)
        o=bpy.data.objects.new(k,c); sc.collection.objects.link(o); c.materials.append(m); return o
    # one ring of the body: from the rocker up the side, over the shoulder and across the top
    def ring(W,z0,z1,cr=.02,ns=14,nr=6,nt=8):
        P=[]; r=.055
        for i in range(ns+1):
            s=i/ns; z=z0+(z1-r-z0)*s; y=W*(.925+.075*math.sin(min(1,s*1.55)*math.pi/2)-.030*max(0,(s-.62)/.38)**1.6)+(.010 if .60<s<.70 else 0)*W; P.append((y,z))
        y0=P[-1][0]
        for i in range(1,nr+1): a=i/nr*math.pi/2; P.append((y0-r*(1-math.cos(a)),z1-r+r*math.sin(a)))
        y1=P[-1][0]
        for i in range(1,nt+1): u=i/nt; P.append((y1*(1-u),z1+cr*math.sin(u*math.pi/2)))
        return P+[(-y,z) for y,z in P[-2::-1]]
    def loft(k,stn,m):
        n=len(stn[0][1]); vs=[(x+dx(y,z) if dx else x,y,z) for x,rg,dx in stn for y,z in rg]; fs=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(stn)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple(range((len(stn)-1)*n,len(stn)*n))]; return clean(mesh(k,vs,fs,m))
    FX,RX=-1.86,1.78; FL=-2.72
    def top(x): return float(np.interp(x,[-2.75,-2.66,-2.5,-1.9,-1.15,-.9,.8],[1.06,1.145,1.18,1.225,1.275,1.30,1.31]))
    def wid(x): u=np.clip((x-FL)/.42,0,1); return .985*float((1-(1-u)**2.6)**.5*.26+.74) if x<FL+.42 else .985
    xs=[FL,FL+.012,FL+.035,FL+.07,FL+.12,FL+.19,FL+.28,FL+.38,FL+.5]+list(np.arange(-2.1,.79,.12))+[.78]
    front=loft('front',[(x,ring(wid(x),.50 if x>-2.55 else .62,top(x),.045 if x<-1.0 else .01),None) for x in xs],grn)
    arch=lambda x,r=.475: cyl(r,2.6,(x,0,.43),(math.pi/2,0,0),None,72,0)
    gap=lambda x,z0,z1,w=.008: [box('g',x-w/2,x+w/2,s*1.0-.10,s*1.0+.10,z0,z1,None,0) if 0 else mesh('g',[(a,y,z) for a in(x-w/2,x+w/2) for y in((.955,1.1) if s>0 else(-1.1,-.955)) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],None) for s in(-1,1)]
    bx=lambda x0,x1,y0,y1,z0,z1: mesh('c',[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],None)
    for o_ in(): pass
    def cbox(*a): o=bx(*a); return clean(o)
    cuts=[arch(FX),cbox(-1.08,.70,-.90,.90,.72,1.6)]+[clean(c) for x,z0,z1 in((-1.02,.56,1.6),(.44,.56,1.6)) for c in gap(x,z0,z1)]+[cbox(-1.02,.44,s-.06 if s>0 else s-.10,s+.10 if s>0 else s+.06,.556,.564) for s in(-1,1)]+[cbox(-2.60,-1.12,s*.80-.004,s*.80+.004,1.10,1.4) for s in(-1,1)]+[cbox(FL-.1,FL+.045,-.62,.62,.80,1.045)]
    cut(front,cuts)
    # bed
    xs=[.815,.83,.86]+list(np.arange(.95,2.7,.12))+[2.70,2.735,2.75]
    bed=loft('bed',[(x,ring(.985 if x<2.72 else .975,.52,1.335 if x<2.72 else 1.325,.0),None) for x in xs],grn); cut(bed,[arch(RX),cbox(.90,2.68,-.80,.80,.80,1.6)]+[cbox(2.735,2.9,-.80,.80,.78,.79)]+[cbox(2.74,2.9,s*.80-.004,s*.80+.004,.70,1.4) for s in(-1,1)])
    # glasshouse: rounded outlines stacked from the belt to the roof
    def outl(x0,x1,w,z,n=96,e=5.5):
        P=[]
        for i in range(n):
            a=i/n*2*math.pi; c,s=math.cos(a),math.sin(a); P.append(((x0+x1)/2+(x1-x0)/2*math.copysign(abs(c)**(2/e),c),w*math.copysign(abs(s)**(2/e),s),z))
        return P
    def cabin(k,ins,m,z0=1.27):
        L=[]
        for z in np.r_[np.linspace(z0,1.80,8),1.84,1.875,1.90,1.918,1.928]:
            u=(z-1.27)/.55; r=max(0,(z-1.80)/.13); x0=-1.10+.70*u+.30*r**2.2; x1=.72-.09*u-.16*r**2.2; w=.93-.165*u-.13*r**2.4; L.append(outl(x0+ins,x1-ins,w-ins,z-(ins if z>1.8 else 0)))
        n=len(L[0]); vs=[p for q in L for p in q]; fs=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(L)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple(range((len(L)-1)*n,len(L)*n))]; return clean(mesh(k,vs,fs,m),40)
    cab=cabin('cab',0,grn); inner=cabin('i',.035,None,1.20)
    def prism(poly,y0,y1): n=len(poly); return clean(mesh('p',[(x,y0,z) for x,z in poly]+[(x,y1,z) for x,z in poly],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],None))
    side=[(-.90,1.325),(-.38,1.80),(-.30,1.825),(.30,1.825),(.355,1.79),(.385,1.36),(.36,1.325)]
    ws=clean(mesh('p',[(x+d,y,z) for d in(-.30,.30) for x,y,z in((-1.03,-.80,1.33),(-1.03,.80,1.33),(-.50,.665,1.79),(-.50,-.665,1.79))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],None)); rw=cbox(.45,.9,-.66,.66,1.40,1.77)
    glass=cabin('glass',.012,gls); inn2=cabin('i2',.018,None,1.20); cut(glass,[inn2]); cut(cab,[inner,prism(side,-1.2,1.2),ws,rw])
    for s in(-1,1): # black trim round the side glass and a belt strip
        box('belt',-.98,.42,s*.905-.012,s*.905+.012,1.300,1.318,blk,.004); box('pill',.385,.40,s*.80-.09,s*.80+.09,1.33,1.80,blk,.002)
    # front end
    box('grb',FL+.03,FL+.06,-.63,.63,.79,1.05,blk,.01)
    for i in range(4): box('grille',FL-.012,FL+.03,-.60,.60,.822+i*.058,.846+i*.058,chrome if i in(0,3) else st,.008)
    for y in(-.30,0,.30): box('grv',FL+.0,FL+.03,y-.012,y+.012,.80,1.04,st,.005)
    box('bumper',FL-.10,FL+.16,-.965,.965,.52,.74,chrome,.045); box('bumpg',FL-.105,FL-.09,-.42,.42,.56,.69,blk,.01)
    for s in(-1,1):
        box('lamph',FL-.004,FL+.16,s*.76-.135,s*.76+.135,.86,1.045,blk,.03); box('lamp',FL-.022,FL+.02,s*.755-.115,s*.755+.115,.905,1.03,head,.02); box('ind',FL-.018,FL+.02,s*.755-.115,s*.755+.115,.872,.896,amb,.008); light('SPOT',(FL-.08,s*.755,.97),(1.,.88,.68),900,.09,(-12,s*.9,-.1),62)
        # plow lamps on stalks
        tube('stalk',[(FL-.02,s*.52,.74),(FL-.12,s*.56,1.10),(FL-.10,s*.60,1.24)],.018,blk); box('plamp',FL-.18,FL-.04,s*.60-.105,s*.60+.105,1.22,1.37,blk,.03); box('plens',FL-.19,FL-.175,s*.60-.085,s*.60+.085,1.24,1.35,head,.01)
        # flares, mirrors, handles, tail lamps, mud flaps
        for x in(FX,RX): tube('flare',[(x+math.cos(a)*.485,s*.985,.43+math.sin(a)*.485) for a in np.linspace(R(-3),R(183),40)],.022,blk)
        box('mir',-.86,-.74,s*1.17-.10,s*1.17+.10,1.36,1.62,blk,.035); box('mirg',-.742,-.736,s*1.17-.08,s*1.17+.08,1.385,1.595,solid('mirglass',(.6,.7,.8),.03,Metallic=1.),.004); tube('mira',[(-.80,s*.90,1.36),(-.80,s*1.08,1.42)],.018,blk); tube('mira',[(-.80,s*.86,1.52),(-.80,s*1.08,1.54)],.014,blk)
        box('hand',.18,.36,s*.995-.010,s*.995+.024,1.135,1.165,blk,.010); box('tail',2.66,2.765,s*.90-.075,s*.90+.095 if s>0 else s*.90+.075,.98,1.26,red,.02) if s>0 else box('tail',2.66,2.765,-.995,-.825,.98,1.26,red,.02)
        box('flap',2.26,2.275,s*.86-.15,s*.86+.15,.22,.62,blk,.004); box('rock',-1.32,1.28,s*.93-.04,s*.93+.04,.44,.52,blk,.02); box('wiper',0,0.001,0,.001,0,.001,blk,0)
        # sign on the door, number along the bed
        for k_,im_,w_,h_,x_,z_ in(('doorsign','logo.png',.60,.60*.795,-.30,.985),):
            y_=s*1.0015; v_=[(x_+w_/2*a*s*1,y_,z_+h_/2*c_) for a,c_ in((-1,-1),(1,-1),(1,1),(-1,1))]; o=mesh(k_,v_,[(0,1,2,3)],None); uv=o.data.uv_layers.new(name='u'); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]
            [setattr(uv.data[i],'uv',q) for i,q in enumerate(((1,0),(0,0),(0,1),(1,1)))]
            o.data.materials.append(DEC)
        cu=bpy.data.curves.new('num','FONT'); cu.body='(716) 466-9969'; cu.align_x='CENTER'; cu.size=.155; cu.extrude=.0008; cu.font=bpy.data.fonts.load(AS+'Geist-800.ttf',check_existing=True); t=bpy.data.objects.new('num',cu); sc.collection.objects.link(t); t.location=(1.78,s*.9945,1.135); t.rotation_euler=(math.pi/2,0,0 if s<0 else math.pi); cu.materials.append(wht)
    box('tg',2.735,2.752,-.78,.78,.80,1.30,grn,.006); cu=bpy.data.curves.new('tgt','FONT'); cu.body='716 LAWN CARE'; cu.align_x='CENTER'; cu.size=.16; cu.extrude=.0008; cu.font=bpy.data.fonts.load(AS+'Geist-800.ttf',check_existing=True); t=bpy.data.objects.new('tgt',cu); sc.collection.objects.link(t); t.location=(2.756,0,1.03); t.rotation_euler=(math.pi/2,0,math.pi/2); cu.materials.append(wht)
    box('rbump',2.74,2.92,-.96,.96,.50,.66,chrome,.03); box('plate',2.921,2.926,-.15,.15,.54,.63,wht,.004); box('chas',-2.6,2.7,-.42,.42,.36,.56,blk,.02)
    for x in(FX,RX): cyl(.05,1.6,(x,0,.41),(math.pi/2,0,0),blk); cyl(.13,.24,(x,0,.40),(0,math.pi/2,0),blk); box('well',x-.50,x+.50,-.66,.66,.45,.98,blk,.05)
    # salt spreader in the bed
    vs=[]; H=[(1.05,2.55,.62,1.62),(1.05,2.55,.62,1.48),(1.40,2.35,.24,1.02)]
    for x0,x1,w,z in H: vs+=[(x0,-w,z),(x1,-w,z),(x1,w,z),(x0,w,z)]
    clean(mesh('hopper',vs,[(a*4+i,a*4+(i+1)%4,(a+1)*4+(i+1)%4,(a+1)*4+i) for a in(0,1) for i in range(4)]+[(3,2,1,0),(8,9,10,11)],solid('hop',(.70,.40,.01),.45))); lump('hopsnow',1.07,2.53,-.60,.60,1.60,.13,SNOW,18); box('hopf',1.02,2.58,-.65,-.61,1.56,1.64,blk,.01); box('hopf',1.02,2.58,.61,.65,1.56,1.64,blk,.01); cyl(.20,.03,(2.98,0,.72),(0,0,0),st); box('chute',2.80,3.02,-.12,.12,.76,1.06,blk,.03)
    # light bar
    box('lbb',-.20,.08,-.46,.46,1.925,1.95,blk,.01); BM=glow('bar7',(1.,.22,.003),1.); [box('lbl',-.17,.05,y-.13,y+.13,1.95,2.05,BM,.03) for y in(-.32,.32)]; box('lbm',-.17,.05,-.17,.17,1.95,2.04,blk,.02); lb=light('POINT',(-.06,0,2.30),(1.,.42,.06),0,.14); lb.name='bar7L'
    # inside the cab
    box('dash',-1.06,-.62,-.86,.86,1.02,1.27,blk,.06); box('bench',-.22,.36,-.82,.82,.80,.98,seat,.05); [box('back',.30,.46,y-.30,y+.30,.95,1.44,seat,.06) for y in(-.42,.42)]; [box('hrest',.34,.44,y-.13,y+.13,1.48,1.64,seat,.04) for y in(-.42,.42)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.185,minor_radius=.014,location=(-.55,-.42,1.20),rotation=(0,R(-62),0)); bpy.context.object.data.materials.append(blk); gp=box('gauge',-.655,-.645,-.56,-.28,1.13,1.21,glow('gauge7',(.55,.85,1.),2.2),.004); dl=light('POINT',(-.56,-.42,1.17),(.55,.80,1.),0.9,.05); dl.name='dash7L'; box('mirin',-.60,-.575,-.12,.12,1.66,1.73,blk,.01)
    # wheels
    for x in(FX,RX):
        for g in(-1,1):
            E=bpy.data.objects.new('wheel7',None); sc.collection.objects.link(E); E.location=(x,g*.835,.41); P=[cyl(.41,.27,(0,0,0),(math.pi/2,0,0),rub,64,.045),cyl(.245,.282,(0,0,0),(math.pi/2,0,0),st,48,.02),cyl(.205,.262,(0,g*.012,0),(math.pi/2,0,0),blk,48,.01),cyl(.065,.30,(0,g*.004,0),(math.pi/2,0,0),st,24,.01)]
            for i in range(30): a=i*2*math.pi/30; o=box('lug',-.032,.032,-.128,-.012,-.012,.012,rub,.005); o.location=(math.cos(a)*.411,0,math.sin(a)*.411); o.rotation_euler=(0,math.pi/2-a,0); P.append(o); a+=math.pi/30; o=box('lug',-.032,.032,.012,.128,-.012,.012,rub,.005); o.location=(math.cos(a)*.411,0,math.sin(a)*.411); o.rotation_euler=(0,math.pi/2-a,0); P.append(o)
            for i in range(8): a=i*2*math.pi/8; o=box('spoke',.05,.225,g*.128-.012,g*.128+.012,-.026,.026,st,.010); o.rotation_euler=(0,a,0); P.append(o); P.append(cyl(.012,.29,(math.cos(a+.39)*.10,0,math.sin(a+.39)*.10),(math.pi/2,0,0),st,8,0))
            for o in P: o.parent=E
    # the plow: yellow, hollow, our name on it
    B=bpy.data.objects.new('blade7',None); sc.collection.objects.link(B); Wb,Rb=2.45,.52; na,nx=20,16; vs=[]; uvs=[]
    for j in range(na+1):
        a=R(-50+112*j/na)
        for i in range(nx+1): u=i/nx; vs.append((Rb*math.cos(a)-.42,(u-.5)*Wb,.44+Rb*math.sin(a)*.93)); uvs.append((u,j/na))
    bl=mesh('mold7',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(na) for i in range(nx)],None,True); L_=bl.data.uv_layers.new(name='u'); [setattr(L_.data[l.index],'uv',(1-uvs[l.vertex_index][0],uvs[l.vertex_index][1])) for l in bl.data.loops]
    ym=dirty('yellow7',(.80,.46,.008),.38,-1.3,.55); N=ym.node_tree; t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(AS+'blade.png'); mx=next(n for n in N.nodes if n.type=='MIX'); q=N.nodes.new('ShaderNodeUVMap'); q.uv_map='u'; N.links.new(q.outputs[0],t.inputs[0]); N.links.new(t.outputs[0],mx.inputs[6]); bl.data.materials.append(ym); y2=dirty('yellow7b',(.80,.46,.008),.38,-1.3,.55); q=bl.modifiers.new('s','SOLIDIFY'); q.thickness=.022; ps=[bl,box('edge7',-.115,-.085,-Wb/2,Wb/2,.005,.14,st,.006)]+[box('rib7',.085,.15,y-.02,y+.02,.10,.86,y2,.008) for y in(-1.0,-.5,0,.5,1.0)]+[box('push7',.10,.78,g*.34-.04,g*.34+.04,.34,.44,blk,.01) for g in(-1,1)]+[box('spr',.12,.62,g*.18-.03,g*.18+.03,.62,.68,chrome,.02) for g in(-1,1)]+[tube('mark7t',[(-.02,g*1.20,.86),(-.02,g*1.205,1.30)],.009,blk) for g in(-1,1)]+[cyl(.028,.09,(-.02,g*1.205,1.33),(0,0,0),glow('flag7',(1.,.30,.02),.8),16) for g in(-1,1)]
    for o in ps: o.parent=B
    B.location=(-3.30,0,.01)
    root=bpy.data.objects.new('Truck716',None); sc.collection.objects.link(root); new=[o for o in bpy.data.objects if o not in old and o is not root]
    for o in new:
        if o.parent is None: o.parent=root
    settle(grn,.72,.98,.33,9); settle(bpy.data.materials['tblk7'],.6,.95,.30,14); return root
def decal():
    global DEC
    DEC=bpy.data.materials.new('decal7'); N,b=pr(DEC); L=N.links.new; t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(AS+'logo.png'); x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(.82,.83,.80,1); L(t.outputs[0],x.inputs[7]); L(t.outputs[1],x.inputs[0]); L(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.35
def load():
    """returns root, blade, wheels, beacon light, beacon strength input, dash light, all objects"""
    with bpy.data.libraries.load(D+'truck716.blend') as (a,b): b.objects=list(a.objects)
    new=[o for o in b.objects if o]; [sc.collection.objects.link(o) for o in new if o.name not in sc.collection.objects]; g=lambda n:next(o for o in new if o.name.startswith(n)); m=next(o for o in new if o.name.startswith('lbl')).data.materials[0]
    return g('Truck716'),g('blade7'),[o for o in new if o.name.startswith('wheel7')],g('bar7L'),m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],g('dash7L'),new
if __name__=='__main__' and len(sys.argv)>1: [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; decal(); build(); bpy.ops.wm.save_as_mainfile(filepath=D+'truck716.blend')
elif __name__=='__main__':
    import time; T0=time.time(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; decal(); build(); bpy.ops.wm.save_as_mainfile(filepath=D+'truck716.blend'); print('built',round(time.time()-T0,1)); bpy.data.materials['bar7'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5; bpy.data.objects['bar7L'].data.energy=60
    sky(.30); mesh('fl',[(-30,-20,0),(30,-20,0),(30,20,0),(-30,20,0)],[(0,1,2,3)],SNOW); light('AREA',(-7,-8,6),(.7,.82,1.),900,5,(0,0,1)); light('AREA',(6,-7,5),(1.,.78,.55),600,4,(0,0,1))
    c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); sc.camera=k; sc.render.engine='CYCLES'; sc.cycles.samples=14; sc.cycles.use_denoising=True; sc.render.resolution_x=900; sc.render.resolution_y=560; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    for i,(p,a,f) in enumerate((((-7.2,-6.4,1.7),(-.35,0,.95),45),((.3,-8.2,1.5),(-.3,0,1.0),42),((7.0,-5.2,2.3),(.3,0,.9),45))): k.location=p; k.rotation_euler=(V(a)-V(p)).to_track_quat('-Z','Y').to_euler(); c.lens=f; sc.render.filepath=D+'tk%d.png'%i; bpy.ops.render.render(write_still=True)
    print(time.time()-T0)
