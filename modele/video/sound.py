import numpy as np, wave, sys
sys.path.insert(0,'.')
import importlib
mod=importlib.import_module(sys.argv[1] if len(sys.argv)>1 else 'render')
SCENES,CUES=mod.R.SCENES if hasattr(mod,'R') else mod.SCENES, mod.R.CUES if hasattr(mod,'R') else mod.CUES
SR=44100
total=sum(d for _,_,d in SCENES)
N=int(total*SR)+SR
out=np.zeros(N)
def env(n,a=0.005,r=0.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def tone(f,d,r=0.15,a=0.004,harm=(1,.3,.1)):
    n=int(d*SR); t=np.arange(n)/SR
    s=sum(h*np.sin(2*np.pi*f*(k+1)*t) for k,h in enumerate(harm))
    return s*env(n,a,r)
def add(sig,t,g):
    i=int(t*SR); out[i:i+len(sig)]+=g*sig[:N-i]
# music: plucked arpeggios, 96 bpm
beat=60/96; chords=[(261.6,329.6,392.0),(196.0,246.9,293.7),(220.0,261.6,329.6),(174.6,220.0,261.6)]
k=0; t=0.0
while t<total-1.0:
    ch=chords[(k//8)%4]; f=ch[[0,1,2,1][k%4]]*(2 if k%8>=4 else 1)
    add(tone(f,0.6,r=0.25,harm=(1,.25,.08)),t,0.10)
    if k%4==0: add(tone(ch[0]/2,1.4,r=0.6,harm=(1,.2)),t,0.12)
    k+=1; t+=beat/2
# sfx
fx={'pop':lambda: tone(880,0.12,r=0.04,harm=(1,.5))*0.9,
    'tick':lambda: tone(1320,0.08,r=0.02,harm=(1,)),
    'whoosh':lambda: np.random.default_rng(1).normal(0,1,int(.25*SR))*np.sin(np.linspace(0,np.pi,int(.25*SR)))**2*0.25,
    'win':lambda: np.concatenate([tone(f,0.18,r=0.12) for f in (523.3,659.3,784.0)]+[tone(1046.5,0.6,r=0.3)]),
    'buzz':lambda: np.sign(np.sin(2*np.pi*110*np.arange(int(.35*SR))/SR))*env(int(.35*SR),.005,.15)*0.35}
t0=0
for name,_,d in SCENES:
    for dt,kind in CUES.get(name,[]): add(fx[kind](),t0+dt,0.45)
    t0+=d
# fade out end
fo=int(1.5*SR); e=int(total*SR); out[e-fo:e]*=np.linspace(1,0,fo); out[e:]=0
out=out[:e]; out/=max(1e-9,np.abs(out).max())/0.85
w=wave.open(sys.argv[2] if len(sys.argv)>2 else 'sound.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
print(total)
