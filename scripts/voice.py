#!/usr/bin/env python3
"""Adjust the pacing of an approved narration take without re-recording it.
  voice.py show words.json                      numbered words with the pause after each
  voice.py retime take.wav words.json out.wav --speed 1.05 --pause 8=.6 21=.95
  voice.py retime take.wav words.json out.wav --speed .9 0-29=1      slower, but words 0 to 29 as recorded
--speed 1.05 is 5% faster, .9 is 10% slower; pitch stays the same. Ranges work best from sentence start to sentence end.
--pause N=S makes the silence after word N last S seconds.
Pauses you do not name keep their proportion. words.json: {"words":[{"text","start","end"}]} from any transcription with word times.
Always start from the original take, so quality is lost only once. Also writes out.words.json with the new times."""
import sys,json,argparse,subprocess,tempfile,os,numpy as np,soundfile as sf
def words(p):
    d=json.load(open(p)); d=d['words'] if isinstance(d,dict) else d; return [w for w in d if w.get('type','word')=='word']
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); s=p.add_subparsers(dest='c',required=True)
    q=s.add_parser('show'); q.add_argument('words'); q=s.add_parser('retime'); [q.add_argument(x) for x in('take','words','out')]; q.add_argument('--speed',nargs='*',default=['1']); q.add_argument('--pause',nargs='*',default=[])
    a=p.parse_args(); W=words(a.words)
    if a.c=='show':
        for i,w in enumerate(W):
            g=W[i+1]['start']-w['end'] if i+1<len(W) else 0; print(f"{i:4d} {w['start']:7.2f}  {w['text']}"+(f'   [pause {g:.2f}]' if g>.25 else ''))
        t=W[-1]['end']-W[0]['start']; print(f'{len(W)} words in {t:.1f} s = {len(W)/t*60:.0f} words a minute'); return
    o,sr=sf.read(a.take); o=o if o.ndim==1 else o.mean(1); g=float(next((x for x in a.speed if '=' not in x),1)); V=[g]*len(W); P={int(x.split('=')[0]):float(x.split('=')[1]) for x in a.pause}
    for x in a.speed:
        if '=' in x:
            q,f=x.split('='); lo,hi=(int(k) for k in q.split('-')); V[lo:hi+1]=[float(f)]*len(V[lo:hi+1]); [P.setdefault(k,None) for k in(lo-1,hi) if 0<=k<len(W)-1]
    if P and not(0<=min(P) and max(P)<len(W)-1): raise SystemExit(f'pauses go after words 0 to {len(W)-2}')
    P=sorted(P.items())
    h=max(1,int(sr*.005)); n=len(o)//h; E=20*np.log10(np.sqrt((o[:n*h].reshape(n,h)**2).mean(1))+1e-7); E=np.convolve(E,np.ones(5)/5,'same'); fl=np.percentile(E,5)
    def quiet(i):                                      # the real silence after word i: transcription times are only approximate
        x,y=max(0,int(W[i]['end']/.005)-30),min(n,int(W[i+1]['start']/.005)+30); th=min(fl+12,np.percentile(E,60)-15); b=(0,0); st=None
        for k,v in enumerate(list(E[x:y]<th)+[False]):
            if v and st is None: st=k
            elif not v and st is not None: b=max(b,(st,k),key=lambda r:r[1]-r[0]); st=None
        return ((x+b[0])*.005,(x+b[1])*.005) if b[1]>b[0] else (W[i]['end'],W[i+1]['start'])
    G=[quiet(i) for i,_ in P]; P=[(i,(y-x)/V[i] if v is None else v) for (i,v),(x,y) in zip(P,G)]
    for (i,_),(x,y) in zip(P,G):
        if y-x<.08: print(f'no real silence after word {i} ({W[i]["text"]}), listen to that spot')
    xf=int(.012*sr); rm=min(np.sqrt((o[k*h:(k+20)*h]**2).mean()) for k in range(0,max(1,n-20),5)); rg=np.random.default_rng(1)
    def room(k): r=np.convolve(rg.normal(0,1,k+12),np.ones(12)/12,'same')[:k]; return r/(r.std()+1e-12)*rm         # room tone, not dead silence
    out=np.zeros(0); new=[None]*len(W); last=0.
    for j in range(len(P)+1):
        x=max(0,G[j-1][1]-.03) if j else 0.; y=min(len(o)/sr,G[j][0]+.05) if j<len(P) else len(o)/sr; seg=o[int(x*sr):int(y*sr)]
        sp=V[P[j-1][0]+1 if j else 0]
        if abs(sp-1)>1e-4:
            with tempfile.TemporaryDirectory() as d:
                sf.write(d+'/a.wav',seg,sr,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',d+'/a.wav','-af',f'atempo={sp:.5f}','-ar',str(sr),'-c:a','pcm_f32le',d+'/b.wav'],check=True); seg=sf.read(d+'/b.wav')[0]
        if j:
            k=max(2*xf,int((P[j-1][1]-.08)*sr)); t=room(k); r=np.linspace(0,1,xf); out[-xf:]*=r[::-1]; seg=seg.copy(); seg[:xf]*=r; out=np.concatenate([out,t])
        base=len(out)/sr; out=np.concatenate([out,seg])
        lo=P[j-1][0]+1 if j else 0; hi=P[j][0] if j<len(P) else len(W)-1
        for i in range(lo,hi+1): new[i]=dict(W[i],start=round(base+(W[i]['start']-x)/sp,3),end=round(base+(W[i]['end']-x)/sp,3))
    sf.write(a.out,out,sr,subtype='PCM_24'); jp=os.path.splitext(a.out)[0]+'.words.json'; json.dump({'words':new},open(jp,'w')); print(f'{len(o)/sr:.2f} s -> {len(out)/sr:.2f} s   {a.out}   {jp}')
main()
