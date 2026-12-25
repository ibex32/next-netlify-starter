"""Phone copies of every picture: small/ holds the materials at 1024 (height included, so depth holds up close) and the scans at 512. openKit(T, './', { small: true }) uses them. python3 forge/small.py"""
import os,glob,cv2,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; n=0
for f in glob.glob(R+'materials/*.webp')+glob.glob(R+'things/*/*.webp'):
    g=R+'small/'+os.path.relpath(f,R)
    if os.path.exists(g) and os.path.getmtime(g)>=os.path.getmtime(f): continue
    m=cv2.imread(f,cv2.IMREAD_UNCHANGED); q=512 if 'things/' in f else 1024; k=min(1,q/max(m.shape[:2])); os.makedirs(os.path.dirname(g),exist_ok=True); cv2.imwrite(g,cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else m,[cv2.IMWRITE_WEBP_QUALITY,78]); n+=1
print(n,'small pictures made')
