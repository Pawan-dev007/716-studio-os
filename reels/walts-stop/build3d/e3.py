# e3.py SHOT out w h samples first last [step] : episode 3. shots s1a s1b s2 s3 s3m s4 s5
from stop import *
shot,out,W_,H_,sp,F0,F1,STEP=args(); full=shot in('s2','s5')
W=young(); B=Bus(RIDERS); seat_walt(W,B); B.E.location=(0,0,.80); Z0=.80; cam=camera(26,2.8); settings(W_,H_,sp,.45); sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=12
SG=float(os.environ.get('SG','-1')); OFF=V((-.004,-.074,-.012))
inside=lambda:setattr(cam,'parent',B.E)
def riders(t,look=lambda r:(4,0,0),lean=3): [r.sit(t,look(r),lean) for r in B.R]
def bmp(t,k=1.): B.E.rotation_euler=(R(.16*k*math.sin(t*5.1)),R(.22*k*math.sin(t*3.7+.6)),0); return .006*k*(math.sin(t*16)+.7*math.sin(t*27+1))
if shot in('s1a','s1b'):
    city(-10,75,lamps=(-4,11,26,41,56,70),lp=300); sky(.17); sn=Blow(5200,((-9,-26,.3),(9,8,8)),(2.2,-.5,-1.6),(.005,.013)); inside(); V0=6.6; k1=light('AREA',(-.35,-1.05,1.75),(.55,.70,1.),7,.45,(.64,-.05,1.35)); k2=light('AREA',(.15,.40,2.02),(1.,.78,.52),9,.35,(.64,0,1.3)); [setattr(q,'parent',B.E) for q in(k1,k2)]; [setattr(q,'visible_camera',False) for q in(k1,k2)]
    if shot=='s1a': cam.data.lens=22; [setattr(o,'hide_render',True) for o in B.new if o.name.startswith('pole') and abs(o.data.splines[0].bezier_points[0].co.y-.10)<.02 or o.name.startswith('door rail')]
    else: cam.data.lens=38; cam.data.dof.aperture_fstop=1.8
    def pose(f,t):
        T_=t+(0 if shot=='s1a' else 62/24); Y=58-V0*T_; z=bmp(T_); B.E.location=(0,Y,Z0+z); st=5*math.sin(T_*1.3)+2*math.sin(T_*2.9); B.wipe(T_+.2); B.spin(R(st)); riders(T_); sn.at(T_,(0,-V0,0),inbus(Y),(0,Y,0))
        if shot=='s1a': u=t/2.6; aim(cam,(-.56+.05*u,.46-.05*u,1.56),(.44,-.19,1.29),(.6,-.1,1.4)); g=drive(W,T_,look=(3*math.sin(T_*1.1),0),steer=st,face=dict(smile=.05,blink=0) if 0 else dict(smile=.05,shut=blink(T_,[1.55])))
        else:
            q=float(smooth(.55,.95,t)-smooth(1.55,1.95,t)); u=t/2.4; aim(cam,(-.20+.03*u,-1.00+.05*u,1.42),(.60,.02,1.40),(.60,-.12,1.45)); g=drive(W,T_,look=(-14*q,-10*q),steer=st,face=dict(smile=.10+.32*float(smooth(1.2,2.0,t)),up=.25*q,shut=blink(T_,[3.1,4.55])))
        return g
elif shot=='s2':
    city(-9,62,lamps=(5.6,24,40,56),lp=300,front=.18); stopsign(); shelter(); sky(.24); sn=Blow(6500,((-9,-8,0),(9,26,7)),(6.2,-1.0,-1.5),(.004,.011),em=.12); cam.data.lens=27; cam.data.dof.aperture_fstop=4; B.aim_mirror((.62,-.35,1.45),(0,2.6,1.1))
    def pose(f,t):
        v0,ts=8.2,4.15; u=min(t,ts); Y=v0*ts/2-(v0*u-v0*u*u/(2*ts)); dive=.7*float(smooth(ts-1.2,ts-.1,t)-smooth(ts,ts+.35,t)); B.E.location=(0,Y,Z0+bmp(t,.7*min(1,Y/4))); B.E.rotation_euler[0]+=R(dive); B.wipe(t+.4); B.spin(0); riders(t); q=float(smooth(2.9,3.6,t)); g=drive(W,t,look=(-34*q,4*q)); sn.at(t,(0,0,0),inbus(Y)); aim(cam,(-2.75,-7.4+.45*t/4.7,1.62),(-2.30,0,1.55),(-3.6,.6,1.3)); return g
