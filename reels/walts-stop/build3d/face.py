# face.py : Walt's expressions. pushes the head mesh and the beard around with soft fields, so skin, paint and hair move together
import bpy,numpy as np
S=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
def fields(q):
    x,y,z=q.T; X=np.abs(x); g=np.sign(x); fr=S(.02,.22,z); G=lambda cx,cy,sx,sy:np.exp(-.5*(((X-cx)/sx)**2+((y-cy)/sy)**2))*fr; o=np.zeros_like(x); F={}; v=lambda a,b,c:np.stack([a,b,c],1)
    corner=G(.150,-.070,.060,.055); cheek=G(.235,.165,.085,.085); lidlow=G(.170,.315,.075,.030); brow_in=G(.095,.530,.055,.060); brow=G(.185,.520,.100,.055); brow_out=G(.275,.485,.055,.055); lip_up=G(0,-.015,.10,.035); lip_lo=G(0,-.115,.10,.035); nose=G(.095,.135,.045,.045); mid=np.exp(-.5*((x/.045)**2+((y-.50)/.06)**2))*fr
    crease=lambda cx,sl,y0,y1,w:np.exp(-.5*((X-cx-sl*(y-y0))/w)**2)*S(y0-.05,y0+.02,y)*S(y1+.05,y1-.02,y)*fr
    crow=sum(np.exp(-.5*((y-.372-a*(X-.265))/.0065)**2) for a in(-.35,.15,.62))*S(.262,.285,X)*S(.355,.315,X)*fr
    F['smile']=v(g*(.032*corner+.012*cheek),.050*corner+.030*cheek+.014*lidlow,-.014*corner+.022*cheek)+v(o,o,-.010*crease(.165,-.28,-.05,.13,.011)-.0045*crow)
    F['wince']=v(-g*(.022*brow_in)+g*.030*corner,-.056*brow_in-.030*brow+.012*brow_out+.040*cheek+.020*lidlow-.004*corner+.016*lip_up+.012*lip_lo+.018*nose,.016*brow_in+.020*cheek+.008*mid-.004*corner)+v(o,o,-.014*crease(.028,.05,.43,.57,.009)-.009*crow-.013*crease(.165,-.28,-.05,.13,.011))
    F['up']=v(o,.040*brow_in+.052*brow+.030*brow_out,o)
    F['worry']=v(-g*.010*brow_in,.050*brow_in-.012*brow_out,.004*brow_in)
    F['press']=v(g*.010*corner,-.012*lip_up+.018*lip_lo-.010*corner,-.012*(lip_up+lip_lo))
    F['puff']=v(g*.020*G(.20,.02,.07,.07),o,.018*G(.18,.0,.08,.07)+.012*(lip_up+lip_lo))
    ey=y-.366; w=np.exp(-.5*(((X-.172)/.082)**2+(ey/.056)**2))*fr; F['shut']=v(o,-ey*w*.97,.012*w*np.exp(-.5*(ey/.030)**2)*0); return F
