# e2s4.py x out w h samples first last [step] : "I'm good." Walt waves the truck on, holds the smile until it's gone, then his back lets him know. 176 frames
from ep2 import *
_,out,W_,H_,sp,F0,F1,STEP=args(); WX,WY=-.62,.38; W=walt(WX,WY,-4); E,l_=shovel(); l_.hide_render=True; street()
gr=Ground(-9,9,-13,17,fine=(-2.6,2.6,-2.4,1.6)); gr.n3*=.45; X_,Y_=gr.X,gr.Y; w0=.06*gr.n2; H0=gr.base(); CLR=(1-smooth(DX1-.12,DX1+.10,np.abs(X_)+w0))*smooth(-1.75,-1.55,Y_+.10*gr.n2); LANE=smooth(-6.4,-6.2,Y_)*smooth(-1.30,-1.55,Y_+.08*gr.n2); PATH=.012+.022*np.clip(gr.n2+.3,0,1)+.010*gr.n3; RID=ridge(X_,Y_,gr,ht=.46); bank=.17*np.exp(-((np.abs(X_)-DX1-.38)/.30)**2)*smooth(-1.4,-.6,Y_)*(1+.9*gr.n2+.35*gr.n3)*smooth(17,15,Y_); bite=smooth(.62,.36,np.hypot((X_-WX-.02)/1.05,(Y_-(WY-.94))/.80)+.10*gr.n3+.07*gr.n2)*.62
h=(H0+bank)*(1-CLR)+PATH*CLR; h=h*(1-LANE)+LANE*(.02+.02*np.clip(gr.n2,0,1)); h=np.maximum(h,h*.35+RID*(1-bite)); gr.set(h,CLR*smooth(.10,-.35,gr.n2+.4*gr.n3)*.8*(1-smooth(.05,.25,RID))); blocks(gr,h,190,(-2.5,2.5),(-1.45,-.42),skip=lambda x,y:math.hypot((x-WX)/1.05,(y-WY+.94)/.8)<.50)
fl=Flakes(5200,((-5,-3,0),(5,10,6)),(.004,.009),clear=((-.2,-2.0,1.5),1.35))
sky(.30); light('AREA',(-2.7,WY-3.4,2.7),(1.,.70,.42),62,1.0,(WX,WY,1.4)); light('AREA',(4,2,9),(.42,.58,1.),420,6,(0,17,3)); light('AREA',(-9,-6,9),(.45,.62,1.),380,7,(0,6,0)); light('AREA',(5.5,9,5.5),(.40,.58,1.),300,3,(0,1,1)); light('AREA',(1.6,WY-1.5,2.0),(.50,.68,1.),20,.9,(WX,WY-.1,1.5)); light('AREA',(.9,WY+1.6,2.4),(.55,.72,1.),7,.8,(WX,WY,1.5))
bcn=light('AREA',(0,-3,2.3),(1.,.42,.06),0,.5,(WX,WY,1.5)); red=light('AREA',(-3,-3,1.2),(1.,.05,.02),0,.6,(WX,WY,1.3)); hd=light('AREA',(-4,-3,1.),(1.,.88,.70),0,.6,(WX-2,3,0))
for o in sc.objects:   # the far street lamp grazes his temple in this shot
    if o.type=='LIGHT' and o.location.x>10: o.data.energy*=.25; print('lamp down',round(o.data.energy))
