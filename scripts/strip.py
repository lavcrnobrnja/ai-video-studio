#!/usr/bin/env python3
"""See motion as stills: one labelled row of frames per clip.
  strip.py out.jpg a.mp4 b.mp4            12 frames each, whole clip
  strip.py out.jpg a.mp4@1.2-2.0 -n 24    only 1.2 s to 2.0 s, 24 frames
  strip.py out.jpg a.mp4 --crop .5,.3,1,.9   zoom into part of the frame (x0,y0,x1,y1 as fractions)"""
import argparse,re,cv2,numpy as np
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('out'); p.add_argument('clips',nargs='+'); p.add_argument('-n',type=int,default=12); p.add_argument('--cols',type=int,default=4); p.add_argument('--width',type=int,default=560); p.add_argument('--crop')
a=p.parse_args(); rows=[]
for c in a.clips:
    m=re.match(r'(.+?)(?:@([\d.]+)-([\d.]+))?$',c); v=cv2.VideoCapture(m[1]); fps=v.get(5) or 24; N=int(v.get(7))
    if not v.isOpened() or N<1: raise SystemExit(f'cannot read {m[1]}')
    s,e=(int(float(m[2])*fps),min(N-1,int(float(m[3])*fps))) if m[2] else (0,N-1); want=sorted({round(x) for x in np.linspace(s,e,a.n)}); v.set(1,s); i=s; T=[]
    while i<=e:
        ok,f=v.read()
        if not ok: break
        if i in want:
            H,W=f.shape[:2]
            if a.crop: x0,y0,x1,y1=[float(q) for q in a.crop.split(',')]; f=f[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]
            f=cv2.resize(f,(a.width,int(a.width*f.shape[0]/f.shape[1])),interpolation=cv2.INTER_AREA); t=f'{m[1].split("/")[-1][:22]} {i/fps:.2f}s'
            (tw,_),_=cv2.getTextSize(t,cv2.FONT_HERSHEY_SIMPLEX,.55,1); cv2.rectangle(f,(0,0),(tw+16,30),(0,0,0),-1); cv2.putText(f,t,(8,21),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv2.LINE_AA)
            T.append(f)
        i+=1
    while len(T)%a.cols: T.append(np.zeros_like(T[0]))
    rows+=[np.hstack(T[k:k+a.cols]) for k in range(0,len(T),a.cols)]+[np.zeros((8,a.width*a.cols,3),np.uint8)]
cv2.imwrite(a.out,np.vstack(rows),[1,88]); print(a.out)
