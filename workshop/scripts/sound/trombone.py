# Renders assets/trombone.mp3, the sad trombone, from the VSCO 2 Community Edition tenor trombone (CC0, https://github.com/sgossner/VSCO-2-CE).
import sys,numpy as np,subprocess;
from scan import load,onset,R
from scipy.signal import fftconvolve,butter,sosfilt
SR=44100;D=4.0;N=int(D*SR);out=np.zeros(N);rng=np.random.default_rng(5)
B=R+'Brass/Tenor Trombone/sus/tenortbn_sus_';I=lambda t,p:np.interp(t,[a for a,_ in p],[b for _,b in p])
def note(f,at,L,semi,amp,wah,vib=None):  # semi, amp, wah and vib are curves over time: semitones, loudness, how open the plunger is (0-1), wobble depth in semitones
    x=load(B+f).mean(1);x=x[max(0,onset(x[:,None])-60):];n=int(L*SR);t=np.arange(n)/SR
    s=I(t,semi)+(I(t,vib)*np.sin(2*np.pi*5.1*t-1.2) if vib else 0);pos=np.cumsum(2**(s/12));k=pos.astype(int);assert k[-1]<len(x)-2,f
    y=x[k]*(1-(pos-k))+x[k+1]*(pos-k);y/=np.sqrt((y[int(.08*SR):int(.3*SR)]**2).mean())
    w=I(t,wah)
    if vib:w=np.clip(w+.35*I(t,vib)*np.sin(2*np.pi*5.1*t-1.2),0,1)
    # plunger mute: a resonant low-pass whose peak opens and shuts (state-variable filter)
    fc=380*(2600/380)**w;g=np.tan(np.pi*fc/SR);q=1/3.0;lo=np.empty(n);a=b=0.;bp=np.empty(n)
    for i in range(n):
        G=g[i];h=(y[i]-(q+G)*a-b)/(1+G*(q+G));v=G*h+a;a=v+G*h;u=G*v+b;b=u+G*v;lo[i]=u;bp[i]=v
    z=.75*lo+.55*bp+.26*y*w**1.5
    z*=I(t,amp);i=int(at*SR);z=z[:N-i];out[i:i+len(z)]+=z
S=.47;A=[(0,0),(.03,1),(.26,.85),(.36,.5),(.43,0)];W=[(0,.05),(.17,.85),(.27,.75),(.42,.1)]
note('D#3_v3_1.wav',0,.45,[(0,-1.6),(.08,-1),(.45,-1.05)],A,W)
note('C#3_v3_1.wav',S,.45,[(0,-.6),(.08,0),(.45,-.05)],A,W)
note('C3_v3_1.wav',2*S,.45,[(0,-.6),(.08,0),(.45,-.08)],A,W)
note('C3_v3_1.wav',3*S+.03,2.1,[(0,-1.8),(.12,-1),(.8,-1.05),(1.35,-1.9),(1.9,-3.6),(2.1,-4.2)],[(0,0),(.05,1),(.9,1),(1.5,.7),(2.05,0)],[(0,.05),(.25,.95),(1.0,.75),(1.6,.4),(2.1,.05)],[(0,0),(.25,.15),(.6,.6),(1.4,.8),(2.1,.6)])
n=int(.9*SR);ir=rng.normal(size=n)*np.exp(-np.arange(n)/SR/.16);ir=sosfilt(butter(2,[250,4500],'band',fs=SR,output='sos'),ir);ir/=np.sqrt((ir**2).sum())
y=out+.2*np.r_[np.zeros(700),fftconvolve(out,ir)][:N];y=sosfilt(butter(2,90,'high',fs=SR,output='sos'),y)
y/=np.abs(y).max();print('crest',1/np.sqrt((y[int(1.7*SR):int(2.3*SR)]**2).mean()));y*=.8;t=np.arange(N)/SR;y*=I(t,[(0,1),(D-.3,1),(D,0)])
O=sys.argv[1] if len(sys.argv)>1 else '/home/claude/snd/trombone'
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','1','-ar','44100','-i','-',O+'.wav'],input=y.astype(np.float32).tobytes(),check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',O+'.wav','-b:a','72k',O+'.mp3'],check=True)
for i in range(40):s=y[int(i/10*SR):int((i+1)/10*SR)];print('%.2f'%np.sqrt((s**2).mean()),end=' ')
# pitch track
print()
for c in (.2,.67,1.14,1.75,2.1,2.5,2.9,3.2):
    m=y[int(c*SR):int(c*SR)+6000];m=m-m.mean();z=np.correlate(m,m,'full')[len(m)-1:];l=80+np.argmax(z[80:300]);print(c,'%.0f Hz'%(SR/l),end=' | ')
