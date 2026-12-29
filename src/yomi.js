/* 読み上げ用：区切り、読みかえ、読む前の確認 */
(function(G){'use strict';
const Z=s=>s.replace(/[０-９Ａ-Ｚａ-ｚ：／．％]/g,c=>c==='％'?'%':String.fromCharCode(c.charCodeAt(0)-0xFEE0)),W={日:0,月:1,火:2,水:3,木:4,金:5,土:6};
const seg=typeof Intl!=='undefined'&&Intl.Segmenter?new Intl.Segmenter('ja',{granularity:'word'}):null,words=s=>seg?[...seg.segment(s)].map(x=>x.segment):s.match(/[一-龥々]+|[ぁ-ん]+|[ァ-ヶー]+|[!-~]+|./g)||[];
let dict=[];const setDict=t=>{dict=t.split(/\n/).map(l=>l.split(/[=＝]/).map(x=>x.trim())).filter(a=>a[0]&&a[1]).sort((a,b)=>b[0].length-a[0].length)};
const R=[[/https?:\/\/[!-~]+|www\.[!-~]+/y,()=>'｜ホームページのアドレス｜'],[/[\w.+-]+@[\w.-]+\.\w+/y,()=>'｜メールアドレス｜'],
 [/([0-9０-９]{1,2})[:：]([0-9０-９]{2})/y,m=>+Z(m[1])+'時'+(+Z(m[2])?+Z(m[2])+'分':'')],[/(?<=日)\s*[（(]([日月火水木金土])(?:・祝)?[）)]/y,m=>'｜'+m[1]+'曜日｜'],
 [/\s*[〜～]\s*(?=[0-9０-９午前後令平昭])/y,()=>'から｜'],[/[〜～]/y,()=>'から'],[/(?<=\d|[０-９])\s*[-－–―‐]\s*(?=[0-9０-９])/y,()=>'の'],[/[①-⑳]/y,m=>(m[0].charCodeAt(0)-0x245F)+'｜'],
 [/御(?=[一-龥])(?!中|社|礼|用達)/y,()=>'ご'],[/(?:TEL|Tel|ＴＥＬ|℡)[.:：]?/y,()=>'電話｜'],[/(?:FAX|Fax|ＦＡＸ)[.:：]?/y,()=>'ファックス｜'],[/№|No\.(?=\s*\d)/y,()=>'ナンバー'],[/[※＊*]/y,()=>''],[/(?<=^|[\s　])[・●○■□◆◇★▶►]/y,()=>''],[/・/y,()=>'｜'],
 [/[（(「『【〈《［\[]/y,()=>'｜'],[/[）)」』】〉》］\]]/y,()=>'｜'],[/[…‥]+|\.{3,}/y,()=>'｜'],[/[→⇒]/y,()=>'｜'],[/[─━―_＿]{2,}/y,()=>''],[/[　\t]+| {2,}/y,()=>'｜'],[/ /y,()=>''],[/[０-９]+/y,m=>Z(m[0])],[/[Ａ-Ｚａ-ｚ]+/y,m=>Z(m[0])]];
const PT=new Set(['は','が','を','に','で','も','て','ので','から','ため','には','では','とは','へ','と','より','まで','ながら','ように','ても','けれど','って','たら','れば']);
/* 元の文 → [{s:読む字,a,b:元の位置}] */
function pieces(t){const o=[];let i=0;while(i<t.length){let hit=0;for(const[k,v]of dict)if(t.startsWith(k,i)){o.push({s:v,a:i,b:i+k.length});i+=k.length;hit=1;break}if(hit)continue;
    for(const[re,f]of R){re.lastIndex=i;const m=re.exec(t);if(m&&m[0]){if(re.source.includes(' ')&&m[0]===' '&&/[A-Za-z]$/.test(t.slice(0,i))&&/^[A-Za-z]/.test(t.slice(i+1))){o.push({s:' ',a:i,b:i+1})}else o.push({s:f(m),a:i,b:i+m[0].length});i+=m[0].length;hit=1;break}}
    if(!hit){o.push({s:t[i],a:i,b:i+1});i++}}
  // 番号の見出し「1　日時」→「1｜日時」、長い所は助詞のあとで息をつぐ
  let run=0,ix=0;const W0=words(t),cut=new Set();for(let k=0;k<W0.length;k++){const w=W0[k];ix+=w.length;if(/[、。，．！？\s　（）()「」『』・〜～]/.test(w)){run=0;continue}run+=w.length;const n=W0[k+1]||'',rest=t.slice(ix).search(/[、。！？（「\s　]|$/);if(run>=17&&PT.has(w)&&n&&!PT.has(n)&&!/^[、。）」の]/.test(n)&&rest>=7){cut.add(ix);run=0}}
  const out=[];for(const p of o){out.push(p);if(cut.has(p.b))out.push({s:'｜',a:p.b,b:p.b})}return out}
const tidy=s=>s.replace(/｜(?=[、。！？])/g,'').replace(/([、。！？])｜+/g,'$1').replace(/｜{2,}/g,'｜').replace(/^[｜、]+|｜+$/g,'');
const yomi=t=>tidy(pieces(t).map(p=>p.s).join(''));
/* 声に渡す文と、元の文字の位置 */
function speech(t,own){let P;if(own!==undefined&&own!==null){const L=own.length;P=[...own].map((c,i)=>({s:c,a:Math.floor(i/L*t.length),b:Math.max(1,Math.ceil((i+1)/L*t.length))}))}else P=pieces(t);let s='';const at=[];for(const p of P){let x=p.s.replace(/｜/g,'、');if(x.startsWith('、')&&(!s||/[、。！？]$/.test(s)))x=x.slice(1);if(/^[。！？]/.test(x)&&s.endsWith('、')){s=s.slice(0,-1);at.pop()}for(let i=0;i<x.length;i++)at.push([p.a,p.b]);s+=x}return{s,at}}

/* ---- 読む前の確認 ---- */
const ERA={令和:2018,平成:1988,昭和:1925},ODD={'を':['を','が','は','で'],'が':['を','が','は'],'に':['を','が','に'],'は':['は','を','が'],'へ':['を','が','へ'],'で':['を','が']};
const WORD=[[/とうり(?=に|の|で|です|、|。)/,'「とおり」ではありませんか'],[/ずらい|ずらく/,'「づらい」ではありませんか'],[/永遠と(?=続|話|説|並)/,'「延々と」ではありませんか'],[/シュミレーション/,'「シミュレーション」ではありませんか'],[/コミニュ|コミュニュ/,'「コミュニケーション」ではありませんか'],[/(見|食べ|来|出|起き|着|寝|決め|考え|受け|覚え|信じ)れ(る|ます|ない|ません|た|なかった)/,'「られる」の「ら」が抜けていませんか'],[/(ご覧に|お越しに|お見えに|お話しに|お帰りに)なられ|おっしゃられ|召し上がられ/,'敬語が重なっています'],[/(です|でした|ました|ません|ください)\1/,'同じ言葉が続いています'],[/(?:いただ|頂)きますようお願いいたします(?!。|$|[」）])/,'文の終わりの「。」が抜けていませんか']];
function check(t,cx){const f=[],s=Z(t);
  if(/[\uFFFD\uE000-\uF8FF□]{1}(?=[ぁ-ん一-龥])|\uFFFD/.test(t))f.push('読めない文字が混じっています');
  for(const m of s.matchAll(/(?:(令和|平成|昭和)\s*(\d+|元)\s*年|(\d{4})\s*年)?\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*[（(]\s*([日月火水木金土]))?/g)){let y=m[3]?+m[3]:m[1]?ERA[m[1]]+(m[2]==='元'?1:+m[2]):0;if(y)cx.year=y;const mo=+m[4],d=+m[5];const ok=v=>{const x=new Date(v,mo-1,d);return x.getMonth()===mo-1&&x.getDate()===d?x.getDay():-1};
    if(mo<1||mo>12||d<1||d>31||(y?ok(y)<0:ok(2024)<0)){f.push(`${mo}月${d}日という日はありません`);continue}
    if(m[6]){const w=W[m[6]],c=y?[y]:cx.year?[cx.year,cx.year+1]:[];if(c.length&&!c.some(v=>ok(v)===w)){const v=c[0];f.push(`${v}年${mo}月${d}日は${'日月火水木金土'[ok(v)]}曜日です（文では${m[6]}曜日）`)}}}
  for(const m of s.matchAll(/(\d{1,2})[:時](\d{2})?分?\s*(?:〜|～|から|-|－)\s*(\d{1,2})[:時](\d{2})?/g)){const a=+m[1]*60+(+m[2]||0),b=+m[3]*60+(+m[4]||0);if(a>=b&&!(+m[1]>=9&&+m[3]<=6))f.push('終わりの時刻が、始まりより前になっています');if(+m[1]>24||+m[3]>24||+m[2]>59||+m[4]>59)f.push('時刻の数字がおかしいです')}
  const w=words(t);for(let i=0;i+1<w.length;i++){const a=w[i],b=w[i+1];if(ODD[a]&&ODD[a].includes(b))f.push(`「${(w[i-1]||'')+a+b}」の助詞が重なっています`);if(a===b&&a.length>=2&&/^[一-龥ァ-ヶー]+$/.test(a))f.push(`「${a}」が2回続いています`)}
  for(const[re,x]of WORD){const m=re.exec(t);if(m)f.push(`「${m[0]}」：${x}`)}
  if(cx.end&&t.length>14&&/(?:[^ぁ-ん](?:は|が|を|に|で|と|の|や)|、)$/.test(t.trim()))f.push('文が途中で切れているかもしれません');
  if(cx.prev&&cx.prev===t&&t.length>8)f.push('前と同じ文が続いています');cx.prev=t;return[...new Set(f)]}
function pairs(t){let r='';for(const[a,b]of['（）','「」','『』','【】']){let d=0,bad=false;for(const c of t){if(c===a)d++;if(c===b&&--d<0){bad=true;break}}if(d||bad)r=`かっこ「${a}${b}」の数が合っていません`}return r}
G.Yomi={pieces,yomi,speech,check,pairs,setDict,words}})(typeof window!=='undefined'?window:globalThis);
