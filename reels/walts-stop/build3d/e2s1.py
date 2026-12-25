# e2s1.py a|b out w h samples first last [step] : Walt chops at the hard ridge the city plow left. a = from the street, 96 frames. b = low and close, 100 frames
from ep2 import *
kind,out,W_,H_,sp,F0,F1,STEP=args(); B_=kind=='b'; WX,WY=-.62,.30; W=walt(WX,WY,-4); E,load_=shovel(); load_.hide_render=True; street()
gr=Ground(-9,9,-13,17,fine=(-2.6,2.6,-2.4,1.6)); X_,Y_=gr.X,gr.Y; H0=gr.base(); w0=.06*gr.n2; CLR=(1-smooth(DX1-.12,DX1+.10,np.abs(X_)+w0))*smooth(-1.75,-1.55,Y_+.10*gr.n2); bank=.17*np.exp(-((np.abs(X_)-DX1-.38)/.30)**2)*smooth(-1.4,-.6,Y_)*(1+.9*gr.n2+.35*gr.n3)*smooth(17,15,Y_); PATH=.012+.022*np.clip(gr.n2+.3,0,1)+.010*gr.n3
gr.n3*=.45; RID=ridge(X_,Y_,gr,ht=.46); LANE=smooth(-6.4,-6.2,Y_+.08*gr.n2)*smooth(-1.30,-1.55,Y_+.08*gr.n2)
T=1.45; OFF=.30 if not B_ else .30+4*1.0; tt=lambda f:f/24+OFF
HX=lambda n:(-.02,.16,-.17,.08)[n%4]
BY=.86 if not B_ else .63   # in the close shot the snow wall stands right at the blade
def bite(t):
    # the corner he has opened so far, a little deeper with every hit
    k=.30+.055*sum(t>(n+.42)*T for n in range(9)); k=min(k,.62); return smooth(.62,.36,np.hypot((X_-WX-.02)/1.05,(Y_-(WY-BY))/.80)+.10*gr.n3+.07*gr.n2)*k
def shape(t):
    h=H0+bank; rim=.035*np.exp(-((CLR-.35)/.25)**2)*(1+gr.n3); h=h*(1-CLR)+PATH*CLR+rim*(CLR<.9); bare=CLR*smooth(.10,-.35,gr.n2+.4*gr.n3)*.8*(1-smooth(.05,.25,RID)); h=h*(1-LANE)+LANE*(.018+.02*np.clip(gr.n2,0,1)+.008*gr.n3); bare=np.maximum(bare,LANE*smooth(.30,-.25,gr.n2+.4*gr.n3)*.85); r=RID*(1-bite(t)); return np.maximum(h,h*.35+r),bare
h0,_=shape(9); blocks(gr,h0,190,(-2.5,2.5),(-1.45,-.42),skip=lambda x,y:math.hypot((x-WX)/1.05,(y-WY+BY)/.8)<.50); blocks(gr,h0,34,(WX-.55,WX+.6),(WY-.75,WY-.35),seed=9,r=(.012,.045))
# one chop: lift, drive it in, stop dead, lean on it, pull back
def grip(n,u):
    hx=HX(n); a=key([(0,(-.13,-.30,1.30)),(.24,(-.15,-.24,1.44)),(.31,(-.15,-.24,1.45)),(.42,(-.13,-.44,1.24)),(.50,(-.13,-.42,1.26)),(.70,(-.17,-.50,1.16)),(1,(-.13,-.30,1.30))],u); b=key([(0,(hx,-.90,.26)),(.24,(hx,-.88,.46)),(.31,(hx,-.89,.47)),(.42,(hx,-1.04,.10)),(.50,(hx,-1.03,.12)),(.70,(hx+.02,-1.06,.08)),(1,(HX(n+1),-.90,.26))],u); d=b-a; return a,d/np.linalg.norm(d)
def body(u): return key([(0,(9,8,-2,12,0,0,-.03,0,2)),(.27,(0,2,3,10,3,.0,.0,-.0,7)),(.42,(24,17,-8,8,-3,-.01,-.06,-.07,3)),(.50,(22,16,-7,8,-3,-.01,-.06,-.065,4)),(.70,(27,20,-9,8,-5,-.02,-.08,-.09,5)),(1,(9,8,-2,12,0,0,-.03,0,2))],u)
hits=[]
for n in range(9):
    g,d=grip(n,.42); p=W.base@V(g+d*1.36); hits.append(((n+.42)*T,(p.x,p.y,p.z+.10),(.05,.55,.5),70) if not B_ else ((n+.42)*T,(p.x,p.y+.02,p.z+.16),(.10,.75,1.05),170))
CH=Chips(hits) if not B_ else Chips(hits,size=(.005,.034)); fl=Flakes(4600,((-7,-8,0),(7,14,8)),(.004,.010),clear=((1.0,-4.6,1.3),1.7) if not B_ else ((1.3,-.5,1.1),1.3))
light('AREA',(-2.7,WY-5,3.0),(1.,.70,.42),95,1.4,(WX,WY,1.2)); sky(.30); light('AREA',(4,2,9),(.42,.58,1.),420,6,(0,17,3)); light('AREA',(-9,-6,9),(.45,.62,1.),420,7,(0,6,0)); light('AREA',(5.5,9,5.5),(.40,.58,1.),300,3,(0,1,1)); light('AREA',(2.6,WY-1.4,2.6),(.50,.68,1.),22,1.0,(WX,WY-.2,1.4))
cam=camera(50,1.5) if not B_ else camera(33,1.8); settings(W_,H_,sp)
def pose(f,_):
    t=tt(f); n=int(t//T); u=(t/T)%1; G,d=grip(n,u); b=body(u); hit=math.exp(-max(0,(u-.42)*T)/.10)*(u>=.42); sh=.006*hit*math.sin(f*2.9); G=G+np.array([0,0,sh]); br=math.sin(t*2.6)*.7
    LO=.36; gap=W.solve(hip=(b[5],b[6],b[7]),bend=(b[0]+br,b[1],b[2]),twist=b[4],look=(b[3],3),shrug=b[8],hands={'R':w_(G),'L':w_(G+d*LO)},shaft=V(d),feet={'L':(.17,-.24,0,R(10)),'R':(-.18,.22,0,R(-20))},elbow=(.95,.15,-.35)); hold(E,W,G,d)
    push=float(smooth(.30,.42,u)-smooth(.74,.95,u)); tired=float(smooth(5.6,7.2,t)) if B_ else 0
    W.face.set(wince=.62*push+.12,shut=max(.45*push,blink(t,3.1),blink(t,6.55)),press=.5*push,puff=.55*float(smooth(.78,.95,u)*smooth(1,.97,u))+.35*float(smooth(.0,.12,u)*smooth(.3,.18,u)),worry=.55*tired*(1-push),lift=-.6)
    h,bare=shape(t); gr.set(h,bare); CH.at(t); fl.at(t+7)
    if not B_: k=float(smooth(-.5,5,t-OFF)); aim(cam,(1.45-.22*k,-4.6+.35*k,1.42),(WX+.26,WY-.1,.93),(WX,WY-.15,1.3))
    else: k=float(smooth(-.5,5,t-OFF)); aim(cam,(1.60-.14*k,-.62+.03*k,1.22),(WX,WY-.60,.86),(WX+.1,WY-.5,1.1))
    return gap
run(out,F0,F1,STEP,pose,W,int((T-OFF%T)*24))
