"""Sound for episode 1, last shot. Everything but the voice is synthesised here. python shot5_sound.py voice.wav out.wav"""
import numpy as np,sys,wave
SR=48000; D=100/24; n=int(D*SR); rs=np.random.RandomState(5); t=np.arange(n)/SR
def filt(x,lo=None,hi=None,o=2):
    f=np.fft.rfftfreq(len(x),1/SR); g=np.ones(len(f))
    if hi: g/=np.sqrt(1+(f/hi)**(2*o))
    if lo: g/=np.sqrt(1+(lo/np.maximum(f,1))**(2*o))
    return np.fft.irfft(np.fft.rfft(x)*g,len(x))
norm=lambda x:x/np.abs(x).max(); nz=lambda lo,hi:norm(filt(rs.randn(n),lo,hi)); slow=lambda f,s:.5+.5*np.sin(2*np.pi*f*t+s)
wind=np.stack([nz(90,420)*(.5+.5*slow(.31,s))+.25*nz(500,1400)*slow(.23,s+1)**2 for s in(0,1.1)],1)*.085
hush=np.stack([nz(3500,9000) for _ in range(2)],1)*.006
# the plow: diesel, blade scraping the road, back wheels throwing slush. loudest at .55 s, going away to the left
near=np.exp(-((t-.55)/np.where(t<.55,.42,.85))**2)+.10*np.exp(-t/2.2); dop=1.04-.07/(1+np.exp(-(t-.55)*5)); ph=2*np.pi*np.cumsum(46*dop)/SR
eng=np.tanh(1.9*(np.sin(ph)+.7*np.sin(2*ph+.4)+.5*np.sin(3*ph)+.35*np.sin(4.5*ph)+.25*rs.randn(n))); eng=norm(filt(eng,38,650)); chat=1+.5*np.sin(2*np.pi*23*t+2*np.sin(2*np.pi*5*t)); scr=norm(nz(700,3800)*chat+.5*norm(filt(rs.randn(n),1650,2100,4))*chat); slush=nz(250,5000)
plow=(eng*.34+scr*.13+slush*.10)*near; pan=np.clip(.6-1.1*t/1.4,-.8,.6); a=(pan+1)*np.pi/4; plow=np.stack([plow*np.cos(a),plow*np.sin(a)],1)
def breath(at,d,g):
    u=np.clip((t-at)/d,0,1); return norm(filt(rs.randn(n),400,2200))*np.sin(np.pi*u)**1.5*g
br=(breath(1.12,.55,.030)+breath(3.45,.6,.018))[:,None]
w=wave.open(sys.argv[1]); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f')/32768; v=v-v.mean(); f=int(.03*SR); v[:f]*=np.linspace(0,1,f); v[-f:]*=np.linspace(1,0,f); i=int(1.86*SR); m=min(len(v),n-i); vo=np.zeros(n); vo[i:i+m]=v[:m]; vo=norm(filt(vo,85))*.62
e=int(.045*SR); ref=np.zeros(n); ref[e:]=filt(vo,300,2500)[:-e]*.05
mix=wind+hush+plow+br+(vo+ref)[:,None]; fi=int(.12*SR); mix[:fi]*=np.linspace(0,1,fi)[:,None]; fo=int(.45*SR); mix[-fo:]*=np.linspace(1,.0,fo)[:,None]; mix=np.tanh(mix*1.15)*.9
o=wave.open(sys.argv[2],'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes()); print('peak',round(np.abs(mix).max(),2),'voice ends',round(1.86+m/SR,2),'of',round(D,2))
