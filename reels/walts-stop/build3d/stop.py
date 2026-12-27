# stop.py : the bus street, the stop, snow that blows sideways, the girl's run. street level z=0. the bus drives towards -y, curb on its right (-x), stops with its door at y=-.64
from bus import *
_b1=blink
def blink(t,at): return max(_b1(t,a) for a in at)
import yard,cProfile
class Ground(yard.Ground):   # same ground, but the slow noise is kept on disk between runs
    def __init__(s,*a):
        fn=D+'gcache_'+'_'.join(str(v) for v in np.hstack([np.ravel(q) for q in a]))+'.npz'; o=yard.fbm
        if os.path.exists(fn): z=np.load(fn); yard.fbm=lambda *k:0.; super().__init__(*a); yard.fbm=o; s.n1,s.n2,s.n3=z['a'],z['b'],z['c']
        else: super().__init__(*a); np.savez(fn,a=s.n1,b=s.n2,c=s.n3)
def put(M,fn):
    old=set(bpy.data.objects); fn(); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.matrix_world=M@o.matrix_world
def city(y0=-62,y1=62,houses=True,lamps=(-58,-29,-3.4,18,40,60),lp=520,front=1.):
    print('start',round(time.time()-T0,1))
    if houses:
        i=0
        for y_ in np.arange(y0+4,y1,12.5):
            for s_ in(-1,1): put(Matrix.Translation((s_*(12.5 if s_<0 else 13.5),y_+(4 if s_>0 else 0),0))@Matrix.Rotation(-s_*math.pi/2,4,'Z'),lambda:house(-3.6,0,7.2+(i%3)*.5,((.42,.50,.62),(.52,.36,.30),(.42,.50,.40),(.60,.58,.52),(.36,.40,.46))[i%5],('ap','d','bp','acp','','cp')[i%6],seed=i%7)); i+=1
        for k,y_ in enumerate(np.arange(y0+9,y1,17.)): tree((-1)**k*(8.6 if k%2 else 7.6),y_,7.+k%3,k+2)
    for k,y_ in enumerate(lamps): lamp(-3.0,y_,1,lp) if k%2==0 else lamp(6.6,y_,-1,lp)
    print('houses',round(time.time()-T0,1)); G=Ground(-15,15,y0-4,y1+4,.21,(-5.6,2.2,-8,5)); X,Y=G.X,G.Y; side=smooth(-1.75,-2.15,X)+smooth(5.6,6.1,X); h=(1-side)*(.035+.03*G.n2+.02*G.n1)+side*(.24+.10*G.n1+.05*G.n2+.02*G.n3)
    rut=sum(np.exp(-((X-c+.05*G.n1)/.20)**2) for c in(-1.02,1.02,2.7,4.5)); h-=(1-side)*rut*.030
    dig=np.exp(-((Y+1.15)/1.95)**6); bank=(.27*np.exp(-((X+2.25)/.36)**2)+.40*np.exp(-((X-6.1)/.45)**2))*(1+.45*G.n2+.3*G.n3); bank=bank*(front+(1-front)*smooth(-4.5,-2.5,Y)); h+=bank*(1-.93*dig*(X<0)); walk_=np.exp(-((X+3.55)/.62)**4)*(Y<3); wd=np.clip(walk_+dig*smooth(-4.2,-3.4,X)*(X<-1.7),0,1); h=h*(1-wd)+wd*(.085+.022*G.n2+.016*G.n3)
    print('city',round(time.time()-T0,1)); G.set(h,np.clip(rut*(1-side)*(.75+.5*G.n2),0,1)*.75); return G
def stopsign():
    st=solid('spole',(.36,.38,.40),.35,Metallic=.8); x,y=-2.62,-2.25; tube_('sp',[(x,y,0),(x,y,2.75)],.030,st); rbox('ssign',(x,y-.0,2.42),(.44,.022,.60),solid('sblue',(.015,.07,.26),.35),.03); w=solid('swhite',(.75,.77,.78),.45)
    for s_ in(-1,1): r=(math.pi/2,0,0 if s_<0 else math.pi); text('bs1','BUS',.150,(x,y+s_*.014,2.56),r,w); text('bs2','STOP',.128,(x,y+s_*.014,2.42),r,w); text('bs3','31',.150,(x,y+s_*.014,2.24),r,solid('syel',(.80,.52,.05),.45))
    lump('ssnow',x-.22,x+.22,y-.03,y+.03,2.72,.07,SNOW,8)