cam=camera(64,2.2); settings(W_,H_,sp)
TL=2.75   # the truck pulls away
def pose(f,t):
    w=lambda a,b:float(smooth(a,b,t)); br=math.sin(t*2.3)*.7; up=w(.25,.75)*(1-w(2.55,3.15)); hurt=w(4.62,5.0); ease_=w(6.5,7.4); jolt=math.exp(-((t-4.78)/.10)**2)
    G=np.array((-.17,-.34,1.18))+hurt*np.array((.02,-.07,-.05)); tp=np.array((-.08,-1.00,.05)); d=tp-G; d/=np.linalg.norm(d); low=G+d*.34
    wav=np.array((.36+.035*math.sin((t-.7)*8.5)*w(.65,.8)*(1-w(1.65,1.9)),-.30,1.50)); back=np.array((.17,.165,1.00)); hang=np.array((.31,-.04,.80))
    L=hang*(1-w(.15,.6))+wav*w(.15,.6) if t<2.4 else wav+(hang-wav)*w(2.5,3.2)
    s_=w(4.55,4.95); arc=np.array((.22,.02,.06))*math.sin(math.pi*s_); L=L+(back-L)*s_+arc
    look=(-4*w(.3,.8)+3*math.sin(max(0,t-1.95)*9)*math.exp(-max(0,t-1.95)*3)*(t>1.95)+3*hurt*(1-.5*ease_), 14*(1-w(2.7,3.0))-34*w(2.9,4.1)*(1-w(4.5,4.8))-6*hurt)
    b=np.array((2,2,1))*(1-hurt)+np.array((15,8,-3))*hurt+np.array((-7,-3,0))*ease_+np.array((9,3,-6))*jolt
    fr={}
    if t<=.15: fr['L']=((.05,-.15,-1),(0,-1,0),28,1)
    elif t<3.2: k=min(w(.15,.6),1-w(2.6,3.2)); fr['L']=((.12+.35*math.sin((t-.7)*8.5-.5)*w(.65,.8)*(1-w(1.65,1.9)),-.12-.5*(1-k),1.6*k-.9*(1-k)),(-1,.0,0),62-50*k,1)
    elif 3.2<=t<4.6: fr['L']=((.05,-.15,-1),(0,-1,0),28,1)
    elif t>=4.6: fr['L']=((-.75,.15,-.55),(0,-.35,.9),22,1)
    gap=W.solve(hip=(-.02*hurt,.045*hurt,-.02-.03*hurt),bend=(b[0]+br,b[1],b[2]),lean=5*hurt,twist=-7*w(2.9,4.1)*(1-hurt)+5*hurt,look=look,shrug=1+3.5*hurt+6*jolt,hands={'R':w_(G),'L':w_(L)},shaft=V(d),feet={'L':(.17,-.14,0,R(10)),'R':(-.18,.20,0,R(-20))},elbow={'R':(.70,.45,-.70),'L':(.75,.40-.0,-.75) if t<4.3 else (.75+.5*hurt,.40+.55*hurt,-.75+.75*hurt)},free=fr); hold(E,W,G,d)
    # the smile: a bit forced, kept on a beat too long, then gone
    sm=1.0*w(.35,.8)*(1-w(4.55,4.75)); pain=hurt*(1-.55*ease_); W.face.set(smile=sm,up=.55*w(.3,.7)*(1-w(1.5,2.0))+.25*w(1.9,2.1)*(1-w(2.5,2.8)),wince=pain,press=.5*w(4.5,4.8)*(1-w(5.3,5.6)),puff=.7*w(5.0,5.2)*(1-w(5.45,5.75)),worry=.75*ease_+.35*(1-w(.0,.5)),shut=max(blink(t,1.45),blink(t,3.5),.93*w(4.62,4.8)*(1-w(5.9,6.4)),blink(t,6.75)),look=.5*(1-w(2.7,2.9))-.9*w(2.75,3.0)*(1-w(4.5,4.7)),lift=.1)
    go=1.35*max(0,t-TL)**2; x=-.1-go; near=math.exp(-(go/5.5)**2); fl_=max(0,math.cos(t*2*math.pi*1.7))**3; bcn.location.x=x; bcn.rotation_euler=(V((WX,WY,1.5))-bcn.location).to_track_quat('-Z','Y').to_euler(); bcn.data.energy=62*fl_*near; red.location=(x+2.9,-2.7,1.15); red.rotation_euler=(V((WX,WY,1.3))-red.location).to_track_quat('-Z','Y').to_euler(); red.data.energy=(16*w(TL-.3,TL)+4)*math.exp(-((x+2.9-WX)/2.2)**2); fl.at(t+6)
    k=float(smooth(-1,8,t)); aim(cam,(-.10-.10*k,-2.62+.62*k,1.55),(WX+.09,WY,1.38+.06*k-.07*hurt),(WX,WY-.16,1.55-.05*hurt)); return gap
run(out,F0,F1,STEP,pose,W,0)
