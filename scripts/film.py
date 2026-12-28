#!/usr/bin/env python3
"""One project file (film.json) drives the storyboard, the slideshow and the final film.
  film.py board film.json out        storyboard pages out-1.jpg, out-2.jpg ... (still, number, line, note)
  film.py cut   film.json pic.mp4    picture with subtitles; a shot whose src is a still is held, so stills make the slideshow
  film.py mix   film.json mix.wav    voice (one take or a list of lines) + music + sounds, music dips under the voice, about -14 LUFS
  film.py join  pic.mp4 mix.wav out.mp4
  film.py cuts  film.json out.mp4 cuts   both sides of every cut next to each other, cuts-1.jpg, cuts-2.jpg ...
  film.py check film.json out.mp4    format, black or frozen stretches, loudness, sudden one-frame jumps worth looking at
See references/craft.md, "The project file", for the format. Only shots that changed are encoded again."""
import sys,json,os,subprocess,hashlib,numpy as np
run=lambda c,**k:subprocess.run(c,check=True,**k)
IMG=('.png','.jpg','.jpeg','.webp')
def load(p):
    J=json.load(open(p)); J['_d']=os.path.dirname(os.path.abspath(p)); J.setdefault('fps',24); J.setdefault('size',[1920,1080]); return J
def path(J,p): return p if os.path.isabs(p) else os.path.join(J['_d'],p)
def spans(J):
    S=J['shots']; F=J['fps']; return [(s,round(s['at']*F),round((S[i+1]['at'] if i+1<len(S) else J['length'])*F)) for i,s in enumerate(S)]
WARNED=set()
def font(n,s):
    from PIL import ImageFont
    fam,f=subprocess.check_output(['fc-match','-f','%{family}|%{file}',n]).decode().split('|',1); want=n.split(':')[0]
    if want.lower() not in fam.lower() and want not in WARNED: WARNED.add(want); print(f'font "{want}" is not installed, using {fam} instead')
    return ImageFont.truetype(f,s)
def voices(J):
    """one narration, or a list with one entry per spoken line, in the order they are heard"""
    v=J.get('voice') or []; return sorted(v if isinstance(v,list) else [v],key=lambda x:x.get('at',0))
def words(J):
    R=[]
    for v in voices(J):
        if not v.get('words'): continue
        d=json.load(open(path(J,v['words']))); d=d['words'] if isinstance(d,dict) else d; R+=[dict(w,start=w['start']+v.get('at',0),end=w['end']+v.get('at',0)) for w in d if w.get('type','word')=='word']
    return R
def subs(J):
    """subtitle lines take their times from the spoken words, and settle on a cut when one is close by; a line with its own "at" and "end" keeps those"""
    A=J.get('subtitles',[]); X=[[l['at'],l['end'],l] for l in A if 'at' in l]; L=[l for l in A if 'at' not in l]
    if not L: return X
    W=words(J); R=[]; i=0
    if not W: raise SystemExit('subtitles need times: give the voice a "words" file, or give each line its own "at" and "end"')
    need=sum(l.get('words',len(l['text'].split())) for l in L)
    if need!=len(W): raise SystemExit(f'subtitles cover {need} words, the voice has {len(W)}. Set "words" on lines where written and spoken forms differ (2026 = "twenty twenty-six").')
    for l in L: n=l.get('words',len(l['text'].split())); R.append([W[i]['start']-.06,W[i+n-1]['end']+.3,l]); i+=n
    C=[a/J['fps'] for _,a,_ in spans(J)]
    for r in R:
        for c in C:
            if abs(r[0]-c)<.3: r[0]=c
            if -.3<r[1]-c<.33: r[1]=c
    for a,b in zip(R,R[1:]):
        if b[0]-a[1]<.25: a[1]=b[0]
    return sorted(R+X,key=lambda r:r[0])
def pill(J,l,out):
    from PIL import Image,ImageDraw
    k=J['size'][1]/1080 if J['size'][0]>=J['size'][1] else J['size'][0]/1080; f=font(J.get('font','Poppins:semibold'),round(52*k)); w=int(f.getlength(l['text']))+round(72*k); h=round(92*k)
    m=Image.new('L',(w*4,h*4),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*4-1,h*4-1),radius=round(88*k),fill=172); m=m.resize((w,h),Image.LANCZOS); im=Image.merge('RGBA',[Image.new('L',(w,h),v) for v in(34,18,14)][::-1]+[m]); ImageDraw.Draw(im).text((w/2,h/2),l['text'],font=f,fill=(255,255,255,255),anchor='mm'); im.save(out)
    if w>J['size'][0]*.94: print('subtitle too wide, split it:',l['text'])
    return w,h
