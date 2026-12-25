# e2s2.py x out w h samples first last [step] : over Walt's shoulder. across the street the 716 truck clears the whole driveway in one push. 88 frames
from ep2 import *; from truck716 import load
_,out,W_,H_,sp,F0,F1,STEP=args(); WX,WY=-.52,-8.55; W=walt(WX,WY,176); E,l_=shovel(); l_.hide_render=True
house(-3.6,17,7.6,(.62,.60,.55),'abdp',seed=5); house(-13.0,18,7.4,(.36,.44,.40),'c',seed=6); house(6.8,18,7.6,(.52,.40,.32),'d',seed=7); tree(-5.6,8.5,8,11); tree(5.6,10,7.5,14); tree(9.5,4,8,8); lamp(-4.4,-.4,1); lamp(9,-.6,-1,300)
gr=Ground(-9,9,-13,17,fine=(-2.3,2.3,-1.6,13.5)); gr.n3*=.6; X_,Y_=gr.X,gr.Y; H0=gr.base(); w0=.06*gr.n2
mine=smooth(-6.35,-6.55,Y_); H0=H0*(1-mine)+mine*.27*(1+.30*gr.n1+.16*gr.n2); RID=ridge(X_,Y_,gr,-7.05,.46); MY=(1-smooth(DX1-.12,DX1+.10,np.abs(X_)+w0))*smooth(-6.6,-6.9,Y_)
LANE=smooth(-6.45,-6.2,Y_+.08*gr.n2)*smooth(-1.30,-1.55,Y_+.08*gr.n2); PATH=.012+.022*np.clip(gr.n2+.3,0,1)+.010*gr.n3
# their ridge at the street gets opened by the blade too
RB=.52*np.exp(-np.abs((Y_+1.05)/.50)**2.6)*(1+.34*gr.n2+.2*gr.n3)
VX=3.35; ty=lambda t:-2.2+VX*t; TXX=.30; HW=1.26
def shape(t):
    yb=ty(t)+3.45; h=H0*(1-LANE)+LANE*(.018+.02*np.clip(gr.n2,0,1)+.008*gr.n3); h=np.maximum(h,np.maximum(RB,0))
    u=X_-TXX; ed=.05*gr.n2+.03*gr.n3; cl=(1-smooth(HW-.03,HW+.03,np.abs(u)+ed))*smooth(yb+.05,yb-.12,Y_)*smooth(-1.9,-1.6,Y_); old=(1-smooth(.62,.70,np.abs(X_+1.22)+ed))*smooth(-1.75,-1.55,Y_)*(Y_<15.8); cl=np.maximum(cl,old)
    side=.20*np.exp(-((np.abs(u)-HW-.24)/.20)**2)*smooth(yb+.2,yb-.5,Y_)*smooth(-1.6,-1.0,Y_)*(1+.9*gr.n2+.5*gr.n3)*(X_>0)+.24*np.exp(-((X_+2.12)/.24)**2)*(1+.9*gr.n2+.5*gr.n3)*smooth(-1.6,-1.0,Y_)
    # the rolling heap in front of the blade
    heap=.50*np.exp(-((Y_-yb-.42)/.42)**2)*(1-smooth(HW-.1,HW+.35,np.abs(u)))*(1+.4*gr.n2+.12*np.sin(X_*7+Y_*5+t*9)); h=np.maximum(h+side,h+heap); h=h*(1-cl)+PATH*cl; bare=cl*smooth(.25,-.30,gr.n2+.4*gr.n3)*.9; bare=np.maximum(bare,LANE*smooth(.30,-.25,gr.n2+.4*gr.n3)*.85)
    m=mine>0; h2=np.maximum(H0*(1-MY)+PATH*MY,H0*.35+RID*(1-.45*smooth(.5,.3,np.hypot(X_-WX,Y_+7.7)))); return np.where(m,h2,h),np.where(m,MY*smooth(.10,-.35,gr.n2)*.8*(1-smooth(.05,.2,RID)),bare)
