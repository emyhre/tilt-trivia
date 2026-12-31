"""Usage: python3 test_update.py old-build new-build [screenshot]. Checks that a phone with the old build moves to the new one, also when the connection drops partway."""
import sys,os,shutil,tempfile,threading,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler as H
from playwright.sync_api import sync_playwright
old,new=map(os.path.abspath,sys.argv[1:3]);t=tempfile.mkdtemp();d=t+'/g';hits=[];block=set()
class Q(H):
    def log_message(s,*a):pass
    def do_GET(s):
        f=s.path.split('?')[0].split('/')[-1];hits.append(f)
        if f in block:s.send_error(503);return
        super().do_GET()
def put(x):shutil.rmtree(d,ignore_errors=True);shutil.copytree(x,d,ignore=shutil.ignore_patterns('.git'))
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=t));threading.Thread(target=srv.serve_forever,daemon=True).start();u=f'http://localhost:{srv.server_port}/g/'
count=lambda x:open(x+'/packs.js').read().count('PACK({')
with sync_playwright() as p:
    b=p.chromium.launch()
    def first(x):
        put(x);c=b.new_context(viewport={'width':390,'height':760});g=c.new_page();g.goto(u);g.wait_for_function("document.querySelector('#noMake').textContent.startsWith('Saved')");g.wait_for_timeout(500);return c,g
    c,g=first(old);n0=g.locator('.pack').count();g.close();put(new);g=c.new_page();g.goto(u)
    g.wait_for_function("n=>document.querySelectorAll('.pack').length==n&&n",arg=count(new),timeout=15000);print(f'Old build moved from {n0} to {count(new)} packs by itself.');c.close()
    # New build to a newer one: drops, carries on, waits for the round to end
    c,g=first(new);assert g.is_visible('#update');g.click('#update');g.wait_for_function("document.querySelector('#noMake').textContent.includes('newest')")
    if len(sys.argv)>3:
        g.locator('#update').scroll_into_view_if_needed();g.screenshot(path=sys.argv[3])
    nx=t+'/next';shutil.copytree(new,nx,ignore=shutil.ignore_patterns('.git'))
    import hashlib
    sw=open(nx+'/sw.js').read()
    for f,k,add in(('index.html','./','<!-- newer -->'),('packs.js','packs.js','\nwindow.NEWER=1;')):
        a=hashlib.sha256(open(f'{nx}/{f}','rb').read()).hexdigest()[:16];open(f'{nx}/{f}','a').write(add);sw=sw.replace(a,hashlib.sha256(open(f'{nx}/{f}','rb').read()).hexdigest()[:16])
    open(nx+'/sw.js','w').write(sw);put(nx);block.add('packs.js');hits.clear();g.click('#update')
    g.wait_for_function("document.querySelector('#noMake').textContent.includes('dropped')",timeout=20000);assert not g.evaluate('window.NEWER');assert g.locator('.pack').count()==count(new);assert 'gabarito.woff2' not in hits
    block.clear();hits.clear();g.evaluate("document.querySelector('#update').click();document.querySelector('.pack').click()");g.wait_for_timeout(2500);assert g.is_visible('#setup');assert not g.evaluate('window.NEWER'),'reloaded away from the menu';assert hits.count('packs.js')==1 and not [h for h in hits if h not in('sw.js','packs.js')],hits
    g.click('#toHome');g.wait_for_function('window.NEWER',timeout=5000);print('Carried on after a drop, fetched only what was missing, and waited for the menu.')
    srv.shutdown();srv.server_close();g.reload();assert g.locator('.pack').count()==count(new);g.click('#update');g.wait_for_function("document.querySelector('#noMake').textContent.includes(\"Couldn't check\")");print('Still plays with no server.');b.close()
