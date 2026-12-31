import glob,re,sys,json,numpy as np,subprocess,os
R='/tmp/sf/vsco/'
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','44100','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
def onset(x):
    e=np.abs(x).max(1);return int(np.argmax(e>e.max()*.06))
def f0(x):
    m=x.mean(1);s=onset(x)+6000;m=m[s:s+32768]
    if len(m)<8000:m=x.mean(1)[onset(x):]
    m=m-m.mean();n=len(m);S=np.fft.irfft(np.abs(np.fft.rfft(m*np.hanning(n),2*n))**2)[:n];lo,hi=44100//1100,44100//30
    S=S/S[0];c=S[lo:min(hi,n)];k=c.max();i=next(i for i in range(1,len(c)-1) if c[i]>.85*k and c[i]>=c[i-1] and c[i]>=c[i+1]);return 44100/(i+lo)
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
nm=lambda f:(lambda m:f"{N[round(m)%12]}{round(m)//12-1}{(m-round(m))*100:+.0f}")(69+12*np.log2(f/440))
if __name__=='__main__':
    for pat in sys.argv[1:]:
        for p in sorted(glob.glob(R+pat)):
            x=load(p)
            try:f=nm(f0(x))
            except Exception as e:f='?'
            print(os.path.basename(p),f,'len %.1f on %.2f pk %.2f'%(len(x)/44100,onset(x)/44100,np.abs(x).max()))
