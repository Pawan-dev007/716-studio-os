# e2s3.py x out w h samples first last [step] : the truck rolls up and stops beside Walt. the driver looks over. 76 frames
from ep2 import *; from truck716 import load; from nina import Nina
_,out,W_,H_,sp,F0,F1,STEP=args(); WX,WY=-.62,.38; W=walt(WX,WY,-4); E,l_=shovel(); l_.hide_render=True
# the far side of the street
def far():
    old=set(bpy.data.objects); house(-3.6,17,7.6,(.62,.60,.55),'abdp',seed=5); house(-13.0,18,7.4,(.36,.44,.40),'c',seed=6); house(6.8,18,7.6,(.52,.40,.32),'d',seed=7); tree(-5.6,8.5,8,11); tree(5.6,10,7.5,14); lamp(-4.4,-.4,1); M=Matrix.Translation((0,-7.9,0))@Matrix.Rotation(math.pi,4,'Z')
    for o in [o for o in bpy.data.objects if o not in old]: o.matrix_world=M@o.matrix_world
far(); lamp(3.2,.35,-1,300)
gr=Ground(-9,9,-26,6,fine=(-2.6,2.6,-2.4,1.6)); gr.n3*=.45; X_,Y_=gr.X,gr.Y; w0=.06*gr.n2; H0=.27*(1+.30*gr.n1+.16*gr.n2); CLR=(1-smooth(DX1-.12,DX1+.10,np.abs(X_)+w0))*smooth(-1.75,-1.55,Y_+.10*gr.n2); LANE=smooth(-6.4,-6.2,Y_+.08*gr.n2)*smooth(-1.30,-1.55,Y_+.08*gr.n2); PATH=.012+.022*np.clip(gr.n2+.3,0,1)+.010*gr.n3; RID=ridge(X_,Y_,gr,ht=.46); FAR=(1-smooth(1.45,1.6,np.abs(X_)+w0))*smooth(-6.2,-6.5,Y_)
bank=.17*np.exp(-((np.abs(X_)-DX1-.38)/.30)**2)*smooth(-1.4,-.6,Y_)*(1+.9*gr.n2)
bite=smooth(.62,.36,np.hypot((X_-WX-.02)/1.05,(Y_-(WY-.94))/.80)+.10*gr.n3+.07*gr.n2)*.62
h=(H0+bank)*(1-CLR)+PATH*CLR; k_=np.maximum(LANE,FAR); h=h*(1-k_)+k_*(.018+.02*np.clip(gr.n2,0,1)+.008*gr.n3); h=np.maximum(h,h*.35+RID*(1-bite)*(Y_>-2)); bare=np.maximum(CLR*smooth(.10,-.35,gr.n2)*.8*(1-smooth(.05,.25,RID)),k_*smooth(.30,-.25,gr.n2+.4*gr.n3)*.85); gr.set(h,bare); blocks(gr,h,190,(-2.5,2.5),(-1.45,-.42),skip=lambda x,y:math.hypot((x-WX)/1.05,(y-WY+.94)/.8)<.50)
root,B,wh,bl,be,dl,TR=load(); N_=Nina(); N_.o.scale=(.205,)*3; N_.o.parent=root; N_.o.location=(-.06,-.42,1.535); N_.o.rotation_euler=(0,0,R(-90)); B.location.z=.30   # blade up for driving. she faces -x, the way the truck goes
dl.data.energy=16; q=light('AREA',(-.30,-.10,1.87),(1.,.80,.58),60,.18,(-.10,-.42,1.5)); q.parent=root; q2=light('AREA',(.02,.28,1.62),(1.,.84,.66),7,.16,(-.06,-.42,1.60)); q2.parent=root
YR=-3.02; XS=.30; TS=1.55   # stops with the door in front of him
def tx(t): u=min(max(t,-2),TS); return XS+2.05*(TS-u)**2
fl=Flakes(4600,((-7,-12,0),(7,5,8)),(.004,.010),clear=((.3,2.5,1.5),2.1))
sky(.30); light('AREA',(-4,-9,7),(.45,.62,1.),420,6,(0,-3,1)); light('AREA',(5,3,6),(.45,.62,1.),330,4,(0,-3,.8)); light('AREA',(-3.2,1.2,3.4),(1.,.70,.42),110,1.4,(-.3,-2.2,1.0)); light('AREA',(-2.6,2.6,2.6),(1.,.72,.45),26,1.,(WX,WY,1.3))
cam=camera(40,1.8); settings(W_,H_,sp)
def pose(f,t):
    L=float(smooth(.15,.95,t)); g=np.array((-.15,-.34,1.20)); tp=np.array((-.06,-1.02,.05)); d=tp-g; d/=np.linalg.norm(d); br=math.sin(t*2.4)*.8; hd=float(smooth(1.5,2.1,t))
    gap=W.solve(hip=(0,0,-.02),bend=(8-6*L+br,8-5*L,-4+4*L),twist=8*L,look=(4-6*L-2*hd,18*L-14*hd),shrug=1.5*(1-L),hands={'R':w_(g),'L':w_((.31,-.05,.80))},free={'L':((.05,-.15,-1),(0,-1,0),30,1)},shaft=V(d),feet={'L':(.17,-.16,0,R(10)),'R':(-.18,.20,0,R(-20))},elbow=(.70,.45,-.70)); hold(E,W,g,d); W.face.set(smile=0)
    x=tx(t); v=(tx(t-.02)-x)/.02; stop=.9*math.exp(-max(0,t-TS)*5)*math.sin(max(0,t-TS)*13)*(t>TS)+.55*min(1,max(0,(t-.4)*1.5))*(t<=TS); root.location=(x,YR,.03+.004*math.sin(t*40)*min(1,v)); root.rotation_euler=(0,R(-stop),0); [setattr(w,'rotation_euler',(0,x/.41,0)) for w in wh]
    N_.turn(-92*float(smooth(1.35,1.85,t)),0,-30*float(smooth(1.4,2.0,t))); fl_=max(0,math.cos(t*2*math.pi*1.7))**3; bl.data.energy=20+150*fl_; be.default_value=.6+7*fl_; fl.at(t+3)
    k=float(smooth(-.5,3.6,t)); z=float(smooth(1.1,2.5,t)); cam.data.lens=40+15*z; aim(cam,(.22-.06*k,3.25-.20*k,1.70),(-.52-.04*z,-2.4,1.16+.16*z),(.1,-2.3,1.5)); return gap
run(out,F0,F1,STEP,pose)
