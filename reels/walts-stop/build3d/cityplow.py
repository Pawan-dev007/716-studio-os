# cityplow.py : a big municipal dump truck with a front blade. it drives towards -x, wheels on z=0, near side is -y
from yard import *
def dirty(k,c,r=.42,lo=.55,hi=1.9):
    m=bpy.data.materials.new(k); N,b=pr(m); L=N.links.new; b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=.25; tc=N.nodes.new('ShaderNodeTexCoord'); s=N.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3.2; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.68; mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.5,1,1.3); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector'])
    h=N.nodes.new('ShaderNodeMapRange'); h.inputs[1].default_value=lo; h.inputs[2].default_value=hi; h.inputs[3].default_value=.42; h.inputs[4].default_value=-.22; L(s.outputs[2],h.inputs[0]); a=N.nodes.new('ShaderNodeMath'); L(h.outputs[0],a.inputs[0]); L(n.outputs[0],a.inputs[1]); g=N.nodes.new('ShaderNodeMapRange'); g.inputs[1].default_value=.46; g.inputs[2].default_value=.85; L(a.outputs[0],g.inputs[0]); x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; L(g.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*c,1); x.inputs[7].default_value=(.20,.19,.185,1); L(x.outputs[2],b.inputs['Base Color']); return m
def plow():
    old=set(bpy.data.objects); org=dirty('orange',(.80,.17,.012)); blk=solid('tblk',(.018,.019,.021),.6); rub=dirty('rub',(.012,.012,.013),.85,-1.4,.25); gls=solid('tglass',(.012,.020,.028),.06,Coat_Weight=.5); st=solid('steel',(.30,.31,.33),.35,Metallic=.8); red=glow('tailr',(1.,.02,.01),6); hl=glow('headl',(1.,.86,.62),38); amb=glow('ambl',(1.,.30,.01),4); gr_=solid('grey',(.16,.165,.17),.6)
    def cyl(r,d,loc,rot,m,n=48,bev=0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=loc,rotation=rot); o=bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); q=o.modifiers.new('b','BEVEL'); q.width=bev or .012; q.segments=3; return o
    def slab(k,prof,y0,y1,m,bev=.04):   # side outline (x,z) pushed across the width
        n=len(prof); o=mesh(k,[(x,y0,z) for x,z in prof]+[(x,y1,z) for x,z in prof],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m); import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=4; q.limit_method='ANGLE'; o.data.shade_smooth(); w=o.modifiers.new('w','WEIGHTED_NORMAL'); return o
    box('rails',-3.7,4.2,-.45,.45,.72,.98,blk,.02)
    slab('hood',[(-3.95,.95),(-3.98,1.55),(-3.80,1.76),(-2.05,1.98),(-2.05,.95)],-.92,.92,org,.07); box('grille',-4.03,-3.9,-.55,.55,1.02,1.56,blk); [box('bar',-4.06,-4.0,-.52,.52,1.08+i*.11,1.12+i*.11,st,.008) for i in range(5)]; box('bump',-4.22,-3.95,-1.15,1.15,.62,.90,blk,.04)
    slab('cab',[(-2.15,.85),(-2.15,1.98),(-1.72,2.88),(-.42,2.92),(-.36,.85)],-1.13,1.13,org,.08); mesh('ws',[(-2.150,-.98,2.03),(-2.150,.98,2.03),(-1.775,.93,2.81),(-1.775,-.93,2.81)],[(0,1,2,3)],gls); box('visor',-2.10,-1.70,-1.0,1.0,2.84,2.90,blk,.02)
    for g in(-1,1):
        y=g*1.135; q=[(-1.90,2.02),(-1.56,2.72),(-.62,2.74),(-.60,2.02)]; mesh('sw',[(a,y+g*.004,b) for a,b in q],[(0,1,2,3)],gls); box('doorline',-.53,-.515,y-.004,y+.004,1.0,2.8,blk,0); box('hand',-.78,-.62,y-.01,y+.03,1.80,1.84,blk,.01); box('step',-1.9,-.6,g*1.05-.12,g*1.05+.12,.62,.70,st,.02); box('fend',-3.35,-2.0,g*1.0-.20,g*1.0+.20,1.10,1.20,org,.05); box('fend2',-3.45,-3.28,g*1.0-.20,g*1.0+.20,.80,1.16,org,.05); box('mir',-2.32,-2.22,g*1.36-.12,g*1.36+.12,1.95,2.45,blk,.03); box('mira',-2.30,-2.15,min(g*1.1,g*1.36),max(g*1.1,g*1.36),2.42,2.46,blk,.01); box('tank',-.30,.75,g*.86-.20,g*.86+.20,.58,1.02,st,.10)
        box('lampstalk',-3.3,-3.25,g*.75-.03,g*.75+.03,1.75,2.05,blk,.01); box('lampbox',-3.42,-3.2,g*.75-.17,g*.75+.17,2.0,2.24,blk,.04); box('lampface',-3.435,-3.42,g*.75-.13,g*.75+.13,2.04,2.20,hl,.01); box('lowlamp',-4.02,-3.97,g*.74-.12,g*.74+.12,1.22,1.40,hl,.02); light('SPOT',(-3.50,g*.75,2.12),(1.,.84,.60),2600,.10,(-14,g*.75-.0,-.4),52)
        box('tail',4.52,4.56,g*1.0-.09,g*1.0+.09,1.02,1.30,red,.01); box('mark',4.0,4.10,g*1.225-.02,g*1.225+.02,1.32,1.38,amb,.01); box('mark',.05,.15,g*1.225-.02,g*1.225+.02,1.32,1.38,amb,.01); box('flap',3.75,3.78,g*.98-.26,g*.98+.26,.22,.85,blk,.01)
    # dump box
    slab('bed',[(-.15,1.18),(-.22,2.62),(4.38,2.62),(4.50,1.18)],-1.20,1.20,org,.05); lump('salt',-.05,4.25,-1.06,1.06,2.58,.36,SNOW,26); box('cabguard',-.95,-.12,-1.12,1.12,2.98,3.05,org,.03); box('rim',-.26,4.44,-1.25,-1.17,2.54,2.66,org,.02); box('rim',-.26,4.44,1.17,1.25,2.54,2.66,org,.02)
    for g in(-1,1):
        for i in range(7): box('rib',.10+i*.66,.20+i*.66,g*1.23-.045,g*1.23+.045,1.20,2.56,org,.02)
        box('rail',-.18,4.46,g*1.22-.05,g*1.22+.05,1.16,1.28,org,.02)
    box('sander',4.45,5.0,-.95,.95,.80,1.35,gr_,.05); cyl(.26,.08,(4.8,0,.52),(0,0,0),st)
    for x in(-2.70,1.95,3.15):
        for g in(-1,1):
            for w in((.98,) if x<0 else(.98,.68)):
                E=bpy.data.objects.new('wheel',None); sc.collection.objects.link(E); E.location=(x,g*w,.52); P=[cyl(.52,.27,(0,0,0),(math.pi/2,0,0),rub,56,.05),cyl(.30,.285,(0,0,0),(math.pi/2,0,0),gr_,40,.03),cyl(.12,.33,(0,0,0),(math.pi/2,0,0),st,24)]
                P+=[box('lug',-.045,.045,-.13,.13,-.016,.016,rub,.006) for _ in range(26)]
                for i,o in enumerate(P[3:]): a=i*2*math.pi/26; o.location=(math.cos(a)*.522,0,math.sin(a)*.522); o.rotation_euler=(0,math.pi/2-a,0)
                P2=[cyl(.022,.30,(math.cos(a)*.20,0,math.sin(a)*.20),(math.pi/2,0,0),st,10) for a in [i*math.pi/4 for i in range(8)]]
                for o in P+P2: o.parent=E
    # blade: hollow, angled so the snow rolls off on the +y side
    B=bpy.data.objects.new('blade',None); sc.collection.objects.link(B); vs=[]; na,nx,Wb,Rb=18,24,3.7,.74
    for j in range(na+1):
        a=R(-52+112*j/na)
        for i in range(nx+1): u=i/nx; vs.append((Rb*math.cos(a)-.62,(u-.5)*Wb,.60+(.86+.22*u)*Rb*math.sin(a)*.95))
    bl=mesh('mold',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(na) for i in range(nx)],dirty('bladeo',(.72,.16,.012),.45,.2,1.6),True); q=bl.modifiers.new('s','SOLIDIFY'); q.thickness=.03; ps=[bl,box('edge',-.22,-.17,-Wb/2,Wb/2,.01,.20,st,.01)]+[box('brib',.10,.20,y-.03,y+.03,.10,1.15,blk,.01) for y in(-1.5,-.75,0,.75,1.5)]+[box('push',.10,1.1,g*.5-.06,g*.5+.06,.40,.55,blk,.02) for g in(-1,1)]+[box('flag',-.02,.0,g*1.82-.012,g*1.82+.012,1.1,2.0,glow('flagm',(1.,.35,.03),.6),0) for g in(-1,1)]
    for o in ps: o.parent=B
    # +y end sits further back
    B.location=(-4.75,0,.03); B.rotation_euler=(0,0,R(-24)); box('hitch',-4.3,-3.9,-.5,.5,.40,.72,blk,.03)
    # beacon on the cab guard
    for y in(-.55,.55): box('bbase',-.72,-.50,y-.14,y+.14,3.05,3.10,blk,.01); box('bcn',-.70,-.52,y-.12,y+.12,3.10,3.24,glow('bcnm',(1.,.30,.01),1),.03)
    lb=light('POINT',(-.6,0,3.7),(1.,.42,.06),0,.15)
    cu=bpy.data.curves.new('num','FONT'); cu.body='STREETS\n14'; cu.align_x='CENTER'; cu.size=.21; cu.space_line=.95; cu.extrude=.002; t=bpy.data.objects.new('num',cu); sc.collection.objects.link(t); t.location=(-1.22,-1.142,1.62); t.rotation_euler=(math.pi/2,0,0); cu.materials.append(solid('wht',(.75,.75,.72),.6))
    root=bpy.data.objects.new('CityPlow',None); sc.collection.objects.link(root); new=[o for o in bpy.data.objects if o not in old and o is not root]
    for o in new:
        if o.parent is None: o.parent=root
    [settle(m,.5,.95,.36,9) for m in(org,)]
    return root,[o for o in new if o.name.startswith('wheel')],lb,bpy.data.materials['bcnm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],new
if __name__=='__main__':
    import time; T0=time.time(); r,w,lb,be,new=plow(); lb.data.energy=300; be.default_value=14; sky(.30); mesh('fl',[(-30,-20,0),(30,-20,0),(30,20,0),(-30,20,0)],[(0,1,2,3)],SNOW); light('AREA',(-9,-10,8),(.6,.75,1.),1800,6,(0,0,1)); light('AREA',(5,-9,6),(1.,.75,.5),900,4,(0,0,1))
    c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); sc.camera=k; k.location=(-9.5,-8.5,2.0); k.rotation_euler=(V((-.2,0,1.4))-k.location).to_track_quat('-Z','Y').to_euler(); c.lens=42; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.render.resolution_x=1100; sc.render.resolution_y=620; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.filepath=D+'cp.png'; bpy.ops.render.render(write_still=True); print(time.time()-T0)