def shelter(x=-4.35,y=2.3):
    fr=solid('shfr',(.05,.06,.07),.4,Metallic=.5); wd=solid('bench',(.20,.11,.05),.6); g=glass('shgl',.45,.72,2.,.55); X0,X1,Y0,Y1=x-.75,x+.70,y-1.6,y+1.6
    for a,b in((X0,Y0),(X0,Y1),(X1,Y0),(X1,Y1),(X0,y)): box('shp',a-.035,a+.035,b-.035,b+.035,0,2.38,fr,.006)
    box('shr',X0-.15,X1+.15,Y0-.15,Y1+.15,2.38,2.46,fr,.02); lump('shs',X0-.17,X1+.17,Y0-.17,Y1+.17,2.46,.24,SNOW,20); mesh('shb',[(X0,Y0,.2),(X0,Y1,.2),(X0,Y1,2.25),(X0,Y0,2.25)],[(0,1,2,3)],g); mesh('shc',[(X0,Y1,.2),(X1,Y1,.2),(X1,Y1,2.25),(X0,Y1,2.25)],[(0,1,2,3)],g); box('ben',X0+.12,X0+.52,Y0+.35,Y1-.35,.46,.51,wd,.01); lump('bens',X0+.12,X0+.52,Y0+.35,Y1-.35,.51,.13,SNOW,12); [box('bl',X0+.18,X0+.46,q-.03,q+.03,0,.46,fr,0) for q in(Y0+.6,Y1-.6)]
    rbox('shl',((X0+X1)/2,y,2.35),(.12,1.5,.04),glow('shlt',(1.,.86,.62),5),.01); l=light('AREA',((X0+X1)/2,y,2.30),(1.,.84,.60),42,.7,((X0+X1)/2,y,0)); l.visible_camera=False
class Blow:
    """snow driven by the wind. every flake is drawn as the streak it would leave while the shutter is open"""
    def __init__(s,n,bx,wind=(4.6,-1.2,-1.5),r=(.004,.011),seed=1,shut=1/52,em=.10):
        q=np.random.default_rng(seed); s.b=np.array(bx,float); s.L=s.b[1]-s.b[0]; s.p=q.random((n,3))*s.L; s.w=np.array(wind)*q.uniform(.65,1.35,(n,1))+q.normal(0,.35,(n,3)); s.r=(r[0]+(r[1]-r[0])*q.random(n)**2.2)[:,None]; s.ph=q.uniform(0,6.28,(n,2)); s.shut=shut; s.n=n
        f=[(0,2+k,2+(k+1)%6) for k in range(6)]+[(1,14+(k+1)%6,14+k) for k in range(6)]; f+=[t for a in(2,8) for k in range(6) for t in((a+k,a+6+k,a+6+(k+1)%6),(a+k,a+6+(k+1)%6,a+(k+1)%6))]; F=(np.arange(n)[:,None,None]*20+np.array(f)[None]).reshape(-1,3); s.me=bpy.data.meshes.new('blow'); s.me.from_pydata(np.zeros((n*20,3)).tolist(),[],F.tolist()); s.me.shade_smooth(); s.o=link('blow',s.me,solid('blowm%g'%em,(.9,.93,1.),.7,Emission_Color=(.62,.72,1.,1),Emission_Strength=em))
    def at(s,t,cam_v=(0,0,0),hide=None,origin=(0,0,0)):
        o=np.array(origin,float); c=s.p+s.w*t+.10*np.stack([np.sin(t*2.6+s.ph[:,0]),np.cos(t*2.2+s.ph[:,1]),np.sin(t*3.1+s.ph[:,1])],1); c=(c-o-s.b[0])%s.L+s.b[0]+o; v=(s.w-np.array(cam_v)); l=np.linalg.norm(v,axis=1,keepdims=True); d=v/l; h=np.maximum(l*s.shut*.5,s.r); a=np.cross(d,[.3,.2,1.]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); r=s.r*np.sqrt(np.minimum(1,s.r*3/h+.35))
        near=np.linalg.norm(c-np.array(cam.matrix_world.translation if (cam:=sc.camera) else (0,0,99)),axis=1)[:,None]; r=np.where(near<2.3,0,r); h=np.where(near<2.3,0,h)
        if hide is not None: r=np.where(hide(c)[:,None],0,r); h=np.where(hide(c)[:,None],0,h)
        P=np.stack([c-d*h,c+d*h]+[c+d*h*z+(a*math.cos(k*math.pi/3)+b*math.sin(k*math.pi/3))*r*q for z,q in((-.72,.69),(0,1.),(.72,.69)) for k in range(6)],1); s.me.vertices.foreach_set('co',P.astype('f').ravel()); s.me.update()