def cut(J,out):
    W,H=J['size']; F=J['fps']; D=path(J,'.film'); os.makedirs(D,exist_ok=True); SB=subs(J); parts=[]; new=0
    for i,(s,a,b) in enumerate(spans(J)):
        n=b-a; src=path(J,s['src']); still=src.lower().endswith(IMG); O=[]
        if n<1: raise SystemExit(f"shot {s['id']}: nothing left of it, check the 'at' times")
        if not still:
            L=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',src])); have=(L-s.get('in',0))/s.get('speed',1)
            if have+.02<n/F: raise SystemExit(f"shot {s['id']} needs {n/F:.2f} s but {s['src']} has {have:.2f} s from its in-point")
        for x,y,l in SB:
            if y*F>a and x*F<b: O.append((max(0,round(x*F)-a),min(n,round(y*F)-a),l))
        key=hashlib.md5(json.dumps([s.get(k) for k in('src','in','speed','vf')]+[n,W,H,F,J.get('font'),[(p,q,l['text'],l.get('x',0)) for p,q,l in O],os.path.getmtime(src)]).encode()).hexdigest()[:16]; o=f'{D}/{key}.mp4'; parts.append(o)
        if os.path.exists(o): continue
        inp=(['-loop','1','-framerate',str(F),'-t',f'{n/F+.2}','-i',src] if still else ['-ss',str(s.get('in',0)),'-i',src]); g=f"[0:v]setpts=(PTS-STARTPTS)/{s.get('speed',1)},fps={F},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"+(','+s['vf'] if s.get('vf') else '')+'[v0]'
        for k,(p,q,l) in enumerate(O):
            f=f'{D}/s{key}_{k}.png'; w,h=pill(J,l,f); inp+=['-i',f]; x=(W-w)//2+l.get('x',0); y=H-round(H*.057)-h if W>=H else round(H*.72); g+=f";[v{k}][{k+1}:v]overlay={x}:{y}:enable='between(n,{p},{q-1})'[v{k+1}]"
        t=o[:-4]+'_t.mp4'; run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',g+f';[v{len(O)}]format=yuv420p[o]','-map','[o]','-frames:v',str(n),'-r',str(F),'-c:v','libx264','-preset','medium','-crf','15','-video_track_timescale','12288',t]); os.replace(t,o); new+=1
    open(D+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts)); run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/l.txt','-c','copy',out]); print(f'{out}: {len(parts)} shots, {new} encoded now')
