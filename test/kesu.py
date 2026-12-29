"""×で1枚ずつ消す：続けて消す、選択と分ける所を保つ、もどす、iPhoneの「消す」"""
import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
O='test/out/';bad=0
def ok(n,a,b):
    global bad
    print('OK' if a==b else 'NG',n,a,'' if a==b else f'（正しくは {b}）');bad+=a!=b
def start(q):
    q.on('pageerror',lambda e:ok('エラー',str(e),''));q.goto('file://'+ROOT+'/index.html');q.set_input_files('#fi',['test/pdf/annai.pdf','test/pdf/slide.pdf','test/pdf/kaiten.pdf']);matsu(q,'S.pages.length>8');q.wait_for_timeout(1000);return q.evaluate('S.pages.map(p=>p.id)')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');q=b.new_context(viewport={'width':1440,'height':860}).new_page();ids=start(q);od=lambda:[ids.index(i) for i in q.evaluate('S.pages.map(p=>p.id)')]
    q.locator('.cd').nth(5).hover();q.wait_for_timeout(200);q.screenshot(path=O+'k1.png');q.locator('.cd').nth(0).click();q.evaluate('setCut(S.pages[3].id,true)');q.wait_for_timeout(300)
    q.locator('.cd').nth(1).hover();x=q.locator('.xb').nth(1).bounding_box();X=(x['x']+13,x['y']+13)
    q.mouse.click(*X);q.wait_for_timeout(350);ok('1回で消える',od(),[0,2,3,4,5,6,7,8]);q.mouse.click(*X);q.wait_for_timeout(350);ok('同じ所で続けて消す',od(),[0,3,4,5,6,7,8])
    ok('選んだページと画面はそのまま',q.evaluate('[S.sel.size,S.sel.has(S.pages[0].id),S.view]'),[1,True,'grid']);ok('分ける所',q.evaluate('parts().map(g=>g.length)'),[1,6])
    q.click('#un');ok('もどす1',od(),[0,2,3,4,5,6,7,8]);q.click('#un');ok('もどす2',od(),list(range(9)));q.click('#re');ok('やり直す',len(od()),8);q.click('#un')
    q.locator('.cd').nth(4).click();q.locator('.xb').nth(4).click();q.wait_for_timeout(300);ok('大きな表示は次のページへ',q.inner_text('#ln')[:3],'5／8')
    for _ in range(8):q.locator('.cd').first.hover();q.locator('.xb').first.click();q.wait_for_timeout(230)
    ok('全部消す',q.evaluate('[S.pages.length,$("#dz").hidden]'),[0,False]);q.click('#un');ok('最後の1枚を戻す',len(od()),1)
    q=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True).new_page();ids=start(q)
    ok('ふだんは×もはさみも出ない',q.evaluate("[...document.querySelectorAll('.xb,.ci')].filter(e=>e.offsetWidth).length"),0);q.locator('#kd').tap();q.wait_for_timeout(500);q.screenshot(path=O+'k2.png')
    for _ in range(3):q.locator('.xb').nth(1).tap();q.wait_for_timeout(300)
    ok('iPhone',od(),[0,4,5,6,7,8]);q.locator('#kd').tap();q.evaluate('setCut(S.pages[2].id,true)');q.wait_for_timeout(500);q.screenshot(path=O+'k3.png');ok('上の帯がはみ出さない',q.evaluate("$('#mt').scrollWidth<=$('#mt').clientWidth"),True)
print('NG',bad);raise SystemExit(bool(bad))