inbus=lambda Y,m=.05:(lambda c:(np.abs(c[:,0])<1.27+m)&(c[:,1]>Y-1.52-m)&(c[:,1]<Y+8.8)&(c[:,2]<3.2))
RIDERS=[('p2',-.97,1.50,1),('p1',.97,1.50,2),('p5',-.56,2.34,3),('p3',.60,2.34,4),('p4',-.96,3.18,5)]
SOLE=.011   # her boots are padded
class Girl(Rider):
    def __init__(s,x,y): super().__init__('k',x,y,7,None)
    def arm(s,k,a,amt,bent):
        sg=1 if k=='l' else -1; q=math.cos(a+(0 if k=='l' else math.pi)); sh=s.h['upperarm_'+k]; l1=np.linalg.norm(s.h['lowerarm_'+k]-sh); l2=np.linalg.norm(s.h['hand_'+k]-s.h['lowerarm_'+k]); t=CP.R_(8+42*q*amt); el=CP.rot(CP.X,t)@np.array([sg*.05,0,-l1]); fo=CP.rot(CP.X,t-CP.R_(bent))@np.array([-sg*.04,0,-l2]); d=CP.nz(fo); return ('hang',sh+el+fo+np.array([sg*.055,-.0,0]),d,np.array([-sg*.35,-.3,1.])),np.array([sg*.45,1.,-.25])
    def run(s,x,y,z,yaw,d,pace=1.,step=.52,look=(2,0,0)):
        """d metres covered; pace 1 = running, 0 = standing"""
        st=2*step; ph=d/st; duty=.40; F=[]
        for k,off in(('l',0.),('r',.5)):
            sg=1 if k=='l' else -1; u=(ph+off)%1.; span=st*duty
            if u<duty: v=u/duty; yy=-span*.46+span*v; zz=0; pit=-10*max(0,1-v/.2)+48*max(0,(v-.55)/.45)**1.4
            else: v=(u-duty)/(1-duty); e=v*v*(3-2*v); yy=span*.54-span*e; zz=.20*math.sin(math.pi*v)**1.1*(1-.45*v); pit=48*(1-v)+34*math.sin(math.pi*v)-10*max(0,(v-.7)/.3)
            yy*=pace; zz*=pace; pit*=pace; F.append(((sg*(.055+.02*(1-pace)),yy+s.h['ball_l'][1]+.02,s.h['ball_l'][2]+zz),pit,sg*6))
        a=2*math.pi*(ph-.05); bob=(-.030+.030*math.cos(2*(a-2*math.pi*.68)))*pace-.012; q=math.cos(a); H_,E_=zip(*[s.arm(k,a,pace*.95+.04,18+72*pace) for k in 'lr']); s.put(x,y,z+SOLE,yaw); return s.pose(hip=(0,0,bob),hrot=(9*pace,3*q*pace,7*q*pace),bend=(9*pace+1,-3*q*pace,-13*q*pace),look=(look[0]-9*pace,look[1]+5*q*pace,look[2]),feet=F,hands=list(H_),elbows=list(E_))