elif shot in('s3','s3m'):
    city(-40,20,houses=False,lamps=(-29,-3.4,14),lp=300); stopsign(); sky(.20); sn=Blow(2600,((-7,-20,0),(7,8,6)),(6.2,-1.0,-1.5),(.004,.011)); inside(); B.spin(0)
    if shot=='s3':
        cam.data.lens=40; cam.data.dof.aperture_fstop=2.0; k1=light('AREA',(-.55,-1.0,1.65),(.60,.74,1.),7,.4,(.5,-.1,1.2)); k2=light('AREA',(.05,.35,1.98),(1.,.78,.52),10,.35,(.5,-.2,1.2)); k3=light('AREA',(-.30,-.35,1.55),(1.,.80,.56),2.2,.25,LEV); [(setattr(q,'parent',B.E),setattr(q,'visible_camera',False)) for q in(k1,k2,k3)]
        def pose(f,t):
            # 0-47 "schedule says go": hand on the lever, it starts to give. 47-97 "give her a minute": he lets it go and sits back
            T_=t+20; a=.10*float(smooth(.9,1.7,t))-.10*float(smooth(2.0,2.25,t)); B.doors(0); B.lever.rotation_euler=(R(-34*a),0,0); M=Matrix.Rotation(R(-34*a),3,'X'); grip=LEV+M@V((0,.047,.262))+OFF; ax=M@V((0,.14,.99)); q=float(smooth(2.42,3.15,t)); rest=V((.44,-.33,.60)); up=math.sin(math.pi*q)*.07; p=grip.lerp(rest,q)+V((-.02*math.sin(math.pi*q),0,up)); d=V((-.55,-1.,-.10)).lerp(V((.1,-1.,-.30)),q); s_=ax.lerp(V((-1.,-.15,.25)),q); tap=6*max(0,math.sin(t*9))*(t<1.0)
            l1=float(smooth(.35,.75,t)-smooth(1.25,1.6,t)); l2=float(smooth(2.15,2.6,t)); B.wipe(T_); riders(t); g=drive(W,T_,look=(-26*l2+22*l1*0-10*l1,3+15*l1*.6-4*l2),right=(p,d,s_,78+tap-34*q),bend=(9-9*q,2,-4),face=dict(smile=.22*float(smooth(3.0,3.7,t)),worry=.30*(1-l2),press=.25*l1,shut=blink(t,[.95,2.35]),wince=0)); g['R']=0 if abs(g.get('R',0))<.17 else g['R']; sn.at(T_,(0,0,0),inbus(0)); fo=float(smooth(1.98,2.45,t)); fp=V((.26,-.60,.98)).lerp(V((.60,-.12,1.45)),fo); u=t/4; aim(cam,(-.47+.03*u,-1.04+.03*u,1.27),(.47+.04*fo,-.32+.13*fo,1.17+.05*u),fp); return g
    else:
        [setattr(o,'hide_render',True) for o in B.new if o.name.startswith(('stuck','mstem'))]; cam.data.lens=62; cam.data.dof.aperture_fstop=11; k=light('AREA',(0,.75,2.0),(1.,.84,.62),16,.9,(0,2.6,1.0)); k.parent=B.E; k.visible_camera=False; k.visible_glossy=False
        def pose(f,t):
            T_=t+22; B.wipe(T_); eye=(.42,-.33,1.60); B.aim_mirror(eye,(.03,2.6,1.13)); L_={0:.10,1:.40,2:.0,3:.62,4:.85}; riders(t,lambda r:(lambda i,q:(8-15*q,(1-q)*(18 if r.X<0 else -22)+q*(-r.X*9),0))(B.R.index(r),float(smooth(L_[B.R.index(r)],L_[B.R.index(r)]+.45,t))),2); g=drive(W,T_,look=(0,-10)); sn.at(T_,(0,0,0),inbus(0)); u=t/2.1; aim(cam,(.42-.02*u,-.33-.05*u,1.60+.01*u),(.205,-1.16,1.885),MIR); return g
