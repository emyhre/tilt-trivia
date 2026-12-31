"""Usage: python3 test_tilt.py output-dir [screenshot-dir]. Plays rounds in a phone-sized browser with simulated tilting and a stand-in for Claude."""
import sys,os
from playwright.sync_api import sync_playwright
d=os.path.abspath(sys.argv[1]);o=sys.argv[2] if len(sys.argv)>2 else '/tmp/tilt';os.makedirs(o,exist_ok=True)
# (beta, gamma). Sideways: gamma -90 is upright, and past vertical real phones flip beta to 180. Upright in front: beta 90.
POSE={'forehead':(0,-89),'floor':(180,35),'ceiling':(0,-30),'other':(0,89),'floor2':(180,-35),'lap':(20,0),'front':(80,0),'frontfloor':(150,0),'frontceiling':(25,0)}
FAKE="""window.claude={use:async n=>{
 if(n=='sample'){const words=t=>[...Array(24)].map((_,i)=>'Thing '+t+' '+i),full=JSON.stringify({title:'<b>Junk</b> Drawer',topics:[0,1,2,3,4].map(t=>({name:'Topic '+t,words:words(t).concat(['Thing 0 1',5,'x'.repeat(60)])}))});
  const f=async(p,o)=>{window.opts=Object.keys(o);if(window.fail)throw{code:window.fail};if(window.cut){const text=full.slice(0,full.length*.5|0);o.onText({text});throw{code:'upstream_error',text}}return {text:'Here you go: '+full}};f.limits=async()=>({webSearch:{}});return f}
 if(n=='db'){const m=window.store=new Map;let cb;const snap=()=>({empty:!m.size,metadata:{fromCache:false},docs:[...m.values()].map(v=>({data:()=>v}))});return {collection:()=>({onSnapshot:f=>{cb=f;setTimeout(()=>f(snap()),20)}}),doc:k=>({set:async v=>{m.set(k,v);cb(snap())},delete:async()=>{m.delete(k);cb(snap())}})}}
 return null}}"""
