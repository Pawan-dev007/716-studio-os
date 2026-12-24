import numpy as np, subprocess, os, glob
from scipy import signal
SR=48000
import shutil
FF=os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
_cache={}
def load(path):
    if path in _cache: return _cache[path].copy()
    raw=subprocess.run([FF,'-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,dtype=np.float32).reshape(-1,2).copy()
    _cache[path]=a
    return a.copy()
def env(a,win=0.01):
    m=np.abs(a).max(axis=1); n=int(SR*win)
    k=len(m)//n
    return m[:k*n].reshape(k,n).max(axis=1)
def onset(a,thr_db=-24):
    """time (s) of first transient: envelope crosses peak+thr_db"""
    e=env(a,0.005); pk=e.max()+1e-9
    idx=np.argmax(e>pk*10**(thr_db/20))
    return idx*0.005
def peak_t(a):
    e=env(a,0.01); return np.argmax(e)*0.01
def rms_db(a): return 20*np.log10(np.sqrt((a**2).mean())+1e-9)
def stats(path):
    a=load(path); e=env(a,0.05)
    e_db=20*np.log10(e+1e-6)
    return dict(dur=len(a)/SR, rms=rms_db(a), peak=20*np.log10(np.abs(a).max()+1e-9),
                onset=onset(a), peak_t=peak_t(a), crest=20*np.log10(np.abs(a).max()+1e-9)-rms_db(a),
                steady=float(np.std(e_db[e_db>-60])) if (e_db>-60).any() else 99)
def takes(name): return sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),"sfx",f"{name}__*.mp3")))