elif shot=='s4':
    city(-75,12,lamps=(-66,-48,-31,-14,-3.4),lp=210); sky(.27); sn=Blow(5200,((-10,-46,0),(10,1,8)),(6.2,-.4,-1.5),(.004,.012),em=.12); inside(); cam.data.lens=76; cam.data.dof.aperture_fstop=2.0; K=Girl(-3.4,-40); [setattr(o,'hide_render',True) for o in B.new if o.name.startswith(('fbox','fbtop','fslot','ghost'))]; w1=light('SPOT',(-3.0,-19,6.4),(1.,.70,.38),2600,.2,(-3.4,-25,0),80)
    for o in K.obs:
        if o.name.startswith(('k_hat','k_bob')): q=o.data.materials[0].node_tree; b_=q.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value=(1.,.50,.02,1); b_.inputs['Emission Strength'].default_value=.22
    def pose(f,t):
        T_=t+25; B.wipe(t+.15); B.spin(0); riders(t); q=float(smooth(.7,1.3,t)); g=drive(W,T_,look=(-6-4*q,-2+5*q),bend=(6+7*q,0,-4*q),face=dict(up=.3)); d=2.75*t; K.run(-3.35+.10*math.sin(t*1.7),-31+d,.09,180+4*math.sin(t*2),d+.2); sn.at(T_,(0,0,0),inbus(0)); u=t/3.1; e=u*u*(3-2*u); aim(cam,(-.24,.55-.22*e,1.50),(-3.30,-31+d,.55-.8+.35),(-3.35,-31+d,.2)); return g