def hold(g,p,ms=300):
    b,c=POSE[p]
    for _ in range(max(1,ms//40)):
        g.evaluate("([b,c])=>dispatchEvent(new DeviceOrientationEvent('deviceorientation',{alpha:0,beta:b,gamma:c}))",[b,c]);g.wait_for_timeout(40)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':700});errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.add_init_script(FAKE)
    word=lambda:g.inner_text('#word');score=lambda:(g.wait_for_timeout(1100),g.inner_text('#score'))[1];shot=lambda n:g.screenshot(path=f'{o}/{n}.png');rot=lambda:g.evaluate("document.querySelector('#stage').style.transform")
    g.goto('file://'+d+'/index.html',wait_until='domcontentloaded');g.wait_for_timeout(500);shot('01-menu')
    n=g.locator('.pack').count();assert n==g.evaluate('PACKS.length')
    for i in range(n):  # every pack opens
        g.locator('.pack').nth(i).click();assert g.inner_text('#name');shot(f'02-pack{i}');g.click('#toHome')
    g.locator('.pack').nth(0).click();g.click('#start');g.wait_for_timeout(1900);assert g.is_visible('#note'),'no-tilt note missing'
    # Forehead
    hold(g,'lap',80);g.click('#start');g.wait_for_timeout(200);hold(g,'lap',900);assert 'forehead' in word();assert 'rotate(0deg)' in rot(),'not upright before the round';shot('03-place')
    hold(g,'forehead',800);assert word() in '321',word();assert 'rotate(90deg)' in rot();shot('04-count');hold(g,'forehead',3000);w=word();shot('05-word')
    hold(g,'floor');assert word()=='Got it',word();shot('06-right');hold(g,'floor',500);assert word()=='Got it','moved on while still tilted'
    hold(g,'forehead');w2=word();assert w2 not in(w,'Got it');hold(g,'ceiling');assert word()=='Pass',word();shot('07-pass')
    hold(g,'forehead');hold(g,'floor');hold(g,'forehead');g.click('#end');assert score()=='2';shot('08-score');g.click('#list button >> nth=1');assert score()=='3'
    # Forehead, other way round, whole round
    g.click('#back');g.click('#start');g.wait_for_timeout(200);hold(g,'other',4000);assert 'rotate(-90deg)' in rot();hold(g,'floor2');assert word()=='Got it','other way round failed';hold(g,'other')
    g.wait_for_timeout(59300);assert 'up' in word(),word();shot('09-time-up');g.wait_for_timeout(2900);shot('09b-celebrate');assert score()=='1'
    # In front
    g.click('#back');g.click('[data-h=hand]');shot('10-front-setup');g.click('#start');g.wait_for_timeout(200);hold(g,'lap',800);assert 'friends' in word();shot('11-front-place')
    hold(g,'front',800);assert word() in '54321';hold(g,'front',5100);w=word();assert 'rotate(0deg)' in rot();shot('12-front-word')
    hold(g,'frontfloor');assert word()=='Got it',word();hold(g,'front');hold(g,'frontceiling');assert word()=='Pass',word();hold(g,'front');g.click('#end');assert score()=='1'
    # Thumbs, both holds
    g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300)
    for h in ('head','hand'):
        g.locator('.pack').nth(1).click();g.click(f'[data-h={h}]')
        if g.is_hidden('#note'):g.click('#start');g.wait_for_timeout(1900)
        g.click('#thumbs');g.mouse.click(195,350);g.wait_for_timeout(3300 if h=='head' else 5400);shot('13-thumbs-'+h);g.click('#yes');assert word()=='Got it';g.wait_for_timeout(800);g.click('#no');assert word()=='Pass';g.click('#end');assert score()=='1';g.click('#packsAgain')
    # Leaderboard: order, ties, reload, 24 hours, clearing
    g.evaluate("localStorage.setItem('tilt-board',JSON.stringify([{k:1,n:99,pack:'X',at:Date.now()-9e7},{k:2,n:3,pack:'Road Trip',at:Date.now()-5e6}]))");g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300)
    def quick(k):
        if g.is_visible('#home'):g.locator('.pack').nth(0).click()
        if g.is_visible('#setup'):
            g.click('#start');g.wait_for_timeout(1900);g.click('#thumbs')
        g.mouse.click(195,350);g.wait_for_timeout(5400)
        for _ in range(k):g.click('#yes');g.wait_for_timeout(700)
        g.click('#end')
    rank=lambda:[x.replace('\n',' ') for x in g.locator('#ranks li').all_inner_texts()]
    quick(4);assert 'New high score' in g.inner_text('#line');g.wait_for_timeout(1100);assert len(rank())==2 and 'This round' in rank()[0] and rank()[0].endswith('4') and 'Round 2' in rank()[1],rank();shot('16a-board')
    g.click('#again');quick(3);assert len(rank())==3 and 'Round 3' in rank()[0] and rank()[2].startswith('2 This round'),rank()
    g.click('#uncount');assert len(rank())==2,rank();g.click('#packsAgain');g.click('#toBoard');shot('16b-board');g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300);g.click('#toBoard');assert g.locator('#ranks2 li').count()==2
    # Sound: the test button, and repair after the phone cuts it off
    g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300)
    g.evaluate("()=>{window.made=[];const A=AudioContext;window.AudioContext=class extends A{constructor(){super();made.push(this)}}}");g.click('#home .testSound') if g.is_visible('#home') else g.click('#setup .testSound')
    g.wait_for_timeout(700);assert 'hear a bell' in g.inner_text('#toast'),g.inner_text('#toast');shot('21-sound');k=g.evaluate('made.length');assert k
    g.evaluate("made.at(-1).suspend()");g.wait_for_timeout(200);g.click('#home h1' if g.is_visible('#home') else '#name');g.wait_for_timeout(300);assert g.evaluate("made.at(-1).state")=='running'
    g.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'hidden',{value:false,configurable:true})");g.click('#home h1' if g.is_visible('#home') else '#name');g.wait_for_timeout(300);assert g.evaluate('made.length')==k+1 and g.evaluate("made.at(-2).state")=='closed' and g.evaluate("made.at(-1).state")=='running'
    g.evaluate("document.querySelector('#toast').hidden=true")
    # Menu views: groups, A to Z, most played
    g.evaluate("localStorage.setItem('tilt-plays',JSON.stringify({[PACKS[3].id]:9,[PACKS[1].id]:12,gone:50}))");g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300);names=lambda:g.locator('.pack b').all_inner_texts();view=lambda k:g.click(f'#sorts [data-s="{k}"]')
    view('top');shot('17-most-played');assert names()==[g.evaluate('PACKS[1].title'),g.evaluate('PACKS[3].title')],names();assert '12 rounds' in g.inner_text('.pack >> nth=0')
    view('az');assert names()==sorted(names(),key=str.lower) and len(names())==n;view('sports');shot('18-sports');assert 0<len(names())<n
    for k in g.locator('#sorts button').evaluate_all('b=>b.slice(2).map(x=>x.dataset.s)'):view(k);assert names(),k
    g.locator('.pack').nth(0).click();first=g.inner_text('#name');g.click('#start');g.wait_for_timeout(1900);g.click('#thumbs');g.mouse.click(195,350);g.wait_for_timeout(5400);g.click('#yes');g.wait_for_timeout(700);g.click('#end');g.click('#packsAgain');view('top');assert first in names() and len(names())==3,names()
    g.evaluate("localStorage.setItem('tilt-plays','{}')");g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300);view('top');assert g.is_visible('#noPlays') and not names();view('new');assert len(names())==n;shot('19-newest');g.locator('#home .body').evaluate('b=>b.scrollTop=900');shot('20-scrolled');g.click('#toBoard');g.locator('#uncount').count()
    # Round length: starts at the chosen time, is remembered, and is ranked apart
    g.click('#fromBoard');g.locator('.pack').nth(0).click()
    for sec in('90','120'):g.click(f'#times button[data-n="{sec}"]');assert f'You get {sec} seconds' in g.inner_text('#how')
    shot('16c-length');g.click('#toHome');g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300);quick0=g.locator('.pack').nth(0);quick0.click();assert g.get_attribute('#times button[data-n="120"]','aria-pressed')=='true'
    g.click('#start');g.wait_for_timeout(1900);g.click('#thumbs');g.mouse.click(195,350);g.wait_for_timeout(5400);assert 113<=int(g.inner_text('#clock'))<=120,g.inner_text('#clock');shot('16d-clock');g.click('#yes');g.wait_for_timeout(700);g.click('#end')
    assert '120' in g.inner_text('#ranksFor') and len(rank())==1 and 'high score' not in g.inner_text('#line'),rank();g.click('#packsAgain');g.click('#toBoard');assert g.locator('#ranks2 li').count()==1;shot('16e-lengths');g.click('#lens button[data-n="60"]');assert g.locator('#ranks2 li').count()==3
    g.click('#wipe');g.click('#wipe');assert 'No scores' in g.inner_text('#ranks2');g.click('#fromBoard')
    # Make a pack, keep it, delete it
    g.click('#toMake');shot('14-make');g.click('#write');assert 'Type a theme' in g.inner_text('#status')
    g.evaluate("window.fail='rate_limited'");g.fill('#theme','Junk drawers');g.click('#write');g.wait_for_timeout(200);assert 'limit' in g.inner_text('#status')
    g.evaluate("window.fail=null");g.click('#write');g.wait_for_timeout(400);assert g.inner_text('#name')=='<b>Junk</b> Drawer';assert g.locator('#topics button').count()==6;assert 'webSearch' not in g.evaluate('window.opts');shot('15-made')
    assert g.evaluate('store.size')==1;g.click('#toHome');assert g.locator('.pack').count()==n+1;shot('16-menu-made')
    g.reload(wait_until='domcontentloaded');g.wait_for_timeout(500);assert g.locator('.pack').count()==n+1,'made pack lost on reload'
    g.locator('.pack').nth(0).click();g.click('#drop');g.click('#drop');g.wait_for_timeout(100);assert g.locator('.pack').count()==n
    # Dropped connections: say so, skip the search next time, and keep a half-finished answer
    g.click('#toMake');g.fill('#theme','2026 memes');g.evaluate("window.fail='upstream_error'");g.click('#write');g.wait_for_timeout(200);assert 'connection dropped' in g.inner_text('#status');assert 'webSearch' in g.evaluate('window.opts')
    shot('17-dropped');g.evaluate("window.fail=null;window.cut=true");g.click('#write');g.wait_for_timeout(300);assert 'webSearch' not in g.evaluate('window.opts');assert g.locator('#topics button').count()>=3,'half-finished pack lost';assert g.inner_text('#name')=='<b>Junk</b> Drawer'
    assert not errs,errs;print('All checks passed. Screenshots in',o);b.close()
