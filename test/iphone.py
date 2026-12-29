import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out/x',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
import json
O='test/out/'
MOCK=open('test/koe.js').read()
SH="navigator.canShare=()=>true;navigator.share=async o=>{window.__sh=o.files[0].name+' '+o.files[0].size+' '+o.files[0].type};"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,has_touch=True,is_mobile=True);q=c.new_page();q.add_init_script(MOCK+SH);q.on('pageerror',lambda e:print('ERR',e));q.on('console',lambda m:print('CON',m.text[:200]) if m.type in('error','warning') else None)
    cd=c.new_cdp_session(q)
    def T(t,*pts):cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    def swipe(a,b2,n=8,hold=0):
        T('touchStart',a);q.wait_for_timeout(hold or 16)
        for k in range(1,n+1):T('touchMove',(a[0]+(b2[0]-a[0])*k/n,a[1]+(b2[1]-a[1])*k/n));q.wait_for_timeout(16)
        q.wait_for_timeout(120);T('touchEnd');q.wait_for_timeout(350)
    def tap(x,y):T('touchStart',(x,y));T('touchEnd');q.wait_for_timeout(40)
    q.goto('file://'+ROOT+'/index.html');q.wait_for_timeout(400);q.screenshot(path=O+'m0.png')
    q.set_input_files('#fi',['test/pdf/annai.pdf','test/pdf/slide.pdf','test/pdf/kaiten.pdf','test/pdf/annai.pdf']);matsu(q,'S.pages.length>12',polling=200);q.wait_for_timeout(1500);q.evaluate("$('#to').hidden=true");q.screenshot(path=O+'m1.png')
    ids=q.evaluate('S.pages.map(p=>p.id)');B=lambda i:q.evaluate('i=>{const r=cards.get(i).getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}',i);od=lambda:[ids.index(i)+1 for i in q.evaluate('S.pages.map(p=>p.id)')]
    swipe(B(ids[4]),(200,250));print('scroll',q.evaluate("$('#st').scrollTop"),od()==list(range(1,14)),q.evaluate('S.sel.size'));q.evaluate("$('#st').scrollTop=0");q.wait_for_timeout(200)
    a=B(ids[4]);d=B(ids[0]);T('touchStart',a);q.wait_for_timeout(450)
    for k in range(1,9):T('touchMove',(a[0]+(d[0]-30-a[0])*k/8,a[1]+(d[1]-a[1])*k/8));q.wait_for_timeout(30)
    q.wait_for_timeout(250);q.screenshot(path=O+'m2.png');T('touchEnd');q.wait_for_timeout(500);print('drag',od(),'scroll',q.evaluate("$('#st').scrollTop"))
    tap(*B(ids[1]));q.wait_for_timeout(900);q.screenshot(path=O+'m3.png');print('look',q.inner_text('#ln'));lb=q.locator('#lb').bounding_box();my=lb['y']+lb['height']/2
    swipe((300,my),(120,my));print('swipe',q.inner_text('#ln'));q.locator('.la [data-a=rr]').tap();q.wait_for_timeout(400);print('rot',q.evaluate('S.pages.filter(p=>p.rot).length'));q.locator('#lc').tap();q.wait_for_timeout(200)
    q.locator('#ms').tap();[ (tap(*B(i)),q.wait_for_timeout(80)) for i in (ids[5],ids[6])];q.wait_for_timeout(200);q.screenshot(path=O+'m4.png')
    a=B(ids[5]);d=B(ids[4]);T('touchStart',a);q.wait_for_timeout(450)
    for k in range(1,9):T('touchMove',(a[0]+(d[0]-30-a[0])*k/8,a[1]+(d[1]-a[1])*k/8));q.wait_for_timeout(30)
    q.wait_for_timeout(200);T('touchEnd');q.wait_for_timeout(500);print('multi drag',od());q.locator('#mt [data-a=del]').tap();q.wait_for_timeout(300);print('del',q.evaluate('S.pages.length'));q.locator('#ms').tap()
    q.locator('#bs').tap();q.wait_for_timeout(350);q.locator('#non').tap();q.wait_for_timeout(600);q.screenshot(path=O+'m5.png');q.locator('#fa').scroll_into_view_if_needed();q.locator('#fa').tap();q.wait_for_timeout(300);print(q.evaluate("$('#fn').textContent"));q.locator('#bk').tap(position={'x':100,'y':80});print('sheet',q.evaluate("document.body.className"))
    # 2回押す
    x,y=B(ids[0]);tap(x,y);tap(x,y);q.wait_for_timeout(1200);print('wide',q.evaluate("[S.view,Math.round(zoom*geo(S.pages[0]).W),S.pages.findIndex(p=>p.id===here())+1,S.pages.findIndex(p=>p.id===S.look)+1]"));q.screenshot(path=O+'m6.png')
    st=q.evaluate("$('#st').scrollTop");swipe((200,600),(200,350));print('edit scroll',q.evaluate("$('#st').scrollTop")-st)
    z=q.evaluate('zoom');T('touchStart',(150,350),(240,350))
    for k in range(1,9):T('touchMove',(150-k*8,350),(240+k*8,350));q.wait_for_timeout(16)
    T('touchEnd');q.wait_for_timeout(500);print('pinch',round(q.evaluate('zoom')/z,2),'n',q.evaluate('S.pages.map(p=>p.an.length).reduce((a,b)=>a+b)'));q.evaluate('fitZ();toPage(S.look)');q.wait_for_timeout(500)
    q.locator('#tb button',has_text='蛍光ペン').tap();n=q.evaluate("$('#st').scrollTop");swipe((80,190),(260,205));print('hl',q.evaluate('S.pages.find(p=>p.id===here()).an.map(a=>a.t)'),q.evaluate("$('#st').scrollTop")==n)
    q.locator('#tb button',has_text='選ぶ').tap();q.wait_for_timeout(100);T('touchStart',(150,197));q.wait_for_timeout(20);[ (T('touchMove',(150,197+k*8)),q.wait_for_timeout(16)) for k in range(1,9)];T('touchEnd');q.wait_for_timeout(300);print('move',q.evaluate('S.pages.find(p=>p.id===here()).an.map(a=>Math.round(a.y*zoom))'),q.evaluate("$('#st').scrollTop")==n)
    q.locator('#tb button',has_text='文字を直す').tap();q.wait_for_timeout(900);q.locator('.pa[aria-label*="申込みの締切"]').first.tap();q.wait_for_timeout(700);q.screenshot(path=O+'m7.png');v=q.input_value('#ed textarea');q.fill('#ed textarea',v.replace('期限','締切'));q.locator('#ed .p').tap();q.wait_for_timeout(2000);print('fix',q.inner_text('#to'))
    q.locator('#tb button',has_text='コメント').tap();swipe((120,300),(200,420));q.keyboard.type('確認ずみ');q.wait_for_timeout(200);q.screenshot(path=O+'m8.png');q.evaluate("document.activeElement.blur()");q.wait_for_timeout(400);print('cm',q.evaluate('S.pages.find(p=>p.id===S.look).an.map(a=>a.t)'))
    q.locator('#bs').tap();q.wait_for_timeout(300);q.locator('#rs').tap();q.wait_for_timeout(1200);print('sc',q.evaluate("$('#sc').hidden"));q.screenshot(path=O+'m9.png')
    q.evaluate("TT.stop();script('all')");q.wait_for_timeout(300);q.screenshot(path=O+'m14.png')
    if not q.evaluate("$('#sc').hidden"):q.locator('#sb').tap()
    q.wait_for_timeout(300);q.locator('#rp').tap();q.wait_for_timeout(200);q.screenshot(path=O+'m10.png');q.locator('#rx').tap()
    q.locator('#sv').tap();q.wait_for_timeout(1500);q.screenshot(path=O+'m11.png');q.locator('#gg').tap();q.wait_for_timeout(300);print('share',q.evaluate('window.__sh'),q.evaluate("$('#gv').hidden"))
    q.locator('#ex').tap();q.wait_for_timeout(200);q.locator('[data-x=pptx]').tap();q.wait_for_timeout(5000);q.locator('#gg').tap();q.wait_for_timeout(200);print(q.evaluate('window.__sh'))
    q.set_viewport_size({'width':844,'height':390});q.wait_for_timeout(700);q.screenshot(path=O+'m12.png');q.locator('#bn [data-v=grid]').tap();q.wait_for_timeout(600);q.screenshot(path=O+'m13.png')
