"""Photographs a 3D page with no screen: python3 forge/stills.py village.html street,roofs [--size 1600x900] [--out /tmp/stills]. The page needs window.village.go(name) and .frame(ms), or just window.ready. A view can also be a place to stand and a place to look, in metres, heights above the ground: @x,z,h:x,z,h (split views with / then)"""
import sys,os,threading,http.server,functools,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main(a):
    from playwright.sync_api import sync_playwright
    o=lambda k,d:a[a.index(k)+1] if k in a else d; W,H=map(int,o('--size','1600x900').split('x')); out=o('--out','/tmp/stills'); os.makedirs(out,exist_ok=True)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*x): pass
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R)); threading.Thread(target=srv.serve_forever,daemon=True).start(); exe=next((x for x in map(shutil.which,('google-chrome','chromium','chromium-browser')) if x),None)
    with sync_playwright() as p:
        px=os.environ.get('HTTPS_PROXY'); b=p.chromium.launch(executable_path=exe,proxy=dict(server=px,bypass='127.0.0.1') if px else None,args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']); g=b.new_page(viewport=dict(width=W,height=H)); g.set_default_timeout(400000); g.on('pageerror',lambda e:print('ERROR',str(e)[:400])); g.add_init_script('window.HOLD=1'); g.goto(f'http://127.0.0.1:{srv.server_port}/{a[0]}'); g.wait_for_function('window.ready'); g.add_style_tag(content='#top,#say{display:none!important}')
        for n_,v in enumerate(a[1].split('/' if '@' in a[1] else ',') if len(a)>1 and not a[1].startswith('--') else ['page']):
            if v!='page': g.evaluate("async v=>{const q=village;if(v[0]==='@'){q.go('street');const[p,t]=v.slice(1).split(':').map(k=>k.split(',').map(Number)),A=q.cam.position.clone(),H=q.land.height;q.look(A.clone().set(p[0],H(p[0],p[1])+p[2],p[1]),A.clone().set(t[0],H(t[0],t[1])+t[2],t[1]))}else q.go(v);q.frame(4000);if(q.w.ready){await q.w.ready(q.cam);q.w.resort();q.frame(4050);await new Promise(r=>setTimeout(r,800));await q.w.ready(q.cam);q.w.resort()}q.frame(4100)}",v)
            f=f'{out}/{f"spot{n_}" if v[0]=="@" else v}.png'; g.screenshot(path=f,timeout=400000); print(f,g.evaluate('window.village?.w.drawn??""'),'triangles')
        b.close()
if __name__=='__main__': main(sys.argv[1:])
