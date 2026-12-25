# neckfix.py : closes the join between Walt's head and the coat. walt2.blend -> walt3.blend
import bpy,numpy as np,bmesh; from mathutils import Vector as V; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.open_mainfile(filepath=D+'walt2.blend'); O=bpy.data.objects; body,head,neck=O['Body'],O['Head'],O['Neck']; me=body.data
def arr(m): c=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',c); return c.reshape(-1,3).astype('d')
c=arr(me); nc=arr(neck.data); print('neck',nc.min(0).round(3),nc.max(0).round(3),[g.name for g in neck.vertex_groups]); cx,cy=(nc[:,:2].min(0)+nc[:,:2].max(0))/2
hv=arr(head.data); vs=[tuple(p) for p in hv]+[tuple(p) for p in nc]; k=len(hv); fs=[tuple(p.vertices) for p in head.data.polygons]+[tuple(i+k for i in p.vertices) for p in neck.data.polygons]; T=BVHTree.FromPolygons(vs,fs)
bm=bmesh.new(); bm.from_mesh(me); rim=[v.index for v in bm.verts if v.is_boundary and v.co.z>.58 and abs(v.co.x)<.12]; 
seen=set(); comps=[]; bm.verts.ensure_lookup_table(); R_=set(rim)
for i in rim:
    if i in seen: continue
    st=[i]; q=[]; seen.add(i)
    while st:
        a=st.pop(); q.append(a)
        for e in bm.verts[a].link_edges:
            j=e.other_vert(bm.verts[a]).index
            if e.is_boundary and j in R_ and j not in seen: seen.add(j); st.append(j)
    comps.append(q)
comps.sort(key=len,reverse=True); print('loops',[(len(q),c[q].min(0).round(3).tolist(),c[q].max(0).round(3).tolist()) for q in comps[:6]]); rim=[i for i in comps[0] if c[i,2]>.60]
print('rim',len(rim),c[rim].min(0).round(3),c[rim].max(0).round(3))
kd=KDTree(len(rim)); [kd.insert(c[i],i) for i in rim]; kd.balance(); near=[i for i in np.where((c[:,2]>.52)&(np.hypot(c[:,0]-cx,c[:,1]-cy)<.14))[0]]
FALL=.052; reach={}
import heapq   # distance along the skin, so the folded collar next to it stays where it is
bm.verts.ensure_lookup_table(); h=[(0.,i) for i in rim]; heapq.heapify(h); dist={i:0. for i in rim}
while h:
    d,i=heapq.heappop(h)
    if d>dist[i]: continue
    for e in bm.verts[i].link_edges:
        j=e.other_vert(bm.verts[i]).index; q=d+e.calc_length()
        if q<FALL and q<dist.get(j,9): dist[j]=q; heapq.heappush(h,(q,j))
ids=np.array(sorted(dist)); d=np.array([dist[i] for i in ids]); gap=np.zeros(len(ids)); dr=np.zeros((len(ids),3))
for n,i in enumerate(ids):
    p=V(c[i]); a=V((cx,cy,p.z)); u=(a-p); L=u.length; u.normalize(); hit=T.ray_cast(p+u*-.012,u,L+.012); dr[n]=u; gap[n]=(hit[3]-.012) if hit[0] else min(.02,L*.3)
gap=np.clip(gap,-.012,.045); pos=c[ids]; kd2=KDTree(len(ids)); [kd2.insert(p,n) for n,p in enumerate(pos)]; kd2.balance(); sm=np.array([np.mean([gap[m] for _,m,_ in kd2.find_n(p,40)]) for p in pos])
s=np.clip(1-d/FALL,0,1); w=s*s*(3-2*s); c2=c.copy(); c2[ids]+=dr*((sm+.0035*np.clip(1-d/.010,0,1)-.0022*np.exp(-((d-.022)/.012)**2))*w)[:,None]; me.vertices.foreach_set('co',c2.astype('f').ravel()); print('moved',len(ids),'gap',sm.min().round(3),sm.max().round(3))
g=body.vertex_groups.get('neck') or body.vertex_groups.new(name='neck')
gh=body.vertex_groups.get('head') or body.vertex_groups.new(name='head'); gn={x.index:x.name for x in head.vertex_groups}; low=np.where(hv[:,2]<.72)[0]
class NH:
    def __init__(s): s.k=KDTree(len(low)); [s.k.insert(hv[i],int(i)) for i in low]; s.k.balance()
    def find(s,p): return s.k.find(p)
near_h=NH()
for i,q in zip(ids,w):
    for e in me.vertices[int(i)].groups: e.weight*=1-q*.9
    k_=int(near_h.find(c2[i])[1]); ws={gn[e.group]:e.weight for e in head.data.vertices[k_].groups}; t_=sum(ws.values()) or 1
    g.add([int(i)],float(q*.9*ws.get('neck',0)/t_),'REPLACE'); gh.add([int(i)],float(q*.9*ws.get('head',0)/t_),'REPLACE')
