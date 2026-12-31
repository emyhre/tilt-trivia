"""Usage: python3 test_offline.py offline-output-dir [screenshot]. Loads the offline build once, stops the server, then opens and plays it."""
import sys,os,threading,functools,json
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler as H
from playwright.sync_api import sync_playwright
class Q(H):
    def log_message(s,*a):pass
d=os.path.abspath(sys.argv[1]);srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(d)));threading.Thread(target=srv.serve_forever,daemon=True).start()
u=f'http://localhost:{srv.server_port}/{os.path.basename(d)}/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760});g=c.new_page();outside=[];errs=[];g.on('request',lambda r:outside.append(r.url) if 'localhost' not in r.url and r.url.startswith('http') else None)
    g.goto(u);g.wait_for_function("document.querySelector('#noMake').textContent.startsWith('Saved')",timeout=8000);g.close()
    srv.shutdown();srv.server_close();c.set_offline(True)
    g=c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.goto(u+'?x=1');g.wait_for_timeout(500);assert g.locator('.pack').count()>=1
    assert g.evaluate("document.fonts.load('700 20px Gabarito').then(f=>f.length)")>0,'font missing offline';assert g.is_hidden('#toMake')
    if len(sys.argv)>2:g.screenshot(path=sys.argv[2])
    g.locator('.pack').nth(0).click();hold=lambda b_,c_,ms:[(g.evaluate("([b,c])=>dispatchEvent(new DeviceOrientationEvent('deviceorientation',{alpha:0,beta:b,gamma:c}))",[b_,c_]),g.wait_for_timeout(40)) for _ in range(ms//40)]
    hold(0,-89,80);g.click('#start');g.wait_for_timeout(200);hold(0,-89,4200);hold(180,35,300);assert g.inner_text('#word')=='Got it';hold(0,-89,300);g.click('#end');g.wait_for_timeout(1100);assert g.inner_text('#score')=='1';g.click('#packsAgain')
    n=g.locator('.pack').count();g.click('#toPaste');g.fill('#packText','nope');g.click('#addPack');assert "isn't" in g.inner_text('#pasteNote')
    g.fill('#packText','TILT1:'+json.dumps({'id':'made-abc','title':'Pasted','topics':[{'name':'A','words':[f'Word {i}' for i in range(40)]}]}));g.click('#addPack');assert g.inner_text('#name')=='Pasted'
    g.reload();g.wait_for_timeout(400);assert g.locator('.pack').count()==n+1;[(g.click('.pack[data-p="%s"]'%q) if g.is_visible('.pack >> nth=0') else None,g.wait_for_function('q=>QUIZ[q]',arg=q,timeout=4000),g.reload(),g.wait_for_timeout(400)) for q in g.evaluate('QUIZZES')];assert not errs,errs;assert not outside,outside;print('Opens and plays with no server and no network.');b.close()
