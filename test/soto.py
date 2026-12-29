"""流出しないこと：PDFを開いて以後の通信が0、よそへの送信が止まる、読み上げは機械の中の声だけ"""
import os,threading,http.server,functools;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT)
from playwright.sync_api import sync_playwright
from matsu import matsu
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
bad=0
def ok(n,a,b):
    global bad
    print('OK' if a==b else 'NG',n,a);bad+=a!=b
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':1440,'height':860});R=[];C=[]
    c.on('request',lambda r:R.append(r.url) if not r.url.startswith(('blob:','data:')) else None);q=c.new_page();q.add_init_script(open('test/koe.js').read())
    q.on('pageerror',lambda e:ok('エラー',str(e),''));q.on('console',lambda m:C.append(m.text[:160]) if 'Content Security' in m.text else None)
    q.goto(f'http://127.0.0.1:{s.server_port}/index.html');q.wait_for_timeout(800);n=len(R)
    q.set_input_files('#fi',['test/pdf/annai.pdf','test/pdf/slide.pdf','icon-192.png']);matsu(q,'S.pages.length>7');q.wait_for_timeout(800);q.click('#non');q.click('#sv');q.wait_for_timeout(1200)
    for k in('pptx','docx','xlsx','pdf','png','jpg'):q.click('#ex');q.click(f'[data-x={k}]');matsu(q,"$('#bz').hidden");q.wait_for_timeout(500)
    ok('失敗の知らせなし',q.evaluate("/うまくいきません/.test($('#to').textContent)"),False)
    q.click('[data-v=edit]');q.wait_for_timeout(600);ok('声の一覧',q.evaluate("[...$('#rv').options].map(o=>o.value)"),['k'])
    q.evaluate("window.__cl=[];toClip=async s=>{__cl.push(s)};0");q.click('#ac');q.wait_for_timeout(500);ok('写す前にたずねる',q.evaluate("[$('#ak').hidden,__cl.length]"),[False,0]);os.makedirs('test/out',exist_ok=True);q.screenshot(path='test/out/s1.png')
    q.click('#ko');q.wait_for_timeout(200);ok('やめると写さない',q.evaluate("[$('#ak').hidden,__cl.length]"),[True,0]);q.click('#ac');q.click('#ky');q.wait_for_timeout(300);ok('わかったで写す',q.evaluate('__cl.length'),1)
    ok('個人情報らしいもの',q.evaluate("[private_('a.b@example.jp ０７８-123-4567 〒650-0001'),private_('令和8年12月28日 15:30-17:00')]"),['個人情報らしいものがあります：メールアドレス 1件、電話番号 1件、郵便番号 1件',''])
    q.click('#rs');q.wait_for_timeout(800)
    if not q.evaluate("$('#sc').hidden"):q.click('#sb')
    q.wait_for_timeout(700);ok('使った声',q.evaluate('[...new Set(__voice)]'),['Kyoko']);q.evaluate("TT.stop();__voice.length=0;window.__vs=[{name:'Google 日本語',lang:'ja-JP',voiceURI:'g',localService:false}];vlist()")
    q.click('#rs');q.wait_for_timeout(600)
    if not q.evaluate("$('#sc').hidden"):q.click('#sb')
    q.wait_for_timeout(500);ok('外の声しかなければ読まない',q.evaluate('[__voice.length,!!TT.on,$("#to").hidden]'),[0,False,False])
    ok('PDFを開いて以後の通信',R[n:],[]);ok('CSPに引っかかる物なし',C,[])
    ok('よそへの送信は止まる',q.evaluate("Promise.all([fetch('https://example.com/',{method:'POST',body:'x'}).then(()=>1,()=>0),new Promise(r=>{const i=new Image();i.onload=()=>r(1);i.onerror=()=>r(0);i.src='https://example.com/a.png'})])"),[0,0]);ok('止めたのはCSP',len(C)>=2,True);ok('止めたら知らせる','止めました' in q.inner_text('#to'),True)
print('NG',bad);raise SystemExit(bool(bad))