def mix(J,out):
    try: import pyloudnorm as pl,soundfile as sf
    except ImportError: raise SystemExit('missing packages: pip install --break-system-packages pyloudnorm soundfile')
    SR=48000; n=int(J['length']*SR); mt=pl.Meter(SR); db=lambda x:10**(x/20)
    def rd(p): return np.frombuffer(run(['ffmpeg','-v','error','-i',path(J,p),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
    def lvl(x): e=np.sqrt(np.convolve(x.mean(1)**2,np.ones(2400)/2400,'same')); return 20*np.log10(np.percentile(e,90)+1e-9)
    def to(t,x):                                       # gain that brings x to t LUFS; silence stays silence
        l=mt.integrated_loudness(np.pad(x,((0,max(0,SR//2-len(x))),(0,0)))); return db(t-l) if np.isfinite(l) else 1.
    def put(b,x,t,fi=.01,fo=.05):
        i=int(t*SR); x=x[max(0,-i):][:max(0,n-max(i,0))].copy(); i=max(i,0); f,g=min(int(fi*SR),len(x)//2),min(int(fo*SR),len(x)//2)
        if len(x): x[:f]*=np.linspace(0,1,f)[:,None]; x[len(x)-g:]*=np.linspace(1,0,g)[:,None]; b[i:i+len(x)]+=x
    vo=np.zeros((n,2)); mu=np.zeros((n,2)); fx=np.zeros((n,2)); env=np.zeros(n); V=[v for v in voices(J) if v.get('file')]
    if V:
        for v in V:
            x=rd(v['file']); put(vo,x*db(-20-lvl(x)+v.get('db',0)) if len(V)>1 else x,v.get('at',0))      # lines from different takes are first brought to one level
        vo*=to(-17,vo); e=np.sqrt(np.convolve((vo**2).mean(1),np.ones(960)/960,'same')); act=(np.convolve((20*np.log10(e+1e-9)>-42).astype(float),np.ones(int(.4*SR)),'same')>.5).astype(float); k=int(.18*SR); h=np.hanning(2*k); env=np.convolve(np.pad(act,(k,k),'edge'),h/h.sum(),'same')[k:-k][:n]
    for m in (J.get('music') if isinstance(J.get('music'),list) else [J['music']] if J.get('music') else []):      # several parts = the same track leaving and coming back
        x=rd(m['file']); x*=to(-19,x)*db(m.get('db',0)); x=x[int(m.get('in',0)*SR):]; e=m.get('end'); x=x[:int((e-m.get('at',0))*SR)] if e else x; put(mu,x,m.get('at',0),m.get('fade_in',.01),m.get('fade_out',1.2))
    if J.get('music_levels'): t,l=zip(*J['music_levels']); mu*=db(np.interp(np.arange(n)/SR,t,l))[:,None]
    mu*=db(-J.get('duck',9)*env)[:,None]
    for s in J.get('sounds',[]):
        x=rd(s['file'])
        if s.get('loop'):
            x=x*db(s.get('db',-33)+4-lvl(x)); L=int(s['len']*SR); o=min(int(.8*SR),len(x)//4); r=np.linspace(0,1,o)[:,None]; y=x
            while len(y)<L: y=np.concatenate([y[:-o],y[-o:]*(1-r)+x[:o]*r,x[o:]])
            put(fx,y[:L],s['at'],.15,.25)
        else:
            e=np.abs(x).max(1); x=x[max(0,int(np.argmax(e>.06*e.max()))-240):]; x=x[:int(s['len']*SR)] if s.get('len') else x; x=x*db(s.get('db',-26)+4-lvl(x)); x*=min(1,.45/max(1e-6,np.abs(x).max())); put(fx,x,s['at'],.004,.12)
    fx*=db(-2.5*env)[:,None]; M=vo+mu+fx; M*=to(-14.3,M); t=out+'.raw.wav'; sf.write(t,M,SR,subtype='FLOAT'); run(['ffmpeg','-v','error','-y','-i',t,'-af','alimiter=limit=0.79:attack=4:release=120:level=false','-ar','48000','-c:a','pcm_s24le',out]); os.remove(t)
    if not np.abs(M).max(): print(f'{out}: silent, nothing in film.json makes a sound'); return
    s=env>.9; r=lambda x:10*np.log10((x[s]**2).mean()+1e-12); N=[f'{r(vo)-r(x):.0f} dB over the {n}' for n,x in(('music',mu),('sounds',fx)) if V and s.any() and np.abs(x[s]).max()>1e-5]
    print(f"{out}: while the voice speaks it sits {' and '.join(N)} (about 10 or more keeps every word clear)" if N else out)
def board(J,out):
    from PIL import Image,ImageDraw
    c=J.get('board_cols',3); w=1060; tall=J['size'][1]>J['size'][0]; w=640 if tall else w; h=round(w*J['size'][1]/J['size'][0]); g=26; per=c*(2 if tall else 3); S=J['shots']; A,B,N=font('Poppins:semibold',32),font('Poppins',32),font('Poppins',26)
    def fit(d,t,f,W):
        r,l=[],''
        for x in t.split():
            if d.textlength((l+' '+x).strip(),font=f)>W: r.append(l); l=x
            else: l=(l+' '+x).strip()
        return r+[l]
    P=Image.new('RGB',(9,9)); d=ImageDraw.Draw(P); Y=[]
    for s in S: o=d.textlength(str(s['id']),font=A)+16; Y.append((o,fit(d,s.get('line') or '',B,w-o),fit(d,s['note'],N,w-o) if s.get('note') else []))
    for p in range(0,len(S),per):
        L=S[p:p+per]; cap=max(24+40*len(T)+34*len(K) for _,T,K in Y[p:p+per]); R=-(-len(L)//c); P=Image.new('RGB',(c*w+(c+1)*g,R*(h+cap)+(R+1)*g),'white'); d=ImageDraw.Draw(P)
        for i,s in enumerate(L):
            x=g+i%c*(w+g); y=g+i//c*(h+cap+g); f=s.get('still') or s['src']; q=Image.open(path(J,f)).convert('RGB'); r=max(w/q.width,h/q.height); q=q.resize((round(q.width*r),round(q.height*r)),Image.LANCZOS); l,u=(q.width-w)//2,(q.height-h)//2; P.paste(q.crop((l,u,l+w,u+h)),(x,y))
            n=str(s['id']); d.text((x,y+h+10),n,font=A,fill=(0,98,204)); o,T,K=Y[p+i]
            for k,t in enumerate(T): d.text((x+o,y+h+10+k*40),t,font=B,fill=(25,25,35))
            for k,t in enumerate(K): d.text((x+o,y+h+14+len(T)*40+k*34),t,font=N,fill=(115,115,125))
        P.save(f'{out}-{p//per+1}.jpg',quality=90); print(f'{out}-{p//per+1}.jpg')
def cuts(J,a):
    """both sides of every cut: a quarter second before, last frame | first frame, a quarter second after"""
    import cv2
    v,o=a; c=cv2.VideoCapture(v); N=int(c.get(7)); d=max(1,round(J['fps']/4)); w=480; h=round(w*J['size'][1]/J['size'][0]); R=[]
    for (p,_,_),(s,k,_) in zip(spans(J),spans(J)[1:]):
        if k>=N: raise SystemExit(f"{v} ends before shot {s['id']}, is it the right film?")
        T=[]
        for i,l in((k-1-d,f"{p['id']}"),(k-1,f"{p['id']} last"),(k,f"{s['id']} first"),(k+d,f"{s['id']}")):
            c.set(1,min(max(i,0),N-1)); f=cv2.resize(c.read()[1],(w,h),interpolation=cv2.INTER_AREA); l=f"shot {l}  {i/J['fps']:.2f}s"
            (tw,_),_=cv2.getTextSize(l,cv2.FONT_HERSHEY_SIMPLEX,.55,1); cv2.rectangle(f,(0,0),(tw+16,30),(0,0,0),-1); cv2.putText(f,l,(8,21),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv2.LINE_AA)
            T.append(f)
        g=np.full((h,12,3),255,np.uint8); R.append(np.vstack([np.hstack([T[0],T[1],g,T[2],T[3]]),np.zeros((8,4*w+12,3),np.uint8)]))
    for p in range(0,len(R),6): cv2.imwrite(f'{o}-{p//6+1}.jpg',np.vstack(R[p:p+6]),[1,90]); print(f'{o}-{p//6+1}.jpg')
def check(J,o):
    import cv2
    print(run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames','-show_entries','format=duration,size','-of','compact',o],capture_output=True,text=True).stdout.strip()); L=run(['ffmpeg','-hide_banner','-i',o,'-vf','blackdetect=d=0.1,freezedetect=n=-60dB:d=0.6','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('\n')
    print('\n'.join(l.strip() for l in L if 'black_start' in l or 'freeze_start' in l or 'freeze_dur' in l) or 'no black or frozen stretches'); print(' '.join(l.strip() for l in L[-14:] if l.strip().startswith(('I:','Peak:'))))
    v=cv2.VideoCapture(o); C={a+k for _,a,_ in spans(J) for k in(-1,0,1)}; pr=None; D=[]
    while 1:
        ok,f=v.read()
        if not ok: break
        q=cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA)[:215].astype(np.int16); D.append([0]*3 if pr is None else [np.abs(q[:,s]-pr[:,s]).mean() for s in(slice(0,110),slice(110,370),slice(370,480))]); pr=q
    D=np.array(D); E=[]
    for i in range(2,len(D)-2):
        if i in C: continue
        s=D[i]-np.maximum(D[i-2:i].max(0),D[i+1:i+3].max(0)); k=int(s.argmax())
        if s[k]>2: E.append((round(float(s[k]),1),f"{i/J['fps']:.2f} s ({('left','middle','right')[k]})"))
    print('sudden one-frame changes away from cuts, look at these with strip.py:',[t for _,t in sorted(E,reverse=True)[:6]] or 'none')
def main():
    a=sys.argv[1:]
    if len(a)<3 or a[0] not in('board','cut','mix','join','cuts','check') or a[0] in('join','cuts') and len(a)<4: raise SystemExit(__doc__)
    if a[0]=='join': run(['ffmpeg','-v','error','-y','-i',a[1],'-i',a[2],'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-map_metadata','-1',a[3]]); print(a[3]); return
    if a[0]=='cuts': cuts(load(a[1]),a[2:4]); return
    {'board':board,'cut':cut,'mix':mix,'check':check}[a[0]](load(a[1]),a[2])
main()
