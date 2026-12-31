"""Usage: python3 test_bonus.py output-dir [screenshot-dir]. Plays a round in the first pack that has bonus questions, then spins, answers and names scores."""
import sys,os,re,json
from playwright.sync_api import sync_playwright
d=os.path.abspath(sys.argv[1]);o=sys.argv[2] if len(sys.argv)>2 else '/tmp/bonus';os.makedirs(o,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':760});errs=[];g.add_init_script("window.played=[];const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer?.duration>3)played.push([performance.now(),this.buffer.duration]);return st.apply(this,a)}");g.on('pageerror',lambda e:errs.append(str(e)));shot=lambda n:g.screenshot(path=f'{o}/{n}.png')
    g.goto('file://'+d+'/index.html',wait_until='domcontentloaded');g.wait_for_timeout(300);pid=g.evaluate('QUIZZES[0]')
    def play(k=60):
        if g.is_visible('#done'):g.click('#again')
        else:
            g.click(f'.pack[data-p="{pid}"]');g.click('#start');g.wait_for_timeout(1900);g.click('#thumbs')
        g.mouse.click(195,350);g.wait_for_timeout(5300);n=0
        for _ in range(k):
            g.click('#yes');g.wait_for_timeout(660);n+=1
            if n>=5 and g.evaluate("([p,w])=>w.some(x=>QUIZ[p][x])",[pid,seen(g)]):break
        g.click('#end');g.wait_for_timeout(1100);return n
    def seen(g):return g.evaluate("(p)=>(JSON.parse(localStorage.getItem('tilt-'+p))||{}).used?.slice(-6,-1)||[]",pid)
    def bonus(kind,right):
        g.locator('#picks button').nth(0).click();w=g.inner_text('#bWord');shot('2-wheels');g.click(f'#wheels [data-d="{kind}"]');g.wait_for_timeout(1500);shot('3-spin');g.wait_for_timeout(2300);stake=g.inner_text('#stake');shot('4-stake');assert re.search(r'\+\d',stake),stake
        ang=g.evaluate("(()=>{const m=new DOMMatrix(getComputedStyle(document.querySelector('#wheel')).transform);return Math.atan2(m.b,m.a)*180/Math.PI})()");i=round(((-ang)%360)/45)%8;face=({1:[1,2,1,3,1,2,1,2],2:[2,3,2,5,3,2,'x2',3]})[kind][i];worth=int(re.search(r'\+(\d+)',stake)[1]);assert (face=='x2' and 'DOUBLE' in stake) or face==worth,(face,stake)
        g.wait_for_selector('#bAsk:visible',timeout=9000);lag=g.evaluate('performance.now()-(played.at(-1)?.[0]??0)');assert 2500<lag<3600,('orchestra cue not in step',lag);q=g.inner_text('#bQ');qs=g.evaluate("([p,w])=>QUIZ[p][w]",[pid,w]);assert any(x[1]==q and x[0]==kind for x in qs);shot('5-question');g.click('#bA button[data-i="%d"]'%(0 if right else 1));g.wait_for_timeout(300);k=g.evaluate('played.length');assert right or g.evaluate('performance.now()-played.at(-1)[0]')<600,'no sad trombone';shot('6-right' if right else '6-wrong');g.click('#bDone');return worth if right else 0
    n=play();shot('1-offer');assert g.is_visible('#offer');w=bonus(2,True);g.wait_for_timeout(2300);assert int(g.inner_text('#score'))==n+w,(g.inner_text('#score'),n,w);assert not g.is_visible('#offer'),'second bonus offered'
    if w:assert f'{n} + {w} bonus' in g.inner_text('#ranks')
    g.click('#ranks li >> nth=0');g.fill('#ranks input','  <b>ZAP</b> 99  ');g.keyboard.press('Enter');assert '<b>ZAP</b> 99' in g.inner_text('#ranks'),g.inner_text('#ranks');shot('7-named')
    m=play();assert bonus(1,False)==0;assert int(g.inner_text('#score'))==m
    g.click('#packsAgain');g.click('#toBoard');g.locator('#ranks2 li').filter(has_not_text='ZAP').first.click();g.fill('#ranks2 input','MOM');g.click('#board h1');assert 'MOM' in g.inner_text('#ranks2');shot('8-board')
    g.reload(wait_until='domcontentloaded');g.wait_for_timeout(300);g.click('#toBoard');assert 'MOM' in g.inner_text('#ranks2') and 'ZAP' in g.inner_text('#ranks2')
    g.locator('#ranks2 li').filter(has_text='MOM').first.click();g.fill('#ranks2 input','');g.keyboard.press('Enter');assert 'MOM' not in g.inner_text('#ranks2')
    # A pack without questions offers nothing, and skipping keeps the offer
    g.click('#fromBoard');play();g.locator('#picks button').nth(0).click();g.click('#noBonus');assert g.is_visible('#offer');assert not errs,errs;print('Bonus checks passed. Screenshots in',o);b.close()
