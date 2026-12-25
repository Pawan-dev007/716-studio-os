# actor.py : poses Walt from a few body targets. hands go to points on a shovel, feet stay planted
import bpy,math; from mathutils import Vector as V,Matrix,Quaternion as Q; R=math.radians; X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1)); FLOOR=.953
class Walt:
    def __init__(s,blend):
        with bpy.data.libraries.load(blend) as (a,b): b.objects=list(a.objects)
        s.obs=[o for o in b.objects if o]; [bpy.context.scene.collection.objects.link(o) for o in s.obs if o.name not in bpy.context.scene.collection.objects]
        s.G=next(o for o in s.obs if o.type=='ARMATURE'); s.G.name='WaltRig'; s.pb=s.G.pose.bones; s.mods=[m for o in s.obs for m in o.modifiers if o.type!='ARMATURE']; s.rest={b.name:b.bone.matrix_local.copy() for b in s.pb}; s.len={b.name:b.bone.length for b in s.pb}
        for b in s.pb: b.rotation_mode='QUATERNION'
    # everything is worked out in the rig's own space with plain matrices, then written once
    def start(s): s.M={}; s.D={b.name:Matrix.Identity(3) for b in s.pb}
    def head(s,n):
        p=s.pb[n].parent
        if p is None: return s.hip
        return s.head_cache.get(n) or s._h(n)
    def _h(s,n): p=s.pb[n].parent.name; return s.pos[p]+s.D[p]@(s.rest[n].translation-s.rest[p].translation)
    def solve(s,hip=(0,0,0),hiprot=None,bend=(0,0,0),twist=0,lean=0,look=(0,0),hands=None,feet=None,curl=70,shaft=None,elbow=(.75,.35,-.45),shrug=0,free=None):
        rest=s.rest; D=s.D={}; P=s.pos={}; rot=lambda ax,a: Matrix.Rotation(R(a),3,ax)
        P['hips']=rest['hips'].translation+V(hip); D['hips']=hiprot or Matrix.Identity(3)
        def child(n,d): p=s.pb[n].parent.name; P[n]=P[p]+D[p]@(rest[n].translation-rest[p].translation); D[n]=d@D[p]; return P[n]
        acc=D['hips']; child('spine',rot(X,bend[0])@rot(Z,twist*.35)@rot(Y,lean)); child('chest',rot(X,bend[1])@rot(Z,twist*.65)); child('neck',rot(X,bend[2]*.4)); child('head',rot(X,bend[2]*.6+look[0])@rot(Z,look[1]))
        def aim(n,d,base):
            r=(rest[n].to_3x3()@Y).normalized(); c=(base@r).normalized(); return c.rotation_difference(V(d).normalized()).to_matrix()@base
        gap={}
        for k,g in(('L',1),('R',-1)):
            child('clav.'+k,rot(Y,-g*shrug)); a='arm.'+k; f='fore.'+k; h='hand.'+k; child(a,Matrix.Identity(3)); sh=P[a]; la,lf=s.len[a],s.len[f]
            tgt=V(hands[k]); d0=(tgt-sh).normalized(); axs=V(shaft).normalized() if shaft is not None else Y
            hd=(d0-axs*d0.dot(axs)*.75).normalized(); cu=curl
            if free and k in free: hd,axs,cu,mixf=free[k]; hd=V(hd).normalized(); axs=V(axs).normalized()
            elb=elbow[k] if isinstance(elbow,dict) else elbow; palm=axs.cross(hd).normalized()*(-g); w=tgt-hd*.088-palm*.020
            v=w-sh; L=v.length; m=min(L,(la+lf)*.997); gap[k]=round(L-m,3); u=v.normalized(); ca=(la*la+m*m-lf*lf)/(2*la*m); q=math.sqrt(max(0,1-ca*ca)); pole=D['chest']@V((elb[0]*g,elb[1],elb[2])); pole=(pole-u*pole.dot(u)).normalized(); el=sh+u*la*ca+pole*la*q; w=sh+u*m
            D[a]=aim(a,el-sh,D['clav.'+k]); P[f]=el; D[f]=aim(f,w-el,D[a]); P[h]=w; B=aim(h,hd,D[f]); sp=(B@Y).normalized(); want=(axs-hd*axs.dot(hd)).normalized(); want=want if sp.dot(want)>0 else -want
            an=math.atan2(hd.dot(sp.cross(want)),sp.dot(want)); B=Matrix.Rotation(an,3,hd)@B; D[h]=B
            half=Matrix.Rotation(an*.5,3,(w-el).normalized()); D[f]=half@D[f]
            for n,c in(('fing1.'+k,cu),('fing2.'+k,cu)): child(n,Matrix.Identity(3)); D[n]=(D[n]@Matrix.Rotation(R(c)*g,3,Y)) if n[:5]=='fing1' else D['fing1.'+k]@Matrix.Rotation(R(c)*g,3,Y)
            child('thumb.'+k,Matrix.Identity(3)); D['thumb.'+k]=D[h]@Matrix.Rotation(R(-14)*g,3,Y)@Matrix.Rotation(R(18),3,X)
            t,c_,fo='thigh.'+k,'shin.'+k,'foot.'+k; child(t,Matrix.Identity(3)); hp=P[t]; ft=V(feet[k][:3]); yaw=feet[k][3]; pit=feet[k][4] if len(feet[k])>4 else 0; ank=ft+V((0,0,-FLOOR+.108)); v=ank-hp; lt,ls=s.len[t],s.len[c_]; m=min(v.length,(lt+ls)*.9985); u=v.normalized(); ca=(lt*lt+m*m-ls*ls)/(2*lt*m); q=math.sqrt(max(0,1-ca*ca)); pole=rot(Z,yaw)@V((.18*g,-1,0)); pole=(pole-u*pole.dot(u)).normalized(); kn=hp+u*lt*ca+pole*lt*q; D[t]=aim(t,kn-hp,D['hips']); P[c_]=kn; D[c_]=aim(c_,ank-kn,D[t]); P[fo]=ank; D[fo]=rot(Z,yaw)@rot(X,pit); gap['f'+k]=round(v.length-m,3)
        order=[b for b in s.pb if b.parent is None]; seq=[]
        while order: b=order.pop(0); seq.append(b); order+=list(b.children)
        full={}
        for b in seq:
            n=b.name; full[n]=Matrix.Translation(P[n])@(D[n]@rest[n].to_3x3()).to_4x4(); par=b.parent
            if par: b.matrix_basis=(par.bone.matrix_local.inverted()@b.bone.matrix_local).inverted()@full[par.name].inverted()@full[n]
            else: b.matrix_basis=b.bone.matrix_local.inverted()@full[n]
        return gap