class Face:
    def __init__(s,W):
        s.h=next(o for o in W.obs if o.name.startswith('Head')); me=s.h.data; n=len(me.vertices); c=np.empty(n*3,'f'); me.vertices.foreach_get('co',c); s.c=c.reshape(-1,3); s.F=fields(s.q(s.c)); on=sum(np.abs(f).sum(1) for f in s.F.values())>1e-5; s.on=on; s.F={k:f[on].astype('f') for k,f in s.F.items()}
        b=next(o for o in W.obs if o.name.startswith('beard')); s.b=b.data; m=len(s.b.attributes['position'].data); a=np.empty(m*3,'f'); s.b.attributes['position'].data.foreach_get('vector',a); s.bc=a.reshape(-1,3); root=np.repeat(s.bc[::3],3,0); s.B={k:f.astype('f') for k,f in fields(s.q(root)).items()}
        # eyes: wet, and able to look sideways
        q=s.q(s.c); X,y,z=np.abs(q[:,0]),q[:,1],q[:,2]; at=lambda k,v:me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',v.astype('f')); r=((X-.170)/.074)**2+((y-.372)/.040)**2; at('gz',(z>.1)*S(1.7,.35,r)); at('wet',(z>.1)*S(1.15,.75,r))
        m=me.materials[0]; N=m.node_tree; L=N.links.new; p=N.nodes['Principled BSDF']; t=next(n for n in N.nodes if n.type=='TEX_IMAGE'); u=t.inputs[0].links[0].from_socket; g=N.nodes.new('ShaderNodeAttribute'); g.attribute_name='gz'; s.gx=N.nodes.new('ShaderNodeValue'); s.gy=N.nodes.new('ShaderNodeValue'); cx=N.nodes.new('ShaderNodeCombineXYZ'); L(s.gx.outputs[0],cx.inputs[0]); L(s.gy.outputs[0],cx.inputs[1]); sc_=N.nodes.new('ShaderNodeVectorMath'); sc_.operation='SCALE'; L(cx.outputs[0],sc_.inputs[0]); L(g.outputs['Fac'],sc_.inputs['Scale']); ad=N.nodes.new('ShaderNodeVectorMath'); L(u,ad.inputs[0]); L(sc_.outputs[0],ad.inputs[1]); L(ad.outputs[0],t.inputs[0])
        w=N.nodes.new('ShaderNodeAttribute'); w.attribute_name='wet'; mr=N.nodes.new('ShaderNodeMapRange'); L(w.outputs['Fac'],mr.inputs[0]); mr.inputs[3].default_value=.52; mr.inputs[4].default_value=.10; L(mr.outputs[0],p.inputs['Roughness'])
    q=staticmethod(lambda c:np.stack([c[:,0]/.218,(c[:,2]-.743)/.218,(-c[:,1]+.040)/.218],1).astype('d'))
    def set(s,look=0,lift=0,**k):
        """look: + is Walt's left. everything else 0..1"""
        def mix(F,c): d=sum(F[n]*float(v) for n,v in k.items()); return c+np.stack([d[:,0],-d[:,2],d[:,1]],1)*.218
        if not k: k=dict(smile=0)
        c=s.c.copy(); c[s.on]=mix(s.F,s.c[s.on]); me=s.h.data; me.vertices.foreach_set('co',c.astype('f').ravel()); me.update(); s.b.attributes['position'].data.foreach_set('vector',mix(s.B,s.bc).astype('f').ravel()); s.b.update_tag(); s.gx.outputs[0].default_value=-.012*look; s.gy.outputs[0].default_value=-.006*lift
def blink(t,at,d=.26): u=(t-at)/d; return float(S(0,.35,u)*S(1,.5,u))
if __name__=='__main__':
    import sys,time,math; T0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'.'); from yard import *; from actor import Walt,FLOOR
    W=Walt(D+'walt2.blend'); f=Face(W); print('face',round(time.time()-T0,1)); W.solve(hands={'R':(-.29,-.08,-.24),'L':(.29,-.08,-.24)},feet={'L':(.13,0,0,R(8)),'R':(-.13,0,0,R(-8))})
    sky(.35); light('AREA',(1.2,-1.6,1.6),(1.,.72,.45),40,.6,(0,0,.75)); light('AREA',(-1.6,-1.2,1.2),(.5,.7,1.),45,1,(0,0,.7)); c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); sc.camera=k; k.location=(.35,-1.75,.86); k.rotation_euler=(V((0,0,.79))-k.location).to_track_quat('-Z','Y').to_euler(); c.lens=95; sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.resolution_x=330; sc.render.resolution_y=400; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=True
    for i,q in enumerate((dict(),dict(smile=1),dict(smile=.7,up=.7,look=1),dict(wince=1,shut=.55),dict(wince=1,shut=1,press=1),dict(worry=1,up=.3,press=.6),dict(shut=1),dict(puff=1,look=-1))): f.set(**q); sc.render.filepath=D+'fc%d.png'%i; bpy.ops.render.render(write_still=True)
    print(round(time.time()-T0,1))
