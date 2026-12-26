"""Paints food/fish, a whole dried fish laid out flat, from a scan of pale leather (Poly Haven leather_white, CC0): the scan gives the grain, this says where flesh, ribs, scales and fins go.
python3 forge/fishskin.py          Across the picture: flesh on the first half, skin on the second. Up it: tail at the bottom, neck at the top. part/fish-dried lays it on one to one"""
import sys,os,json,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path.insert(0,R+'forge')
def main():
    import matter; matter.main(['polyhaven/leather_white','food/fish','--size','.5','--name','Dried fish','--says','split fish dried hard in the wind: amber flesh with the ribs showing on one side, dull scaled skin on the other','--tags','fish,food,fen'])
    p=R+'materials/food-fish_'; N=2048; c0=cv2.imread(p+'c.webp').astype(np.float32); n0=cv2.imread(p+'n.webp').astype(np.float32)/127.5-1; r=np.random.default_rng(7)
    def cloud(k,seed,ky=None):
        q=np.random.default_rng(seed).random(((ky or k)+1,k+1)).astype(np.float32); return cv2.resize(q,(N,N),interpolation=cv2.INTER_CUBIC)
    fbm=lambda k,s,ky=None:(cloud(k,s,ky)*.55+cloud(k*2,s+1,(ky or k)*2)*.3+cloud(k*4,s+2,(ky or k)*4)*.15); g=c0.mean(2); gr=(g/cv2.GaussianBlur(g,(0,0),60)); gr=1+(gr-1)*1.5
    v,u=np.mgrid[0:N,0:N].astype(np.float32)/N; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); rgb=lambda *k:np.array(k[::-1],np.float32)[None,None]; mix=lambda a,b,t:a+(b-a)*t[...,None]
    e=np.abs(u*2%1-.5)*2; e=np.clip(e,0,1)      # 0 on the middle line of each side, 1 at its edges
    w1,w2,w3=fbm(5,1,9),fbm(9,20,30),fbm(26,40,60)
    # flesh: cream to amber, a dark line where the backbone came out, and the muscle showing as rows of open Vs
    F=mix(rgb(170,148,112)*np.ones((N,N,1),np.float32),rgb(116,88,56),np.clip(.75*ss(.35,1,e+.5*(w1-.5))+.5*(w2-.5),0,1)); ph=(v*30+e*3.4+1.6*(w1-.5)+.25*(w3-.5)); rib=1-np.abs((ph%1)-.5)*2; line=ss(.80,1.,rib)*ss(.13,.2,v)*(1-.5*ss(.8,1,e))
    F=mix(F,rgb(104,74,46),line*(.12+.55*w2)); spine=np.exp(-(e/.055)**2)*ss(.12,.2,v); F=mix(F,rgb(66,40,28),spine*(.25+.7*w2)); F=mix(F,rgb(82,48,32),np.clip(ss(.55,1,v)*np.exp(-(e/.4)**2)*ss(.45,.7,w1)*.9,0,1))
    # skin: dark along the back, dull silver on the flanks, scales in rows
    S=mix(rgb(56,54,46)*np.ones((N,N,1),np.float32),rgb(148,136,108),ss(.18,.75,e+.45*(w1-.5))); S=mix(S,rgb(120,92,52),ss(.5,.75,w2)*.5); a,b=(u*2%1)*34+.8*(w2-.5),v*118+1.4*(w2-.5); row=np.floor(b); fx=((a+.5*(row%2))%1)-.5; fy=b-row; d=np.sqrt((fx*1.15)**2+(fy*.9)**2); sc=ss(.62,.45,d); S=S*(.90+.13*sc*(.5+w3))[...,None]; S=mix(S,rgb(48,46,40),ss(.60,.75,w3+.3*(w1-.5))*(1-e)*.6)
    side=(u>=.5).astype(np.float32); C=mix(F,S,side); fin=1-ss(.10,.145,v); ray=np.abs(((e*np.sign((u*2%1)-.5))*(9)*(1+0*v)%1)-.5)*2; C=mix(C,mix(rgb(104,84,52)*np.ones((N,N,1),np.float32),rgb(58,46,32),ss(.3,.8,ray)),fin); C=mix(C,rgb(70,36,24),ss(.955,.99,v)*.7); C*=gr[...,None]
    H=np.flipud(cv2.GaussianBlur(line*(1-side)*-1.0,(0,0),3)*9-spine*(1-side)*10+sc*side*(1-fin)*2.4+fin*ray*7+(w3-.5)*10+(w2-.5)*26).copy(); gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8; nx=n0[...,2]*.9-gx; ny=n0[...,1]*.9+gy; nz=np.maximum(n0[...,0],.3); l=np.sqrt(nx*nx+ny*ny+nz*nz); n=np.stack([nz/l,ny/l,nx/l],-1)
    ro=np.clip((.62-.17*side+.10*(w2-.5)+.10*fin)*255,0,255); ao=np.clip(255*(1-.45*np.maximum(line*(1-side),spine*(1-side))-.18*(1-sc)*side),0,255); orm=np.stack([np.zeros_like(ro),ro,ao],-1); C,orm=[np.flipud(x).copy() for x in(C,orm)]      # the kit's pictures start at the bottom
    cv2.imwrite(p+'c.webp',np.clip(C,0,255).astype(np.uint8),[64,88]); cv2.imwrite(p+'n.webp',((n+1)*127.5).astype(np.uint8),[64,90]); cv2.imwrite(p+'orm.webp',orm.astype(np.uint8),[64,84]); cv2.imwrite(R+'cards/pics/matter-food-fish.jpg',cv2.resize(np.clip(C,0,255).astype(np.uint8),(320,320),interpolation=cv2.INTER_AREA),[1,88])
if __name__=='__main__': main()
