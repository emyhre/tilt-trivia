# Renders assets/drama.mp3, the "dun, dun, DUNNN" cue, from the VSCO 2 Community Edition samples (CC0, https://github.com/sgossner/VSCO-2-CE).
# Clone that repo to /tmp/sf/vsco first, then change the output paths at the end as needed.
import sys,glob,re,os,numpy as np,subprocess
from scan import load,onset,f0,R
from scipy.signal import fftconvolve,butter,sosfilt
from functools import lru_cache
SR=44100;rng=np.random.default_rng(3);NT={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def mid(n):m=re.match(r'([A-G]#?)(-?\d)',n);return NT[m[1]]+12*(int(m[2])+1)
@lru_cache(None)
def get(p):x=load(p);return x[max(0,onset(x)-150):]
@lru_cache(None)
def bank(pat):
    b=[]
    for p in glob.glob(R+pat):
        m=re.search(r'_([A-G]#?\d)_',os.path.basename(p));b.append((mid(m[1])+12,p))
    return sorted(b)
DUR=6.2;N=int(DUR*SR);bus=np.zeros((N,2));dry=np.zeros((N,2))
def put(x,at,gain,pan=0,wet=1.,to=None):
    i=int(at*SR);x=x[:N-i];p=(pan+1)*np.pi/4;y=x*gain*np.array([np.cos(p),np.sin(p)])*1.414;dry[i:i+len(y)]+=y;bus[i:i+len(y)]+=y*wet
def env(n,pts):
    t=np.arange(n)/SR;return np.interp(t,[a for a,_ in pts],[b for _,b in pts])[:,None]
def note(pat,n,at,g,pts,pan=0,glide=0,jit=.012):
    m=mid(n);b=bank(pat);q,p=min(b,key=lambda z:abs(z[0]-m)+.01*rng.random());x=get(p);L=int(pts[-1][0]*SR);r=2**((m-q)/12)
    ratio=r*2**(np.linspace(0,1,L)**1.6*glide/12);pos=np.cumsum(ratio)
    pos=pos[pos<len(x)-2];i=pos.astype(int);f=(pos-i)[:,None];y=x[i]*(1-f)+x[i+1]*f
    ref=np.sqrt((y[int(.02*SR):int(.35*SR)]**2).mean())+1e-6;y=y/ref*.1
    put(y*env(len(y),pts),at+abs(rng.normal(0,jit)),g,pan)
def hit(p,at,g,pts,pan=0,wet=1.,semi=0):
    x=get(R+p);L=int(pts[-1][0]*SR)
    if semi:pos=np.arange(int(min(L,len(x)/2**(semi/12)-2)))*2**(semi/12);i=pos.astype(int);x=x[i]
    x=x[:L];x=x/np.abs(x).max();put(x*env(len(x),pts),at,g,pan,wet)
VN='Strings/Violin Section/Trem/*_v2.wav';VA='Strings/Viola Section/trem/*v2*';VC='Strings/Cello Section/trem/*v2*';CB='Strings/Solo Contrabass/Trem/*v2*'
CS='Strings/Cello Section/susvib/*v3*';VS='Strings/Violin Section/susVib/*_v2.wav';ASus='Strings/Viola Section/susvib/*v3*'
if not glob.glob(R+ASus):ASus='Strings/Viola Section/susvib/*v2*'
TB='Brass/Tenor Trombone/sus/*v3*';TS='Brass/Tenor Trombone/stac/*v4*';TU='Brass/Tuba/sus/*v3*';HS='Brass/F Horn/stac/*v3*';HN='Brass/F Horn/sus/*v3*';TP='Brass/Trumpet/sus/*v3*';CSp='Strings/Cello Section/spic/*v2*';VSp='Strings/Viola Section/spic/*v2*'
P='Percussion/Timpani/';M='VSCO 1 Percussion/varMetal/'
H=[1.72,2.2,2.7]
# The swell: trembling strings that climb and grow, over a drum roll
sw=[(0,.03),(.5,.12),(1.1,.4),(1.6,1),(1.68,.9),(1.76,0)]
for k,(pat,ns,g) in enumerate([(CB,['C2'],1.1),(VC,['C3','F#3'],1.0),(VA,['A3','D#4'],.9),(VN,['F#4','A4','C5'],.85)]):
    for j,n in enumerate(ns):note(pat,n,0,g,sw,pan=[.35,.3,.05,-.4][k]+.08*j,glide=[0,0,2,3][k])
note(HN,'C3',.5,.5,[(0,0),(.5,.25),(1.08,1),(1.18,.8),(1.26,0)],-.2);note(TB,'F#3',.7,.45,[(0,0),(.4,.25),(.9,1),(1.0,.8),(1.06,0)],.2)
hit(P+'Rolls/Timpani3_Roll_v5_rr1_Sum.wav',0,.75,[(0,.04),(.8,.25),(1.6,1),(1.7,.8),(1.8,0)])
hit(M+'Cymbals/susp/susp_hit_softmall_roll3_ff.wav' if 0 else 'VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll4_fff_long.wav',0,.4,[(0,.01),(.7,.08),(1.3,.4),(1.65,1),(1.75,.25),(2.1,0)],.15)
# Dun, dun
def short(at,low,chord,g):
    e=[(0,1),(.14,.9),(.23,.3),(.34,0)]
    for o,pat,pan in [(2,TU,.25),(2,CB,.35)]:note(pat,low+'2',at,g*1.25,e,pan,jit=.004)
    for n,pan in zip(chord[:3],(.3,.15,.0)):note(TB,n,at,g*1.15,e,pan,jit=.005);note(CS,n,at,g*.8,e,.3,jit=.006);note(TS,n,at,g*.55,e,.2,jit=.004)
    for n,pan in zip(chord[1:],(-.3,-.15,-.4)):note(HN,n,at,g*.9,e,pan,jit=.005);note(ASus,n,at,g*.7,e,0,jit=.006)
    for n in chord[-2:]:note(TP,n,at,g*.5,e,-.1,jit=.005);note(VS,n[:-1]+str(int(n[-1])+1),at,g*.6,e,-.4,jit=.008)
    hit('Percussion/BDrumNewhit_v7_rr1_Sum.wav',at,g*.8,[(0,1),(.3,.5),(.7,0)])
short(H[0],'C',['C3','G3','C4','D#4'],1.0);hit(P+'Timpani3_Hit_v4_rr1_Sum.wav',H[0],.95,[(0,1),(.35,.5),(.6,0)],semi=-1)
short(H[1],'B',['B2','F#3','B3','D4'],1.12);hit(P+'Timpani2_Hit_v4_rr1_Sum.wav',H[1],1.05,[(0,1),(.35,.5),(.6,0)],semi=1)
# DUNNN
t=H[2];e=[(0,1),(.25,.82),(.9,.9),(1.5,.75),(2.5,.22),(3.3,0)];b=[(0,1),(.2,.8),(.8,.85),(1.4,.62),(2.2,.15),(2.8,0)]
for n,pat,g,pan in [('F#1',CB,1.5,.35),('F#2',TU,1.5,.25),('F#2',TB,1.4,.3),('C3',TB,1.3,.2),('F#3',TB,1.2,.1),('A3',HN,1.15,-.3),('C4',HN,1.15,-.15),('D#4',HN,1.0,-.4),('A3',TP,.6,-.05),('D#4',TP,.6,-.1),('F#4',TP,.62,.05),
 ('F#2',CS,1.1,.3),('C3',CS,1.1,.35),('A3',ASus,.9,.05),('D#4',ASus,.9,.1)]:note(pat,n,t,g*1.05,b if pat in(TB,TU,HN,TP) else e,pan,jit=.006)
for n,pat,g,pan in [('F#3',VC,.8,.3),('C4',VA,.8,.05),('A4',VN,.8,-.35),('C5',VN,.8,-.45),('F#5',VN,.75,-.3)]:note(pat,n,t,g,e,pan)
hit(P+'Timpani5_Hit_v4_rr1_Sum.wav',t,1.35,[(0,1),(1,.6),(2.4,0)]);hit(P+'Rolls/Timpani5_Roll_v4_rr1_Sum.wav',t+.12,.55,[(0,.5),(.9,.8),(1.6,.4),(2.6,0)])
hit('Percussion/BDrumNewhit_v7_rr2_Sum.wav',t,1.3,[(0,1),(1.5,.5),(3,0)]);hit(M+'Cymbals/clash/crash_hit_fff_loose.wav',t-.0,.55,[(0,1),(.8,.5),(3,0)],.1)
hit(M+'Gong/gong_hit_fff.wav',t-.02,.6,[(0,.8),(1,.9),(2.4,.4),(3.5,0)],-.1)
# A concert hall
n=int(2.4*SR);tt=np.arange(n)/SR;ir=rng.normal(size=(n,2))*np.exp(-tt/.36)[:,None]
sos=butter(2,[180,5200],'band',fs=SR,output='sos');ir=sosfilt(sos,ir,axis=0);pre=int(.022*SR);ir=np.vstack([np.zeros((pre,2)),ir]);ir/=np.sqrt((ir**2).sum(0))
duck=env(N,[(0,1),(H[0]+.3,1),(H[0]+.42,.55),(H[1],1),(H[1]+.3,1),(H[1]+.42,.5),(H[2],1),(DUR,1)])
wet=np.stack([fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1)
y=dry+.34*wet*duck
y=sosfilt(butter(2,38,'high',fs=SR,output='sos'),y,axis=0)
y+=.35*sosfilt(butter(1,[1200,6000],'band',fs=SR,output='sos'),y,axis=0)  # presence for phone speakers
# Level: slow, gentle ride plus a look-ahead limiter, so nothing distorts
from scipy.ndimage import maximum_filter1d,uniform_filter1d
y/=np.abs(y).max()
r=np.sqrt(uniform_filter1d((y**2).mean(1),int(.12*SR)))+1e-5;th=np.percentile(r,75);g=np.where(r>th,(th/r)**.3,1);y*=g[:,None]
y*=.23/np.sqrt((y[int(2.8*SR):int(3.6*SR)]**2).mean())
C=.89;pk=maximum_filter1d(np.abs(y).max(1),int(.012*SR));g=np.minimum(1,C/pk);g=uniform_filter1d(g,int(.008*SR));y*=g[:,None];print('most the limiter pulls down: %.1f dB, share of time %.1f%%'%(20*np.log10(g.min()),100*(g<.99).mean()));y=np.clip(y,-.95,.95)
y*=env(N,[(0,1),(DUR-.7,1),(DUR,0)])
y[:200]*=np.linspace(0,1,200)[:,None]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar','44100','-i','-','-c:a','pcm_s16le','/home/claude/snd/drama.wav'],input=y.astype(np.float32).tobytes(),check=True)
subprocess.run('ffmpeg -y -v error -i /home/claude/snd/drama.wav -c:a libmp3lame -b:a 96k -joint_stereo 1 /home/claude/snd/drama.mp3',shell=True,check=True)
for i in range(0,62,2):s=y[int(i/10*SR):int((i+2)/10*SR)];print('%.1f rms %.2f pk %.2f'%(i/10,np.sqrt((s**2).mean()),np.abs(s).max()),end=' | ')
print(os.path.getsize('/home/claude/snd/drama.mp3'))
