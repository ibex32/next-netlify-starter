"""What a scene costs: megabytes before you can start, picture memory on the graphics chip, and triangles drawn. Says so if it is over budget.
python3 forge.py weigh [page] [phone|pc]      page: street.html, village.html or inside.html. Needs Chrome, Playwright and the network (three.js)."""
import sys,os,json,threading,http.server,functools,shutil,urllib.request
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); page=sys.argv[1] if len(sys.argv)>1 else 'street.html'; pc=(sys.argv[2:] or ['pc' if 'village' in page else 'phone'])[0]=='pc'
BUDGET=dict(phone=dict(MB_to_start=20,picture_MB=200,triangles=600e3,calls=250,worst_triangles=1.2e6),pc=dict(MB_to_start=200,picture_MB=1200,triangles=6e6,calls=900,worst_triangles=12e6))['pc' if pc else 'phone']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R)); threading.Thread(target=S.serve_forever,daemon=True).start(); cache={}
def far(r):
    u=r.request.url
    if u not in cache: cache[u]=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'RuddlerKit/1.0'})).read()
    r.fulfill(body=cache[u],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    g=b.new_page(viewport=dict(width=960,height=540) if pc else dict(width=412,height=860),has_touch=not pc,is_mobile=not pc); g.set_default_timeout(400000); got={}
    g.on('response',lambda x:got.__setitem__(x.url,int(x.headers.get('content-length') or 0)) if '127.0' in x.url else None); g.route('**/cdn.jsdelivr.net/**',far); g.add_init_script('window.HOLD=1')
    g.goto(f'http://127.0.0.1:{S.server_port}/{page}'); g.wait_for_function('window.ready'); mb=sum(got.values())/1e6; g.wait_for_timeout(4000)
    o=g.evaluate("""k=>{const X=window[k],w=X.w,gl=X.gl||X.w.renderer,cam=X.cam,I=gl.info,tx=new Map();const see=t=>{if(!t?.isTexture)return;if(t.isExternalTexture){const n=t.userData.size||0;tx.set(t,n*n*(t.colorSpace?.5:1))}else if(t.image)tx.set(t,(t.image.width||0)*(t.image.height||0)*4)};w.land?.parent.traverse(o=>{for(const m of [].concat(o.material||[])){for(const q in m)see(m[q]);for(const u of Object.values(m.uniforms||{}))see(u.value)}});
      let mem=0;for(const n of tx.values())mem+=n*1.333;I.autoReset=false;const m=()=>{I.reset();w.draw(cam,4);return[I.render.calls,I.render.triangles]};w.step(cam,4);m();const plain=m();w.reshade();w.step(cam,4);const moon=m();for(const l of X.H?.room.lamps||[])if(l.castShadow)l.shadow.needsUpdate=true;w.reshade();w.step(cam,4);const all=m();return{picture_MB:mem/1e6,calls:plain[0],triangles:plain[1],moon_triangles:moon[1]-plain[1],worst_triangles:all[1]}}""",page.split('.')[0]); b.close()
o['MB_to_start']=mb; bad=0
for k,v in o.items():
    q=BUDGET.get(k); over=q and v>q; bad|=bool(over); print(f"{k:18}{v:>12,.1f}{'   budget '+format(q,',.0f') if q else ''}{'   OVER' if over else ''}")
sys.exit(int(bad))
