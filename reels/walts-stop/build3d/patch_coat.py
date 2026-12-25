# patch_coat.py : a piece of the same cloth behind the small holes in the back hem of Walt's coat, in walt2.blend
import bpy,bmesh,numpy as np; from mathutils.kdtree import KDTree
P='/tmp/claude-0/s/371896340450/scratchpad/tsg/walt2-holes.blend'; bpy.ops.wm.open_mainfile(filepath=P); B=bpy.data.objects['Body']; b=bmesh.new(); b.from_mesh(B.data); b.verts.ensure_lookup_table()
O=[v for v in b.verts if abs(v.co.x)<.11 and -.036<v.co.z<.12 and v.co.y>.10 and v.normal.y>.6]; mx={}
for v in O: k=(round(v.co.x/.012),round(v.co.z/.012)); mx[k]=max(mx.get(k,-9),v.co.y)
O=[v for v in O if v.co.y>mx[(round(v.co.x/.012),round(v.co.z/.012))]-.004 and v.co.y>.19]; X=np.array([v.co for v in O]); f=lambda x,z:np.stack([1+0*x,x,z,x*x,x*z,z*z,x**4,z**3],-1); c,*_=np.linalg.lstsq(f(X[:,0],X[:,2]),X[:,1],rcond=None); print('outer',len(O),'fit error',np.abs(f(X[:,0],X[:,2])@c-X[:,1]).max())
U=[(u,np.linalg.lstsq(np.c_[np.ones(len(O)),X[:,0],X[:,2]],np.array([v.link_loops[0][u].uv for v in O]),rcond=None)[0]) for u in b.loops.layers.uv]
T=KDTree(len(O)); [T.insert(v.co,i) for i,v in enumerate(O)]; T.balance(); g={}; xs=np.linspace(-.055,.055,23); zs=np.linspace(-.026,.075,21)
for i,x in enumerate(xs):
    for j,z in enumerate(zs): s=O[T.find((x,float(f(np.array(x),np.array(z))@c),z))[1]]; n=b.verts.new((x,float(f(np.array(x),np.array(z))@c)-.0016,z),s); n.co=(x,float(f(np.array(x),np.array(z))@c)-.0016,z); g[i,j]=n
for i in range(len(xs)-1):
    for j in range(len(zs)-1):
        q=b.faces.new((g[i,j],g[i,j+1],g[i+1,j+1],g[i+1,j])); q.smooth=True; q.normal_update()
        if q.normal.y<0: q.normal_flip()
        for l in q.loops:
            for u,m in U: l[u].uv=np.array([1,l.vert.co.x,l.vert.co.z])@m
b.to_mesh(B.data); b.free(); B.data.update(); bpy.ops.wm.save_as_mainfile(filepath=P.replace('-holes',''))
