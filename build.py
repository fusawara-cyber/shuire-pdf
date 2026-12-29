#!/usr/bin/env python3
"""src/ の部品を1つの index.html に組み立てる。先に npm install --ignore-scripts を実行しておく。"""
import gzip,base64,json,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
n='node_modules/';z=lambda b:base64.b64encode(gzip.compress(b,9,mtime=0)).decode();rd=lambda p:open(p,'rb').read()
cm={os.path.basename(f)[:-6]:base64.b64encode(rd(f)).decode() for f in sorted(glob.glob(n+'pdfjs-dist/cmaps/*.bcmap'))}
js=lambda p:'<script>'+rd(p).decode().replace('</script','<\\/script').replace('<!--','<\\!--')+'</script>\n'
d=lambda i,b:f'<script type="text/plain" id="{i}">{z(b)}</script>\n'
L=d('fg',rd(n+'@expo-google-fonts/biz-udgothic/400Regular/BIZUDGothic_400Regular.ttf'))+d('fm',rd(n+'@expo-google-fonts/biz-udmincho/400Regular/BIZUDMincho_400Regular.ttf'))+d('cm',json.dumps(cm).encode())
L+=js(n+'pdfjs-dist/legacy/build/pdf.worker.min.js')+js(n+'pdfjs-dist/legacy/build/pdf.min.js')+js(n+'pdf-lib/dist/pdf-lib.min.js')+''.join(js('src/'+f) for f in ('core.js','subfont.js','yomi.js','export.js','app.js'))
h=rd('src/app.html').decode().replace('<!--LIBS-->',L)
a='<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">';assert h.count(a)==1
h=h.replace(a,a+'\n<meta name="description" content="PDFの並べ替え、ページ番号、文字の打ち直し、書きこみ、読み上げ、PowerPointなどへの書き出し。ファイルは外へ送りません。"><meta name="theme-color" content="#f6f8f8"><meta name="apple-mobile-web-app-title" content="Akane PDF"><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png">')
i=h.rindex('</body>');h=h[:i]+"<script>if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(()=>{})</script>\n"+h[i:]
open('index.html','w').write(h);print('index.html',len(h.encode())//1024,'KB')