h0,_=shape(0); blocks(gr,h0,150,(-2.4,2.4),(-7.55,-6.6),skip=lambda x,y:math.hypot(x-WX,y+7.75)<.45)
root,B,wh,bl,be,dl,TR=load()
stk=solid('stake',(.95,.30,.03),.45); tip=glow('tip',(1.,.75,.35),1.2)
for i_ in range(5): bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=1.15,location=(-2.1,.3+i_*2.9,.6)); bpy.context.object.data.materials.append(stk); bpy.ops.mesh.primitive_cylinder_add(radius=.0145,depth=.10,location=(-2.1,.3+i_*2.9,1.1)); bpy.context.object.data.materials.append(tip)
# snow boiling off the ends of the blade
hits=[(t_,(TXX+s*1.25,ty(t_)+3.6,.30),(s*1.3,.55*VX,.7),46) for t_ in np.arange(-.8,3.7,.05) for s in(-1,1)]
C1=Chips(hits,size=(.006,.05),up=1.6,sp=.45); C2=Chips(hits+hits,seed=5,size=(.002,.007),up=2.0,sp=.8,mat=solid('powder',(.9,.93,1.),.7,Emission_Color=(.6,.7,1.,1),Emission_Strength=.03))
fl=Flakes(5200,((-7,-10,0),(7,14,8)),(.005,.011),clear=((.0,-10.9,1.6),2.0))
sky(.30); light('AREA',(-4,2,9),(.42,.58,1.),420,6,(0,17,3)); light('AREA',(9,-4,9),(.45,.62,1.),520,7,(0,6,0)); light('AREA',(-6,3,6),(1.,.72,.45),420,3,(0,6,0)); light('AREA',(2.6,-9.6,3.4),(1.,.70,.42),60,1.2,(WX,WY,1.3)); light('AREA',(-3,-7,3.2),(.45,.62,1.),60,1.2,(WX,WY,1.3))
light('SPOT',(.3,-4,5.5),(.9,.92,1.),900,.8,(.3,6,.6),60)
cam=camera(44,2.0); settings(W_,H_,sp)
def pose(f,t):
    # one tired jab, then he stops and watches
    b=key([(0,(20,14,-8,6,0,0,-.05,-.05,2)),(.45,(27,18,-8,4,0,-.01,-.06,-.07,3)),(.75,(22,15,-8,2,0,0,-.05,-.05,2)),(1.7,(3,3,1,-6,-4,0,-.02,-.0,1)),(4,(2,3,1,-7,-9,0,-.02,0,0))],t); g=key([(0,(-.13,-.40,1.26)),(.45,(-.15,-.48,1.18)),(.75,(-.13,-.42,1.24)),(1.7,(-.15,-.34,1.20)),(4,(-.15,-.34,1.20))],t); tp=key([(0,(0,-1.02,.20)),(.45,(0,-1.05,.08)),(.75,(0,-1.02,.12)),(1.7,(-.06,-1.02,.05)),(4,(-.06,-1.02,.05))],t); d=tp-g; d/=np.linalg.norm(d); br=math.sin(t*2.4)*.8
    gap=W.solve(hip=(b[5],b[6],b[7]),bend=(b[0]+br,b[1],b[2]),twist=b[4]*.5,look=(b[3],b[4]*1.6),shrug=b[8],hands={'R':w_(g),'L':w_(g+d*.34) if t<.8 else w_((g+d*.34)*(1-float(smooth(.8,1.5,t)))+np.array((.31,-.05,.80))*float(smooth(.8,1.5,t)))},free=None if t<1.15 else {'L':((.05,-.15,-1),(0,-1,0),30,1)},shaft=V(d),feet={'L':(.17,-.20,0,R(10)),'R':(-.18,.20,0,R(-20))},elbow=(.70,.45,-.70)); hold(E,W,g,d); W.face.set(smile=0)
    root.location=(TXX,ty(t),.03+.008*math.sin(t*21)); root.rotation_euler=(R(.35*math.sin(t*9)),0,R(-90)); [setattr(w,'rotation_euler',(0,-ty(t)/.41,0)) for w in wh]; fl_=max(0,math.cos(t*2*math.pi*1.7))**3; bl.data.energy=20+240*fl_; be.default_value=.6+9*fl_
    h,bare=shape(t); gr.set(h,bare); C1.at(t); C2.at(t); fl.at(t+3); k=float(smooth(-.6,4,t)); aim(cam,(-.06+.05*k,-11.75+.40*k,1.72),(.20,2.0,1.10),(.2,4.0+2*k,1.0))
    return gap
run(out,F0,F1,STEP,pose,W,28)
