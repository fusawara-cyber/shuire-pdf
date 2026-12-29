import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out/x',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
import pypdfium2 as pd,subprocess,os
O='test/out/';os.makedirs(O,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':1280,'height':800},accept_downloads=True);q=c.new_page()
    q.on('pageerror',lambda e:print('ERR',e));q.on('console',lambda m:print('CON',m.text[:200]) if m.type in('error','warning') else None)
    q.goto('file://'+ROOT+'/index.html');q.wait_for_timeout(500);q.screenshot(path=O+'0.png')
    q.set_input_files('#fi',['test/pdf/annai.pdf','test/pdf/ichi.pdf','test/pdf/kaiten.pdf']);matsu(q,'S.pages.length>4',polling=200);q.wait_for_timeout(2500);print('pages',q.evaluate('S.pages.length'));q.screenshot(path=O+'1.png')
    ids=q.evaluate('S.pages.map(p=>p.id)')
    B=lambda i:q.evaluate('i=>{const r=cards.get(i).getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}',i)
    x,y=B(ids[4]);q.mouse.click(x,y);x2,y2=B(ids[2]);q.keyboard.down('Meta');q.mouse.click(x2,y2);q.keyboard.up('Meta')
    q.mouse.move(x2,y2);q.mouse.down();q.mouse.move(x2-30,y2,steps=4);x0,y0=B(ids[1]);q.mouse.move(x0-50,y0,steps=8);q.wait_for_timeout(400);q.screenshot(path=O+'2.png');q.mouse.up();q.wait_for_timeout(500)
    print('order',[ids.index(i) for i in q.evaluate('S.pages.map(p=>p.id)')])
    q.click('#non');q.select_option('#nf','- {n} -');q.select_option('#ns','1');q.click('#gr',position={'x':5,'y':5});q.click('#fa');q.wait_for_timeout(1500);q.screenshot(path=O+'3.png');print('sizes',q.inner_text('#fn'),q.evaluate("S.pages.map((p,i)=>label(i))"))
    # 直す
    q.click('[data-v=edit]');q.wait_for_timeout(1500);q.click('text=文字を直す >> nth=0');q.wait_for_timeout(1200);q.screenshot(path=O+'4.png')
    pa=q.locator('.pa[aria-label*="申込みの締切"]').first;pa.click();q.wait_for_timeout(700);v=q.input_value('#ed textarea');print(v);q.fill('#ed textarea',v.replace('20日（水）','27日（水）午後5時').replace('期限','締切'));q.wait_for_timeout(200);q.screenshot(path=O+'5.png');q.click('#ed .p');q.wait_for_timeout(2500);print('msg',q.inner_text('#to'))
    q.locator('.pa[aria-label*="師走の候"]').first.click();q.wait_for_timeout(300);v=q.input_value('#ed textarea');q.fill('#ed textarea',v.replace('平素は本市の教育の推進に','日頃から、神戸市の子供たちの豊かな学びのために、教育の推進に格別の'));q.click('#ed .p');q.wait_for_timeout(2500);print('msg',q.inner_text('#to'));q.screenshot(path=O+'6.png')
    # 書きこみ
    R=q.evaluate('(()=>{const r=PG.get(S.pages[0].id).getBoundingClientRect();return[r.x,r.y,zoom]})()');T=lambda n:q.locator('#tb button',has_text=n).first.click()
    P=lambda a,b2:(R[0]+a*R[2],R[1]+b2*R[2])
    def drag(a,b2,c2,d):q.mouse.move(*P(a,b2));q.mouse.down();q.mouse.move(*P((a+c2)/2,(b2+d)/2+4),steps=5);q.mouse.move(*P(c2,d),steps=5);q.mouse.up();q.wait_for_timeout(150)
    T('蛍光ペン');drag(90,195,300,212);q.locator('#tb button').filter(has_text='ペン').nth(1).click();drag(100,300,250,330);T('四角');drag(80,240,330,290);T('矢印');drag(420,300,330,265)
    q.locator('#tb button').filter(has_text='文字').nth(1).click();q.mouse.click(*P(340,310));q.wait_for_timeout(300);q.keyboard.type('要確認です');q.mouse.click(*P(520,420));q.wait_for_timeout(500);q.screenshot(path=O+'7.png');print('an',q.evaluate('S.pages[0].an.map(a=>a.t)'))
    q.click('#ac');q.click('#ky');q.wait_for_timeout(800);print('ai',q.inner_text('#to'));print(q.evaluate('textOf(S.pages[0]).then(t=>t.full)')[:420]);print('tts',q.evaluate('TT.build(S.pages[0]).then(o=>o.slice(0,7).map(x=>x.t+"/"+x.r.length))'))
    with q.expect_download() as d:q.click('#sv')
    d.value.save_as('test/out/out.pdf');print(d.value.suggested_filename,os.path.getsize('test/out/out.pdf')//1024,'KB')
    n=len(q.evaluate('UN'));[q.keyboard.press('Meta+z') for _ in range(n)];q.wait_for_timeout(600);print('undo',q.evaluate('[S.pages.length,UN.length,S.pages.map(p=>p.an.length)]'))
print(subprocess.run(['qpdf','--check','test/out/out.pdf'],capture_output=True,text=True).stdout[-160:]);print(subprocess.run(['pdftotext','-layout','test/out/out.pdf','-'],capture_output=True,text=True).stdout[:900])
D=pd.PdfDocument('test/out/out.pdf');print([D[i].get_size() for i in range(len(D))])
from PIL import Image
im=[D[i].render(scale=1.1).to_pil().convert('RGB') for i in range(min(8,len(D)))];S=Image.new('RGB',(sum(i.width for i in im[:4])+30,max(i.height for i in im[:4])),'#666');x=0
for i in im[:4]:S.paste(i,(x,0));x+=i.width+10
S.save(O+'o.png')
