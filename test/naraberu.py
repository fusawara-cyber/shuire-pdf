import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out/x',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
O='test/out/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for W,H in((1440,860),(1000,1000)):
        q=b.new_context(viewport={'width':W,'height':H}).new_page();q.on('pageerror',lambda e:print('ERR',e));q.on('console',lambda m:print('CON',m.text[:200]) if m.type in('error','warning') else None)
        q.goto('file://'+ROOT+'/index.html');q.set_input_files('#fi',['test/pdf/annai.pdf','test/pdf/slide.pdf','test/pdf/kaiten.pdf']);matsu(q,'S.pages.length>8',polling=200);q.wait_for_timeout(1500);print(q.inner_text('#ln'))
        q.locator('.cd').nth(5).click();q.wait_for_timeout(700);print(q.inner_text('#ln'));q.screenshot(path=O+f'L{W}.png')
        if W==1440:
            q.keyboard.press('ArrowLeft');q.wait_for_timeout(300);print(q.inner_text('#ln'));q.click('#lx');q.click('#lx');q.wait_for_timeout(500);print(q.inner_text('#ln'))
            for w in('.cd >> nth=5','#lb'):
                q.dblclick(w);q.wait_for_timeout(900);print('dbl',q.evaluate('[S.view,Math.round(zoom*geo(S.pages.find(p=>p.id===S.look)).W),$("#st").clientWidth,here()===S.look,S.pages.findIndex(p=>p.id===S.look)+1]'));q.screenshot(path=O+'L3.png');q.click('[data-v=grid]');q.wait_for_timeout(400);print(q.inner_text('#ln'),q.evaluate('S.sel.size'))
            ids=q.evaluate('S.pages.map(p=>p.id)');B=lambda n:q.locator('.cd').nth(n).bounding_box()
            a=B(3);c=B(0);q.mouse.move(a['x']+50,a['y']+50);q.mouse.down();q.mouse.move(a['x']+20,a['y']+50,steps=3);q.mouse.move(c['x']+10,c['y']+60,steps=6);q.mouse.up();q.wait_for_timeout(500);print('order',[ids.index(i) for i in q.evaluate('S.pages.map(p=>p.id)')],q.inner_text('#ln'))
            q.click('#ag [data-a=rr]');q.click('#non');q.wait_for_timeout(700);q.screenshot(path=O+'L2.png')
            h=q.locator('#lh').bounding_box();q.mouse.move(h['x']+5,400);q.mouse.down();q.mouse.move(h['x']-150,400,steps=4);q.mouse.up();q.wait_for_timeout(500);print('w',q.evaluate('$("#lk").clientWidth'))
            q.click('#lc');print('closed',q.evaluate('$("#lk").hidden'));q.click('#lo');q.click('#le');q.wait_for_timeout(700);print('edit',q.evaluate('[S.view,$("#lk").hidden,here()===S.look]'));q.click('[data-v=grid]');q.wait_for_timeout(300);q.keyboard.press('Meta+a');q.keyboard.press('Delete');q.wait_for_timeout(300);print('empty',q.evaluate('[S.pages.length,$("#lk").hidden,$("#dz").hidden]'))
