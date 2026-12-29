"""分けて保存：すき間、並べ替え・消す・もどすとの関係、別々のPDF、iPhoneの画面"""
import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('test/out/x',exist_ok=True)
from playwright.sync_api import sync_playwright
from matsu import matsu
import pypdfium2 as P
O='test/out/'
SH="navigator.canShare=()=>true;navigator.share=async o=>{window.__sh=o.files.map(f=>f.name)};"
F=['test/pdf/annai.pdf','test/pdf/slide.pdf','test/pdf/kaiten.pdf']
bad=0
def ok(n,a,b):
    global bad
    print('OK' if a==b else 'NG',n,a,'' if a==b else f'（正しくは {b}）');bad+=a!=b
def start(q):
    q.on('pageerror',lambda e:ok('エラー',str(e),''));q.goto('file://'+ROOT+'/index.html');q.set_input_files('#fi',F);matsu(q,'S.pages.length>8',polling=200);q.wait_for_timeout(1200)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    q=b.new_context(viewport={'width':1440,'height':860},accept_downloads=True).new_page();start(q)
    N=q.evaluate('S.pages.length');ids=q.evaluate('S.pages.map(p=>p.id)');L=lambda:q.evaluate('parts().map(g=>g.length)');od=lambda:[ids.index(i) for i in q.evaluate('S.pages.map(p=>p.id)')]
    sc=lambda n:(q.locator('.cd').nth(n).hover(),q.locator('.cd .ci').nth(n).click(),q.wait_for_timeout(300))
    print('pages',N);sc(3)
    ok('はさみ',L(),[3,N-3]);ok('選択は変わらない',q.evaluate('S.sel.size'),0);ok('すき間が広がる',q.locator('.br').count(),1)
    sc(6);ok('2か所',L(),[3,3,N-6]);q.screenshot(path=O+'w1.png')
    def drag(i,j,right):
        a=q.locator('.cd').nth(i).bounding_box();c=q.locator('.cd').nth(j).bounding_box();x=c['x']+(c['width']-8 if right else 8);y=c['y']+c['height']/2
        q.mouse.move(a['x']+60,a['y']+70);q.mouse.down();q.mouse.move(a['x']+75,a['y']+70,steps=3);q.mouse.move(x,y,steps=8);q.wait_for_timeout(250);q.mouse.up();q.wait_for_timeout(400)
    drag(0,2,True);ok('まとまりの中で動かす',[od()[:4],L()],[[1,2,0,3],[3,3,N-6]]);q.click('#un')
    drag(3,1,False);ok('先頭のページを前のまとまりへ',[od()[:5],L()],[[0,3,1,2,4],[4,2,N-6]]);q.click('#un');ok('もどす',[od()==list(range(N)),L()],[True,[3,3,N-6]])
    drag(0,3,False);ok('次のまとまりの先頭へ',[od()[:4],L()],[[1,2,0,3],[2,4,N-6]]);q.click('#un')
    q.locator('.cd').nth(3).click();q.keyboard.press('Delete');q.wait_for_timeout(200);ok('先頭を消しても分かれたまま',L(),[3,2,N-6]);q.click('#un')
    q.locator('.cd').nth(3).click();q.click('#ag [data-a=dup]');ok('複製',L(),[3,4,N-6]);q.click('#un')
    q.locator('.cd').nth(3).focus();q.keyboard.press('Alt+ArrowLeft');ok('キーで入れ替え',[od()[:4],L()],[[0,1,3,2],[3,3,N-6]]);q.click('#un')
    q.click('.br button >> nth=0');ok('×でつなぐ',L(),[6,N-6]);q.click('#un')
    dl=[];q.on('download',lambda d:dl.append(d));q.click('#ks');q.wait_for_timeout(5000)
    ok('ファイル名',[d.suggested_filename for d in dl],['annai_1（1-3ページ）.pdf','annai_2（4-6ページ）.pdf',f'annai_3（7-{N}ページ）.pdf'])
    for d in dl:d.save_as(O+'x/'+d.suggested_filename)
    src=[pg.get_textpage().get_text_range()[:60] for f in F for pg in P.PdfDocument(f)];out=[[pg.get_textpage().get_text_range()[:60] for pg in P.PdfDocument(O+'x/'+d.suggested_filename)] for d in dl]
    ok('枚数',[len(o) for o in out],[3,3,N-6]);ok('中身と順番',sum(out,[])==src,True)
    dl.clear();q.click('#kl button >> nth=1');q.wait_for_timeout(1500);ok('これだけ保存',[d.suggested_filename for d in dl],['annai_2（4-6ページ）.pdf'])
    q.fill('#kn','2');q.click('#kg');q.wait_for_timeout(500);ok('2ページごと',L(),[2]*(N//2)+[1]*(N%2));q.click('#kb');q.wait_for_timeout(700);q.screenshot(path=O+'w2.png');q.click('#kc');ok('やめる',[L(),q.locator('.br').count()],[[N],0])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);q=c.new_page();q.add_init_script(SH);start(q)
    q.locator('#kt').tap();q.wait_for_timeout(500);q.screenshot(path=O+'w3.png');q.locator('.ci').nth(2).tap();q.wait_for_timeout(300);q.locator('.ci').nth(5).tap();q.wait_for_timeout(700);ok('iPhone',L(),[2,3,N-5]);q.screenshot(path=O+'w4.png')
    q.locator('#kt').tap();q.wait_for_timeout(600);q.screenshot(path=O+'w5.png');q.locator('#kv').tap();q.wait_for_timeout(4000);q.locator('#gg').tap();q.wait_for_timeout(300);ok('まとめて共有',len(q.evaluate('window.__sh')or[]),3)
    q.locator('#bs').tap();q.wait_for_timeout(400);q.locator('#kr').scroll_into_view_if_needed();q.screenshot(path=O+'w6.png')
print('NG',bad);raise SystemExit(bool(bad))