else:
    city(-22,30,lamps=(-19,-4.2,20),lp=260); stopsign(); shelter(); sky(.18); sn=Blow(5200,((-8,-7,0),(5,12,6)),(4.2,-.8,-1.4),(.004,.010),em=.12); cam.data.lens=38; cam.data.dof.aperture_fstop=2.8; K=Girl(-3.4,-4); dl=light('SPOT',(-.55,-.64,2.75),(1.,.80,.50),0,.12,(-2.5,-.75,0),95); l3=light('AREA',(-.35,-1.0,1.95+.8),(1.,.80,.55),5,.3,(.64,0,2.2)); l3.visible_camera=False
    PTH=[(0,(-3.55,-4.35)),(.55,(-3.20,-2.90)),(1.15,(-2.66,-1.38)),(1.8,(-1.60,-.68)),(9,(-1.60,-.68))]; fl=light('AREA',(-6.2,-4.6,3.0),(.62,.74,1.),46,1.6,(-2.4,-1.4,.7)); fl.visible_camera=False
    from math import atan2,degrees
    def path(t):
        ks=PTH; i=max(i for i in range(len(ks)-1) if ks[i][0]<=t); tm=lambda j:(lambda a,b:(np.array(b[1])-a[1])/(b[0]-a[0]))(ks[max(j-1,0)],ks[min(j+1,len(ks)-1)]) if 0<j<len(ks)-2 else ((np.array(ks[1][1])-ks[0][1])/ks[1][0] if j==0 else np.zeros(2)); a,b=ks[i],ks[i+1]; h=b[0]-a[0]; u=(t-a[0])/h
        return (2*u**3-3*u*u+1)*np.array(a[1])+(u**3-2*u*u+u)*h*tm(i)+(-2*u**3+3*u*u)*np.array(b[1])+(u**3-u*u)*h*tm(i+1)
    TT=np.arange(0,2.4,1/240); PP=np.array([path(t) for t in TT]); DD=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PP,axis=0),axis=1))]; BL=K.h['ball_l'][2]; BY=K.h['ball_l'][1]
    def curve(ks,t):   # smooth through the points, no stop at each one
        t=min(max(t,ks[0][0]),ks[-1][0]-1e-6); i=max(i for i in range(len(ks)-1) if ks[i][0]<=t); sl=lambda j:(ks[j+1][1]-ks[j][1])/(ks[j+1][0]-ks[j][0]); tg=lambda j:0. if j in(0,len(ks)-1) or sl(j-1)*sl(j)<=0 else 2*sl(j-1)*sl(j)/(sl(j-1)+sl(j)); h=ks[i+1][0]-ks[i][0]; u=(t-ks[i][0])/h; return (2*u**3-3*u*u+1)*ks[i][1]+(u**3-2*u*u+u)*h*tg(i)+(-2*u**3+3*u*u)*ks[i+1][1]+(u**3-u*u)*h*tg(i+1)
    def climb(t):
        """from standing at the curb up the two steps. world x runs along her forward direction (yaw 90)"""
        x0,y0=-1.60,-.68; g0,s1,s2,s3=.05,Z0-.53,Z0-.265,Z0; FT={'l':[(2.75,x0,g0),(3.25,-1.02,s1),(3.95,-1.02,s1),(4.5,-.40,s3),(9,-.40,s3)],'r':[(3.3,x0,g0),(3.9,-.72,s2),(4.6,-.72,s2),(5.15,-.22,s3),(9,-.22,s3)]}; hx=curve([(2.7,x0),(3.3,-1.43),(3.62,-1.17),(3.92,-1.0),(4.25,-.84),(4.58,-.68),(5.2,-.40),(9,-.40)],t); hz=curve([(2.75,g0),(3.3,g0+.03),(3.62,s1-.055),(3.92,s1+.01),(4.25,s2-.055),(4.58,s2+.02),(4.88,s3-.055),(5.25,s3),(9,s3)],t); F=[]
        for k in 'lr':
            ks=FT[k]; sg=1 if k=='l' else -1; tt=max(t,ks[0][0]); i=max(i for i in range(len(ks)-1) if ks[i][0]<=tt); a,b=ks[i],ks[i+1]; u=(tt-a[0])/(b[0]-a[0]); e=u*u*(3-2*u); mv=abs(b[1]-a[1])>.01; z=a[2]+(b[2]-a[2])*float(smooth(0,.62,u))+(.06*math.sin(math.pi*u)*(1-.4*u) if mv else 0); x=a[1]+(b[1]-a[1])*float(smooth(.12,1,u)); nx=ks[i+1] if not mv and i+1<len(ks) else None; heel=30*float(smooth(.55,1,u)) if (not mv and i<len(ks)-2) else (30*(1-float(smooth(0,.35,u))) if mv else 0); F.append(((sg*.065,-(x-hx)+BY+.02,z-hz+BL),heel,sg*5))
        return hx,y0+.06*float(smooth(2.8,4,t)),hz,F
    def pose(f,t):
        op=float(smooth(1.45,2.35,t)); B.doors(op); dl.data.energy=520*op; B.wipe(t+.6); B.spin(0); see=float(smooth(1.0,1.6,t)); nod=math.sin(math.pi*np.clip((t-2.45)/.55,0,1))**2; push=1-float(smooth(2.7,3.3,t)); M=Matrix.Rotation(R(-34*op),3,'X'); grip=LEV+M@V((0,.047,.262))+OFF; ax=M@V((0,.14,.99))
        riders(t,lambda r:(3,-(24 if r.X>0 else 10)*see,0)); g=drive(W,t+30,look=(SG*52*see,2+7*see+10*nod),bend=(7,3,-10*see),right=(grip,V((-.55,-1.,-.10)),ax,78),face=dict(smile=.80*float(smooth(2.1,2.9,t)),up=.2*see,shut=blink(t+30,[31.2,33.9])))
        if t<2.4 or t<2.7:
            x,y=path(min(t,2.39)); e=.02; a_,b_=path(max(0,min(t,1.5)-e)),path(min(t,1.5)+e); yaw=degrees(atan2(b_[0]-a_[0],-(b_[1]-a_[1]))) if t<1.5 else None; ylast=degrees(atan2(*(lambda q:(q[0],-q[1]))(path(1.52)-path(1.48)))); yaw=yaw if yaw is not None else ylast; k=float(smooth(1.05,1.85,t)); yaw=yaw*(1-k)+90*k; pc=1-float(smooth(1.15,1.78,t)); d=float(np.interp(t,TT,DD)); br=.004*math.sin(t*11)*(1-pc); gk=K.run(x,y,.085-.035*float(smooth(-2.05,-1.7,x)),yaw,d+.10,pc,look=(-6*(1-pc),12*(1-pc),0))
        else:
            hx,y,hz,F=climb(t); u=float(smooth(2.7,3.2,t)); sw=math.sin((t-2.8)*5.2)*u; mv=float(smooth(2.75,3.2,t)-smooth(5.0,5.5,t)); H_,E_=zip(*[K.arm(k,(t-2.8)*5.2+1.57,.32*mv+.04,18+22*mv) for k in 'lr']); K.put(hx,y,hz+SOLE,90); gk=K.pose(hip=(.012*sw,0,-.012-.035*mv),hrot=(8*mv,2*sw,4*sw),bend=(10*mv+1,-2*sw,-6*sw),look=(-6-6*mv,12+6*mv,0),feet=F,hands=list(H_),elbows=list(E_))
        if gk>.02: g=dict(g,girl=float(gk))
        g['R']=0 if abs(g.get('R',0))<.17 else g['R']; kx=K.M[:3,3]; sn.at(t,(0,0,0),lambda c:inbus(0)(c)|(np.linalg.norm(c-np.array([-4.9,-3.1,1.3]),axis=1)<.7)); u=float(smooth(0,5.6,t)); aim(cam,(-5.05+.75*u,-3.25+.55*u,1.18+.12*u),(-1.60+.35*u,-.72+.10*u,1.42+.14*u),(max(-2.6,kx[0]),kx[1],1.)); return g