r=np.hypot(c2[:,0]-cx,c2[:,1]-cy); in_=np.zeros(len(c)); in_[ids]=np.clip(s*2.2,0,1); front=(np.abs(c2[:,0])<.075)&(c2[:,2]>.44)&(r<.12+.6*np.clip(.52-c2[:,2],0,1))&(c2[:,1]<cy+.02)&(np.abs(c2[:,0])<.028+.40*np.clip(c2[:,2]-.44,0,1)); in_=np.maximum(in_,front*1.); me.attributes.new('bareskin','FLOAT','POINT').data.foreach_set('value',in_.astype('f'))
# plug behind the little hole under the chin
ys=[]
for x in np.linspace(-.02,.02,9):
    for z in np.linspace(.622,.655,9):
        t=T.ray_cast(V((x,-.4,z)),V((0,1,0))); ys.append((round(x,3),round(z,3),round(t[0].y,3) if t[0] else None))
print([q for q in ys if abs(q[0])<.012]); 
# skin patch fitted to the surface around the hole
bt=BVHTree.FromPolygons([tuple(p) for p in hv]+[tuple(p) for p in c2],[tuple(p.vertices) for p in head.data.polygons]+[tuple(q+k for q in p.vertices) for p in me.polygons]); P_=[]
for x in np.linspace(-.024,.024,25):
    for z in np.linspace(.626,.660,25):
        t=bt.ray_cast(V((x,-.4,z)),V((0,1,0)))
        if t[0] and t[0].y<.012: P_.append((x,z,t[0].y))
P_=np.array(P_); B=lambda x,z:np.stack([np.ones_like(x),x,z-.645,x*x*40,x*(z-.645)*40,(z-.645)**2*40],-1); wt=np.ones(len(P_))
for _ in range(12): co_=np.linalg.lstsq(B(P_[:,0],P_[:,1])*wt[:,None],P_[:,2]*wt,rcond=None)[0]; e_=P_[:,2]-B(P_[:,0],P_[:,1])@co_; wt=np.where(e_>0,np.exp(-(e_/.0015)**2),1.)+1e-4
print('fit',np.abs(e_[e_<.002]).max().round(4),len(P_)); m_=41; gx,gz=np.meshgrid(np.linspace(-1,1,m_),np.linspace(-1,1,m_)); rr=np.hypot(gx,gz); x=gx*.019; z=.646+gz*.015; y=B(x.ravel(),z.ravel())@co_-.0011+.0045*np.clip((rr.ravel()-.45)/.5,0,1.4)**2
pm=bpy.data.meshes.new('ChinPlug'); pm.from_pydata([tuple(q) for q in np.stack([x.ravel(),y,z.ravel()],1)],[],[(j_*m_+i_,j_*m_+i_+1,(j_+1)*m_+i_+1,(j_+1)*m_+i_) for j_ in range(m_-1) for i_ in range(m_-1)]); pm.shade_smooth(); o=bpy.data.objects.new('ChinPlug',pm); bpy.context.scene.collection.objects.link(o); pm.materials.append(head.data.materials[0]); vs_=np.stack([x.ravel(),y,z.ravel()],1); hf0=np.empty(len(hv)*4,'f'); head.data.attributes['fill'].data.foreach_get('color',hf0); hf0=hf0.reshape(-1,4); nn=[[q[1] for q in near_h.k.find_n(p,30)] for p in vs_]
pm.attributes.new('fill','FLOAT_COLOR','POINT').data.foreach_set('color',np.array([hf0[q].mean(0) for q in nn]).astype('f').ravel()); pm.attributes.new('w','FLOAT','POINT')
vh,vn=o.vertex_groups.new(name='head'),o.vertex_groups.new(name='neck')
for i_,q in enumerate(nn): ws={gn[e.group]:e.weight for e in head.data.vertices[q[0]].groups}; t_=sum(ws.values()) or 1; vh.add([i_],ws.get('head',0)/t_,'REPLACE'); vn.add([i_],ws.get('neck',0)/t_,'REPLACE')
o.parent=O['Rig']; m=o.modifiers.new('a','ARMATURE'); m.object=O['Rig']
a=head.data.attributes['w']; q=np.empty(len(hv),'f'); a.data.foreach_get('value',q); q*=np.clip((hv[:,2]-.652)/.008,0,1)+(hv[:,1]>.045); a.data.foreach_set('value',np.clip(q,0,1).astype('f'))
def ga(m,k,d): a=m.attributes[k].data; q=np.empty(len(a)*d,'f'); a.foreach_get('color' if d==4 else 'value',q); return q.reshape(-1,d) if d==4 else q
hf=ga(head.data,'fill',4); bf=ga(me,'fill',4); mix_=np.clip(1-(d-.012)/.016,0,1); near=np.array([int(near_h.find(p)[1]) for p in c2[ids]]); bf[ids]=bf[ids]*(1-mix_[:,None])+hf[near]*mix_[:,None]; me.attributes['fill'].data.foreach_set('color',bf.ravel())
for k_ in('wf','wb'): q=ga(me,k_,1); q[ids]*=1-mix_; me.attributes[k_].data.foreach_set('value',q)
bpy.ops.wm.save_as_mainfile(filepath=D+'walt3.blend')
