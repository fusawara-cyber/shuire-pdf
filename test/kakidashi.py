import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out/x',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
import subprocess,os,glob
O='test/out/';subprocess.run('rm -rf test/out/x;mkdir -p test/out/x',shell=True)
MOCK=open('test/koe.js').read().replace('u.onend&&u.onend({})','(u.onboundary&&u.onboundary({name:"word",charIndex:4,charLength:3}),window.__hold||u.onend&&u.onend({}))')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def pg(f,n):
        c=b.new_context(viewport={'width':1440,'height':860},accept_downloads=True);q=c.new_page();q.add_init_script(MOCK);q.on('pageerror',lambda e:print('ERR',e));q.on('console',lambda m:print('CON',m.text[:200]) if m.type in('error','warning') else None);q.goto('file://'+ROOT+'/index.html');q.set_input_files('#fi',f);matsu(q,f'S.pages.length>={n}',polling=200);q.wait_for_timeout(1200);return q
    q=pg('test/pdf/slide.pdf',3);q.click('#ex');q.wait_for_timeout(200);q.screenshot(path=O+'e0.png');q.click('#ex')
    for k in ('pptx','docx','xlsx','png','jpg'):
        q.click('#ex')
        with q.expect_download(timeout=60000) as d:q.click(f'[data-x={k}]')
        d.value.save_as('test/out/x/sl_'+d.value.suggested_filename);print(d.value.suggested_filename,os.path.getsize('test/out/x/sl_'+d.value.suggested_filename)//1024,'KB');q.wait_for_timeout(300)
    q=pg('test/pdf/annai.pdf',4)
    for k in ('docx','xlsx','pptx'):
        q.click('#ex')
        with q.expect_download(timeout=60000) as d:q.click(f'[data-x={k}]')
        d.value.save_as('test/out/x/t_'+d.value.suggested_filename);q.wait_for_timeout(300)
    ed='''async([f,t,o])=>{const p=S.pages[0],Q=await parasOf(p),k=Q.findIndex(q=>q.text.includes(f));await apply(p.id,k,Q[k].text.replace(f,t),o||{})}'''
    q.evaluate(ed,['20日（水）','20日（木）']);q.evaluate(ed,['写真を使い','写真をを使い'])
    q.click('[data-v=edit]');q.wait_for_timeout(1200);q.click('#rs');q.wait_for_timeout(700);q.screenshot(path=O+'r0.png');print('n',q.inner_text('#sn'))
    q.evaluate("$('#sa').click()");q.click('#ky');q.wait_for_timeout(300);q.fill('#sp textarea','なにか\n5｜さて、標記の研修会を次のとおり実施いたします。｜短く\n| 7 | おかしい文 | 理由です |');q.click('#sg');q.wait_for_timeout(300);print('ai',q.inner_text('#to'),q.inner_text('#sn'));q.screenshot(path=O+'r1.png')
    q.locator('.sr',has_text='曜日です').locator('button',has_text='PDFの文字を直す').click();q.wait_for_timeout(1200);q.screenshot(path=O+'r2.png');print('ed',q.evaluate("!!ED&&ED.querySelector('textarea').value"));q.keyboard.press('Escape')
    q.evaluate("window.__hold=1");q.click('#rs');q.wait_for_timeout(500);q.click('#sb');q.wait_for_timeout(200);q.evaluate("TT.i=5;TT.redo()");q.wait_for_timeout(500);q.screenshot(path=O+'r3.png');print('say',q.evaluate("__say.slice(-1)[0]"),'|',q.inner_text('#cp mark'))
    q.click('#pn');q.wait_for_timeout(400);print(q.inner_text('#cp'));q.click('#pe');q.wait_for_timeout(400);print('pause',q.evaluate('TT.paused'),q.evaluate("document.activeElement.value"));q.click('#sx');q.click('#rx')
    # 線
    R=q.evaluate('(()=>{const s=$("#st");s.scrollTop=0;const r=PG.get(S.pages[0].id).getBoundingClientRect();return[r.x,r.y,zoom]})()');T=lambda n:q.locator('#tb button',has_text=n).first.click()
    P=lambda a,c:(R[0]+a*R[2],R[1]+c*R[2])
    def drag(a,c,e,f):q.mouse.move(*P(a,c));q.mouse.down();q.mouse.move(*P((a+e)/2,(c+f)/2),steps=4);q.mouse.move(*P(e,f),steps=4);q.mouse.up();q.wait_for_timeout(150)
    T('直線');drag(90,262,330,266);T('二重線');drag(140,300,300,303);T('丸囲み');drag(250,205,360,228);T('矢印');drag(400,330,330,290);q.wait_for_timeout(400);q.screenshot(path=O+'r4.png');print(q.evaluate('S.pages[0].an.map(a=>[a.t,a.p])'))
    with q.expect_download() as d:q.click('#sv')
    d.value.save_as('test/out/x/lines.pdf')