if os.environ.get('CHECK'):   # how far the boots are above the snow, and the biggest reach error
    from mathutils.bvhtree import BVHTree; gm=next(o for o in bpy.data.objects if o.name.startswith('ground')); bt=BVHTree.FromPolygons([v.co for v in gm.data.vertices],[tuple(p.vertices) for p in gm.data.polygons]); bo=next(o for o in K.obs if o.name.startswith('k_boots'))
    [setattr(o,'hide_viewport',True) for o in bpy.data.objects if o.type in('CURVES','MESH') and o is not bo and o is not gm]
    for f in range(F0,F1,STEP):
        sc.frame_set(f); g=pose(f,f/24); dg=bpy.context.evaluated_depsgraph_get(); e=bo.evaluated_get(dg); P=[e.matrix_world@v.co for v in e.data.vertices]; o_=[]
        for sd in (0,1):
            q=[p for p,v in zip(P,bo.data.vertices) if (v.co.x>0)==(sd==0)]; p=min(q,key=lambda p:p.z); h=bt.ray_cast(V((p.x,p.y,5)),V((0,0,-1)))[0].z; h=max([h]+[z for z,x0 in((.27,-1.2),(.535,-.87),(.80,-.52)) if p.x>x0]); o_.append(round(100*(p.z-h),1))
        print('CHK',f,'boots cm',o_,'x',round(K.M[0,3],2),'gap',round(100*(g or {}).get('girl',0),1))
    raise SystemExit
sc.cycles.diffuse_bounces=1   # looks the same here and halves the drawing time
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and m.name.startswith(('snow','ground','packed')): m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0
run(out,F0,F1,STEP,pose)
