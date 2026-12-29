import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out/x',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
import subprocess
O='test/out/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');q=b.new_context(viewport={'width':1440,'height':860},accept_downloads=True).new_page();q.on('pageerror',lambda e:print('ERR',e));q.on('console',lambda m:print('CON',m.text[:200]) if m.type in('error','warning') else None)
    q.goto('file://'+ROOT+'/index.html');q.set_input_files('#fi','test/pdf/annai.pdf');matsu(q,'S.pages.length>3',polling=200);q.click('[data-v=edit]');q.wait_for_timeout(1500)
    R=q.evaluate('(()=>{const r=PG.get(S.pages[0].id).getBoundingClientRect();return[r.x,r.y,zoom]})()');P=lambda a,c:(R[0]+a*R[2],R[1]+c*R[2]);T=lambda n:q.locator('#tb button',has_text=n).first.click()
    def drag(a,c,e,f):q.mouse.move(*P(a,c));q.mouse.down();q.mouse.move(*P((a+e)/2,(c+f)/2),steps=4);q.mouse.move(*P(e,f),steps=4);q.mouse.up();q.wait_for_timeout(350)
    T('コメント');q.wait_for_timeout(100);drag(240,218,360,268);q.keyboard.type('曜日を確かめてください。水曜日で合っていますか？\n担当：事務局 ABC long');q.wait_for_timeout(200);q.screenshot(path=O+'k0.png');q.mouse.click(*P(560,330));q.wait_for_timeout(500);q.screenshot(path=O+'k1.png');print(q.evaluate('S.pages[0].an'))
    q.mouse.click(*P(420,280));q.wait_for_timeout(200);a=q.evaluate('(()=>{const b=box(S.pages[0].an[0]);return b})()');drag(a[0]+a[2],a[1]+a[3]/2,a[0]+a[2]+50,a[1]+a[3]/2);drag(240,218,150,205);drag(a[0]+30,a[1]+12,a[0]+10,a[1]+30)
    T('コメント');q.mouse.click(*P(90,330));q.wait_for_timeout(300);q.keyboard.type('引き出し線なし');q.mouse.click(*P(560,330));q.wait_for_timeout(500);q.mouse.dblclick(*P(120,338));q.wait_for_timeout(300);print('edit',q.evaluate("!!ED&&ED.querySelector('textarea').value"));q.keyboard.press('End');q.keyboard.type('です');q.keyboard.press('Escape');q.wait_for_timeout(400);q.screenshot(path=O+'k2.png');print(q.evaluate('S.pages[0].an.map(a=>[a.s,a.w,a.tip])'))
    T('矢印');drag(420,120,330,150);T('丸囲み');drag(170,90,300,130);T('二重線');drag(90,470,300,471);T('四角');drag(330,440,450,480)
    def ex(k,n):
        q.click('#ex');q.wait_for_timeout(100)
        with q.expect_download(timeout=60000) as d:q.click(f'[data-x={k}]')
        d.value.save_as('test/out/x/'+n);q.wait_for_timeout(300);return d.value.suggested_filename
    print(ex('pdf','k.pdf'),ex('pptx','k.pptx'),ex('docx','k.docx'));q.click('#ex');q.screenshot(path=O+'k3.png');q.click('#ec input');q.click('#ex');print(ex('pdf','k2.pdf'),'dirty',q.evaluate('[S.dirty,HIDE===null]'))
    n=q.evaluate('UN.length');q.click('#un');q.click('#un');print('undo',n,q.evaluate('[UN.length,RE.length]'));q.click('#re');print(q.evaluate('[UN.length,RE.length]'))
    q.click('[data-v=grid]');q.click('.cd >> nth=0');q.click('#ag [data-a=rr]');q.wait_for_timeout(500);q.screenshot(path=O+'k4.png')
for f in('k','k2'):t=subprocess.run(['pdftotext','-l','1','test/out/x/'+f+'.pdf','-'],capture_output=True,text=True).stdout;print(f,'曜日を確かめて' in t)
print('docx','曜日を確かめて' in subprocess.run('unzip -p test/out/x/k.docx word/document.xml',shell=True,capture_output=True,text=True).stdout,'pptx','曜日を確かめて' in subprocess.run('unzip -p test/out/x/k.pptx ppt/slides/slide1.xml',shell=True,capture_output=True,text=True).stdout)
subprocess.run('cd test/out/x;soffice --headless --convert-to pdf --outdir kk k.pptx',shell=True,capture_output=True)
import pypdfium2 as pd
from PIL import Image
S=Image.new('RGB',(1500,900),'#555');S.paste(pd.PdfDocument('test/out/x/k.pdf')[0].render(scale=1.2).to_pil(),(0,0));S.paste(pd.PdfDocument('test/out/x/kk/k.pdf')[0].render(scale=1.2).to_pil(),(740,0));S.save(O+'k5.png')
