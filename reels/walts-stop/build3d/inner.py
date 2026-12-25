# which vertices can never be seen from outside (hidden inner layer)
import bpy,numpy as np,math; from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.ply_import(filepath=D+'wa-f.ply'); me=bpy.context.object.data; t=BVHTree.FromObject(bpy.context.object,bpy.context.evaluated_depsgraph_get())
dirs=[]; g=(1+5**.5)/2
for i in range(48): z=1-2*(i+.5)/48; r=math.sqrt(1-z*z); a=2*math.pi*i/g; dirs.append(V((r*math.cos(a),r*math.sin(a),z)))
out=np.zeros(len(me.vertices),bool)
for v in me.vertices:
    p=v.co+v.normal*.0015
    for d in dirs:
        if d.dot(v.normal)>.05 and t.ray_cast(p,d)[0] is None: out[v.index]=1; break
lin=np.zeros(len(out),bool)
for i in np.where(~out)[0]:
    v=me.vertices[int(i)]; h=t.ray_cast(v.co-v.normal*.002,-v.normal)
    if h[0] is not None and h[3]<.045: lin[i]=1
print('lining',lin.sum()); np.save(D+'wa-lining.npy',lin); y=np.array([v.co.y for v in me.vertices]); print('seen',out.sum(),'hidden',(~out).sum())
for a in np.arange(-.95,.95,.2): q=(y>=a)&(y<a+.2); print(round(a,2),'hidden share',round((~out[q]).mean(),2))
