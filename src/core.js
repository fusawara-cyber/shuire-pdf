/* 文章の打ち直し：PDFの描画命令を読み、文字の位置を求め、消して書き直す */
(function(G){'use strict';
const L=G.PDFLib,{PDFName,PDFDict,PDFArray,PDFNumber,PDFRawStream,PDFStream,PDFRef}=L;
const N=s=>PDFName.of(s),mul=(a,b)=>[a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5]];
const L1=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return s};
const bytes=s=>{const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
const sdata=s=>s instanceof PDFRawStream?L.decodePDFRawStream(s).decode():s.getContents?s.getContents():new Uint8Array();

/* ---- 読み取り（文字列は1文字=1バイト） ---- */
const WS=/[\0\t\n\f\r ]/,DL=/[\0\t\n\f\r ()<>\[\]{}\/%]/;
function tokens(s,p0=0){let p=p0;const n=s.length;
  function one(){for(;;){while(p<n&&WS.test(s[p]))p++;if(s[p]==='%'){while(p<n&&s[p]!=='\n'&&s[p]!=='\r')p++;continue}break}
    if(p>=n)return null;const st=p,c=s[p];
    if(c==='('){let d=1,o='';p++;while(p<n&&d){const k=s[p++];if(k==='\\'){const e=s[p++];if(e>='0'&&e<='7'){let v=e;while(v.length<3&&s[p]>='0'&&s[p]<='7')v+=s[p++];o+=String.fromCharCode(parseInt(v,8)&255)}else if(e==='\r'){if(s[p]==='\n')p++}else if(e!=='\n')o+=({n:'\n',r:'\r',t:'\t',b:'\b',f:'\f'})[e]||e}else if(k==='('){d++;o+=k}else if(k===')'){if(--d)o+=k}else o+=k}return{t:'s',v:o,st}}
    if(c==='<'&&s[p+1]==='<'){p+=2;const a=[];for(;;){while(p<n&&WS.test(s[p]))p++;if(p>=n)break;if(s[p]==='>'){p+=2;break}const x=one();if(!x)break;a.push(x)}return{t:'d',v:a,st,en:p}}
    if(c==='<'){const e=s.indexOf('>',p);let h=s.slice(p+1,e<0?n:e).replace(/[^0-9a-f]/gi,'');if(h.length%2)h+='0';p=e<0?n:e+1;let o='';for(let i=0;i<h.length;i+=2)o+=String.fromCharCode(parseInt(h.substr(i,2),16));return{t:'s',v:o,st}}
    if(c==='['){p++;const a=[];for(;;){while(p<n&&WS.test(s[p]))p++;if(p>=n)break;if(s[p]===']'){p++;break}const x=one();if(!x)break;a.push(x)}return{t:'a',v:a,st}}
    if(c==='/'){p++;while(p<n&&!DL.test(s[p]))p++;return{t:'n',v:s.slice(st+1,p).replace(/#([0-9a-f]{2})/gi,(_,h)=>String.fromCharCode(parseInt(h,16))),st}}
    if(DL.test(c)){p++;return{t:'o',v:c,st}}
    while(p<n&&!DL.test(s[p]))p++;const w=s.slice(st,p);return/^[+-]?[\d.]/.test(w)?{t:'f',v:parseFloat(w)||0,st}:{t:'o',v:w,st}}
  return{one,get p(){return p},set p(v){p=v}}}
function ops(s){const T=tokens(s),out=[];let a=[],st=-1;for(;;){const k=T.one();if(!k)break;if(st<0)st=k.st;
  if(k.t!=='o'){a.push(k);continue}
  if(k.v==='BI'){const m=/\sID[\s]/g;m.lastIndex=k.st;const i=m.exec(s);if(i){const e=/[\s]EI(?=[\s]|$)/g;e.lastIndex=i.index+4;const j=e.exec(s);T.p=j?j.index+3:s.length}out.push({op:'BI',a:[],st,en:T.p});a=[];st=-1;continue}
  if(k.v==='true'||k.v==='false'||k.v==='null'){a.push(k);continue}
  out.push({op:k.v,a,st,en:T.p});a=[];st=-1}return out}

/* ---- 書体 ---- */
const u16=s=>{let o='';for(let i=0;i+1<s.length;i+=2)o+=String.fromCharCode(s.charCodeAt(i)<<8|s.charCodeAt(i+1));return o},code=s=>{let v=0;for(const c of s)v=v*256+c.charCodeAt(0);return v};
function toUni(src){const m=new Map(),T=tokens(src);let b=[];for(;;){const k=T.one();if(!k)break;
  if(k.t==='o'){if(k.v==='endbfchar')for(let i=0;i+1<b.length;i+=2)m.set(code(b[i].v),u16(b[i+1].v));
    else if(k.v==='endbfrange')for(let i=0;i+2<b.length;i+=3){const lo=code(b[i].v),hi=Math.min(code(b[i+1].v),lo+65535),d=b[i+2];for(let c=lo;c<=hi;c++){if(d.t==='a'){if(d.v[c-lo])m.set(c,u16(d.v[c-lo].v))}else{const u=u16(d.v);m.set(c,u.slice(0,-1)+String.fromCharCode(u.charCodeAt(u.length-1)+c-lo))}}}
    b=[]}else b.push(k)}return m}
const num=(d,k,v=0)=>{const x=d&&d.lookup(N(k));return x instanceof PDFNumber?x.asNumber():v},nm=(d,k)=>{const x=d&&d.lookup(N(k));return x instanceof PDFName?x.decodeText?x.decodeText():x.asString().slice(1):''};
const cp1252=typeof TextDecoder!=='undefined'?new TextDecoder('windows-1252'):null;
function font(d){const f={two:false,ok:true,w:new Map(),dw:0,uni:new Map(),name:'',serif:false,bold:false,vert:false},sub=nm(d,'Subtype');let base=nm(d,'BaseFont'),desc;
  const tu=d.lookup(N('ToUnicode'));if(tu instanceof PDFStream)try{f.uni=toUni(L1(sdata(tu)))}catch(e){}
  if(sub==='Type0'){f.two=true;f.dw=1000;const en=nm(d,'Encoding'),df=d.lookup(N('DescendantFonts')),c=df&&df.lookup(0);f.vert=/-V$/.test(en);if(!/^Identity/.test(en)||!c)f.ok=false;
    if(c){f.dw=num(c,'DW',1000);desc=c.lookup(N('FontDescriptor'));const W=c.lookup(N('W'));if(W instanceof PDFArray)for(let i=0;i<W.size();){const a=W.lookup(i).asNumber(),b=W.lookup(i+1);if(b instanceof PDFArray){for(let j=0;j<b.size();j++)f.w.set(a+j,b.lookup(j).asNumber());i+=2}else{const w=W.lookup(i+2).asNumber();for(let k=a;k<=Math.min(b.asNumber(),a+70000);k++)f.w.set(k,w);i+=3}}}}
  else{desc=d.lookup(N('FontDescriptor'));const W=d.lookup(N('Widths')),fc=num(d,'FirstChar'),t3=sub==='Type3';if(t3)f.ok=false;if(desc)f.dw=num(desc,'MissingWidth');if(W instanceof PDFArray)for(let i=0;i<W.size();i++){const x=W.lookup(i);if(x instanceof PDFNumber)f.w.set(fc+i,x.asNumber())}else f.ok=false;
    const e=d.lookup(N('Encoding')),en=e instanceof PDFName?e.asString().slice(1):e instanceof PDFDict?nm(e,'BaseEncoding'):'',diff=e instanceof PDFDict&&e.has(N('Differences'));
    if(!f.uni.size&&!diff&&(en==='WinAnsiEncoding'||en===''))for(const[c,w]of f.w)if(w>0&&c>31)f.uni.set(c,cp1252.decode(new Uint8Array([c])))}
  try{if(/[\x80-\xff]/.test(base))base=new TextDecoder('shift_jis').decode(bytes(base))}catch(e){}
  f.name=base.replace(/^[A-Z]{6}\+/,'');const fl=num(desc,'Flags');f.serif=/mincho|明朝|serif|times|century|roman|ming|song|garamond|cambria/i.test(f.name)&&!/sans|gothic/i.test(f.name)||(!/gothic|ゴシック|meiryo|メイリオ|sans|arial|calibri|helvet/i.test(f.name)&&!!(fl&2));f.bold=/bold|heavy|-W[6-9]|demi/i.test(f.name);
  f.rev=new Map();for(const[c,u]of f.uni)if(u&&!f.rev.has(u)&&(f.w.has(c)||f.two))f.rev.set(u,c);return f}
const wid=(f,c)=>(f.w.has(c)?f.w.get(c):f.dw)/1000;

/* ---- 1ページを読む ---- */
function read(page){const C=page.node.Contents(),ar=C instanceof PDFArray?C.asArray().map(r=>page.doc.context.lookup(r)):C?[C]:[],src=ar.filter(x=>x instanceof PDFStream).map(x=>L1(sdata(x))).join('\n');
  const O=ops(src),R=page.node.Resources(),FD=R&&R.lookup(N('Font')),XO=R&&R.lookup(N('XObject')),fonts={},gl=[],rules=[],hr=[];let forms=0;
  const F=k=>{if(!(k in fonts)){const d=FD instanceof PDFDict&&FD.lookup(N(k));fonts[k]=d instanceof PDFDict?font(d):null}return fonts[k]};
  let g={m:[1,0,0,1,0,0],f:null,fs:1,tc:0,tw:0,tz:1,tl:0,ts:0,tr:0,lw:1,col:'0 g',cs:'',sc:'0 G',scs:''},st=[],tm=[1,0,0,1,0,0],lm=tm,pt=null,path=[],poly=[];const grow=p=>{const q=poly[poly.length-1];if(q){q[0]=Math.min(q[0],p[4]);q[1]=Math.min(q[1],p[5]);q[2]=Math.max(q[2],p[4]);q[3]=Math.max(q[3],p[5])}};
  const raw=o=>src.slice(o.st,o.en).trim(),v=(o,i)=>o.a[i]?+o.a[i].v||0:0;
  const show=(oi,parts)=>{const f=g.f&&F(g.f);if(!f)return;parts.forEach((q,pi)=>{if(q.t==='f'){tm=mul([1,0,0,1,-q.v/1000*g.fs*g.tz,0],tm);return}if(q.t!=='s')return;const n=f.two?2:1;
    for(let i=0;i+n<=q.v.length;i+=n){const c=code(q.v.substr(i,n)),w=wid(f,c),M=mul([g.fs*g.tz,0,0,g.fs,0,g.ts],mul(tm,g.m)),adv=(w*g.fs+g.tc+(n===1&&c===32?g.tw:0))*g.tz,E=mul([1,0,0,1,adv,0],mul(tm,g.m));let u=f.uni.get(c);
      gl.push({u:u===undefined?'':u.replace(/\0/g,''),c,x:M[4],y:M[5],ex:E[4]+(M[4]-mul([1,0,0,1,0,g.ts],mul(tm,g.m))[4]),size:Math.hypot(M[2],M[3]),hs:Math.hypot(M[0],M[1])/(Math.hypot(M[2],M[3])||1),flat:Math.abs(M[1])<.01*Math.abs(M[0]||1)&&M[0]>0&&M[3]>0,f:g.f,w,oi,pi,gi:i/n,col:(g.cs+' '+g.col).trim(),tr:g.tr,sc:g.tr===2?(g.scs+' '+g.sc).trim():'',lw:g.lw*Math.hypot(g.m[0],g.m[1]),adv,ok:f.ok&&!f.vert&&!!u});
      tm=mul([1,0,0,1,adv,0],tm)}})};
  O.forEach((o,i)=>{const a=o.a;switch(o.op){
    case'q':st.push({...g});break;case'Q':if(st.length)g=st.pop();break;case'cm':g.m=mul(a.map(x=>x.v),g.m);break;
    case'BT':tm=lm=[1,0,0,1,0,0];break;case'Tf':g.f=a[0]&&a[0].v;g.fs=v(o,1);break;case'Tc':g.tc=v(o,0);break;case'Tw':g.tw=v(o,0);break;case'Tz':g.tz=v(o,0)/100;break;case'TL':g.tl=v(o,0);break;case'Ts':g.ts=v(o,0);break;case'Tr':g.tr=v(o,0);break;
    case'Td':tm=lm=mul([1,0,0,1,v(o,0),v(o,1)],lm);break;case'TD':g.tl=-v(o,1);tm=lm=mul([1,0,0,1,v(o,0),v(o,1)],lm);break;case'Tm':tm=lm=a.map(x=>x.v);break;case'T*':tm=lm=mul([1,0,0,1,0,-g.tl],lm);break;
    case'Tj':show(i,a);break;case'TJ':show(i,a[0]?a[0].v:[]);break;case"'":tm=lm=mul([1,0,0,1,0,-g.tl],lm);show(i,a);break;case'"':g.tw=v(o,0);g.tc=v(o,1);tm=lm=mul([1,0,0,1,0,-g.tl],lm);show(i,[a[2]]);break;
    case'w':g.lw=v(o,0);break;case'g':case'rg':case'k':g.col=raw(o);g.cs='';break;case'cs':g.cs=raw(o);g.col='';break;case'sc':case'scn':g.col=raw(o);break;case'G':case'RG':case'K':g.sc=raw(o);g.scs='';break;case'CS':g.scs=raw(o);g.sc='';break;case'SC':case'SCN':g.sc=raw(o);break;
    case'Do':{const x=XO instanceof PDFDict&&a[0]&&XO.lookup(N(a[0].v));if(x instanceof PDFStream&&nm(x.dict,'Subtype')==='Form')forms++;break}
    case're':{const p=mul([1,0,0,1,v(o,0),v(o,1)],g.m),w=v(o,2)*g.m[0],h=v(o,3)*g.m[3],x=Math.min(p[4],p[4]+w),y=Math.min(p[5],p[5]+h);path.push([x,y,x+Math.abs(w),y+Math.abs(h)]);break}
    case'm':{const p=mul([1,0,0,1,v(o,0),v(o,1)],g.m);pt=[p[4],p[5]];poly.push([p[4],p[5],p[4],p[5]]);break}
    case'c':case'v':case'y':{const n=o.a.length,p=mul([1,0,0,1,v(o,n-2),v(o,n-1)],g.m);grow(p);pt=[p[4],p[5]];break}
    case'l':{const p=mul([1,0,0,1,v(o,0),v(o,1)],g.m);if(pt&&(Math.abs(p[4]-pt[0])<.5||Math.abs(p[5]-pt[1])<.5)){const q=[Math.min(p[4],pt[0]),Math.min(p[5],pt[1]),Math.max(p[4],pt[0]),Math.max(p[5],pt[1])];q.ln=1;path.push(q)}grow(p);pt=[p[4],p[5]];break}
    case'n':path=[];poly=[];break;case'f':case'F':case'f*':case'S':case's':case'B':case'B*':case'b':case'b*':if(!/[SsBb]/.test(o.op)){path=path.filter(q=>!q.ln);for(const q of poly)if(q[2]-q[0]<3||q[3]-q[1]<3)path.push(q)}poly=[];for(const r of path){const wd=r[2]-r[0];if(wd>8){if(r[3]-r[1]<3)hr.push([(r[1]+r[3])/2,r[0],r[2]]);else if(/[SsBb]/.test(o.op))hr.push([r[1],r[0],r[2]],[r[3],r[0],r[2]])}if(r[3]-r[1]<4)continue;if(r[2]-r[0]<3)rules.push([(r[0]+r[2])/2,r[1],r[3]]);else if(/[SsBb]/.test(o.op))rules.push([r[0],r[1],r[3]],[r[2],r[1],r[3]])}path=[];break}});
  return{src,O,fonts,gl,rules,hr,forms}}

/* ---- 行と段落 ---- */
const HEAD=/^[　・●○■□◆◇★※◎①-⑳⑴-⒇ア-ン]?[　・●○■□◆◇★※◎①-⑳⑴-⒇]|^[（(]?[0-9０-９]{1,2}[）).．、]/;
function lines(gl){const V=gl.filter(g=>g.flat&&g.tr!==3&&g.size>1),rows=[];
  for(const g of [...V].sort((a,b)=>b.y-a.y||a.x-b.x)){let r=null;for(let i=rows.length-1;i>=0&&i>rows.length-6;i--)if(Math.abs(rows[i].y-g.y)<.22*Math.min(rows[i].size,g.size)+.3){r=rows[i];break}if(!r)rows.push(r={y:g.y,size:g.size,g:[]});r.g.push(g)}
  const out=[];for(const r of rows){r.g.sort((a,b)=>a.x-b.x);let cur=null;for(const g of r.g){if(cur&&cur.g.length&&g.u===cur.last.u&&Math.abs(g.x-cur.last.x)<.1*g.size&&g.c===cur.last.c){cur.dup=(cur.dup||[]);cur.dup.push(g);continue}
      const gap=cur?g.x-cur.r:0;if(!cur||gap>1.7*g.size||gap<-1.2*g.size||cutAt(r,cur.r,g.x))out.push(cur={y:r.y,g:[],l:g.x,r:g.ex,size:g.size});cur.g.push(g);cur.last=g;cur.r=Math.max(cur.r,g.ex);cur.size=Math.max(cur.size,g.size)}}
  return out;function cutAt(r,a,b){return lines.rules&&lines.rules.some(q=>q[0]>=a-1&&q[0]<=b+1&&q[1]<r.y+r.size*.3&&q[2]>r.y)}}
function paras(P){lines.rules=P.rules;const LN=lines(P.gl).filter(l=>l.g.some(g=>g.u.trim())).map(l=>{l.r=Math.max(...l.g.filter(g=>g.u.trim()).map(g=>g.ex));l.t=l.g.map(g=>g.u).join('');return l});
  LN.sort((a,b)=>b.y-a.y||a.l-b.l);const used=new Set(),blocks=[];
  for(const a of LN){if(used.has(a))continue;used.add(a);const b=[a];let last=a,lead=0;for(;;){let n=null;for(const c of LN){if(used.has(c)||c.y>=last.y)continue;const dy=last.y-c.y;if(dy>2.6*last.size)break;if(dy<.85*last.size||Math.abs(c.size-last.size)>.12*last.size)continue;if(Math.min(c.r,last.r)-Math.max(c.l,last.l)<Math.min(c.r-c.l,last.r-last.l)*.6)continue;if(lead&&Math.abs(dy-lead)>.15*lead)continue;n=c;break}
      if(!n||P.hr.some(q=>q[0]>n.y+n.size*.5&&q[0]<last.y+.5&&q[1]<=n.l+2&&q[2]>=n.l+n.size))break;lead=lead||last.y-n.y;used.add(n);b.push(n);last=n}blocks.push(b)}
  const pr=Math.max(0,...LN.map(l=>l.r)),out=[];
  for(const b of blocks){const R=Math.max(...b.map(l=>l.r));let cur=null;b.forEach((l,i)=>{const p=b[i-1],full=p&&p.r>R-1.9*p.size,ind=cur&&l.l>Math.min(...cur.ln.slice(-1).map(x=>x.l))+.8*l.size&&cur.ln.length>1;
      if(!cur||!full||HEAD.test(l.t)||ind){cur={ln:[]};out.push(cur)}cur.ln.push(l)});for(const p of out)if(p.R===undefined)p.R=R}
  for(const p of out){const y=p.ln[0].y,s=p.ln[0].size;p.l=Math.min(...p.ln.map(l=>l.l));p.r=Math.max(...p.ln.map(l=>l.r));p.size=s;p.top=y+s*.95;p.bot=p.ln[p.ln.length-1].y-s*.28;p.text=p.ln.map(l=>l.t).join('');p.ok=p.ln.every(l=>l.g.every(g=>g.ok||!g.u.trim()&&g.u!==''));
    let lim=p.ln.length>1?Math.max(p.r,p.R):Math.max(p.R,pr);for(const l of LN)if(!p.ln.includes(l)&&Math.abs(l.y-y)<s*.6&&l.l>p.r)lim=Math.min(lim,l.l-s*.4);for(const q of P.rules)if(q[0]>p.r-1&&q[1]<y+s*.3&&q[2]>y)lim=Math.min(lim,q[0]-s*.25);p.lim=Math.max(lim,p.r);
    p.lead=p.ln.length>1?(p.ln[0].y-p.ln[p.ln.length-1].y)/(p.ln.length-1):s*1.6}
  return out}

/* ---- 打ち直し ---- */
const NOTOP=' 、。，．,.）)」』】〉》］]｝}・：；:;！？!?ーぁぃぅぇぉっゃゅょァィゥェォッャュョ々％%',NOEND='（(「『【〈《［[｛{';
const hex=(c,n)=>c.toString(16).padStart(n*2,'0');
function removeGlyphs(P,set){const by=new Map();for(const g of set){if(!by.has(g.oi))by.set(g.oi,new Set());by.get(g.oi).add(g.pi+':'+g.gi)}
  const ref=new Map();for(const g of P.gl)ref.set(g.oi+':'+g.pi+':'+g.gi,g);const rep=[];
  P.O.forEach((o,i)=>{if(o.op==='BDC'&&o.a[1]&&o.a[1].t==='d'){const d=o.a[1].v,k=d.findIndex((x,j)=>j%2===0&&x.t==='n'&&x.v==='ActualText');if(k>=0&&by.size){const a=d[k].st,e=d[k+2]?d[k+2].st:o.a[1].en-2;rep.push([a,e,' '])}return}
    if(!by.has(i))return;const S=by.get(i),q=o.op==='TJ'?o.a[0].v:o.op==='"'?[o.a[2]]:o.a,f=P.fonts;let out='';
    q.forEach((x,pi)=>{if(x.t==='f'){out+=x.v+' ';return}if(x.t!=='s')return;let run='',n=1;for(let gi=0;;gi++){const g=ref.get(i+':'+pi+':'+gi);if(!g)break;n=f[g.f].two?2:1;if(S.has(pi+':'+gi)){if(run)out+='<'+run+'>';run='';const G0=g.fs0;out+=(-(g.adv/g.k)*1000).toFixed(3)+' '}else run+=hex(g.c,n)}if(run)out+='<'+run+'>'});
    let pre='';if(o.op==="'")pre='T* ';if(o.op==='"')pre=o.a[0].v+' Tw '+o.a[1].v+' Tc T* ';rep.push([o.st,o.en,pre+'['+out+'] TJ'])});
  let s=P.src;for(const[a,e,t]of rep.sort((x,y)=>y[0]-x[0]))s=s.slice(0,a)+t+s.slice(e);return s}

/* p:段落 text:新しい文章 getFont(serif,bold)->PDFFont */
async function edit(doc,page,P,p,text,o,getFont){
  const old=[],brk=[];p.ln.forEach((l,li)=>{l.g.forEach((g,i)=>{const nx=l.g[i+1];for(const ch of g.u?[...g.u]:[''])old.push({ch,g,li,adv:(nx?nx.x-g.x:g.ex-g.x)/([...g.u].length||1),x:g.x})});brk.push(old.length)});
  const nw=[...text.replace(/\r/g,'')];let a=0,z=0;while(a<old.length&&a<nw.length&&old[a].ch===nw[a])a++;while(z<old.length-a&&z<nw.length-a&&old[old.length-1-z].ch===nw[nw.length-1-z])z++;
  const force=o.size||o.font;if(a===old.length&&a===nw.length&&!force)return{same:true};
  while(a>0&&a<old.length&&old[a-1].g===old[a].g)a--; // 合字の途中では分けない
  const cnt={};for(const c of old)cnt[c.g.f]=(cnt[c.g.f]||0)+1;const order=Object.keys(cnt).sort((x,y)=>cnt[y]-cnt[x]);const miss=new Set();
  const mid=old.slice(a,old.length-z),ins=nw.slice(a,nw.length-z),kp=new Array(ins.length).fill(-1),sty=new Array(ins.length).fill(-1),m0=mid.length,n0=ins.length;
  if(m0&&n0&&m0*n0<4e6){const W=n0+1,D=new Uint16Array((m0+1)*W);for(let x=m0-1;x>=0;x--)for(let y=n0-1;y>=0;y--)D[x*W+y]=mid[x].ch===ins[y]?D[(x+1)*W+y+1]+1:Math.max(D[(x+1)*W+y],D[x*W+y+1]);let x=0,y=0,d0=-1;while(y<n0){if(x<m0&&mid[x].ch===ins[y]){kp[y++]=x++;d0=-1}else if(x<m0&&D[(x+1)*W+y]>=D[x*W+y+1]){if(d0<0)d0=x;x++}else{sty[y++]=d0>=0?d0:x-1}}
    }else for(let y=0;y<n0;y++)sty[y]=m0?0:-1;
  const oldAt=i=>i<a?i:i>=nw.length-z?old.length-(nw.length-i):kp[i-a]>=0?a+kp[i-a]:-1;
  const ch=[];for(let i=0;i<nw.length;i++){const oi=oldAt(i);if(oi>=0&&!force){ch.push({...old[oi]});continue}
    const st=(oi>=0?old[oi]:old[Math.max(0,Math.min(old.length-1,a+sty[i-a]))]).g,c=nw[i],size=o.size||st.size,k=size/st.size;
    if(c==='\n'){ch.push({ch:c,nl:true});continue}
    let fk=null;if(!o.font)for(const q of [st.f,...order])if(P.fonts[q]&&P.fonts[q].ok&&P.fonts[q].rev.has(c)&&P.fonts[q].bold===P.fonts[st.f].bold){fk=q;break}
    if(fk){const cd=P.fonts[fk].rev.get(c);ch.push({ch:c,neu:true,f:fk,cd,size,hs:st.hs,adv:wid(P.fonts[fk],cd)*size*st.hs+(old.length>1&&!force?Math.max(-.12,Math.min(.12,spc(p,st)))*size:0),st})}
    else{const fo=P.fonts[st.f],sf=o.font?o.font==='mincho':fo&&fo.serif,bd=!!(fo&&fo.bold);const F=await getFont(sf,bd);let w;try{w=F.widthOfTextAtSize(c,1)}catch(e){w=1}if(c.trim())miss.add(c);ch.push({ch:c,neu:true,F,bd,size,hs:st.hs,adv:w*size*st.hs,st})}}
  // 変わった行だけ組み直す
  let L0=0;while(L0<brk.length-1&&brk[L0]<=a)L0++;if(L0>0&&a===brk[L0-1])L0--;if(force)L0=0;const from=L0?brk[L0-1]:0,lim=o.one?1e9:p.lim+(p.ln.length===1?0:p.size*.12);
  const lns=[];let i=from,li=L0,keep=-1;
  while(i<ch.length){const nl0=li<p.ln.length?p.ln[li].l:p.ln[p.ln.length>1?1:0].l,cur=[];let x=nl0,j=i;
    for(;j<ch.length;j++){const c=ch[j];if(c.nl){j++;cur.nl=true;break}if(x+c.adv*(NOTOP.includes(c.ch)?0:.92)>lim&&cur.length){let b=j;const asc=q=>q&&/[!-~]/.test(q.ch);if(asc(ch[b])&&asc(ch[b-1])){let q=b;while(q>i&&asc(ch[q-1]))q--;if(q>i)b=q}while(b>i+1&&(NOTOP.includes(ch[b].ch)&&b===j&&!asc(ch[b])||NOEND.includes(ch[b-1].ch)))b--;cur.length=b-i;j=b;break}cur.push(c);x+=c.adv}
    let xx=nl0;for(const c of cur){c.nx=xx;xx+=c.adv}cur.x1=cur.length?xx-(0):nl0;lns.push({c:cur,y:li<p.ln.length?p.ln[li].y:p.ln[p.ln.length-1].y-p.lead*(li-p.ln.length+1)});i=j;li++;
    // 元の行の切れ目に戻ったら、あとの行はそのまま
    const back=nw.length-i;if(!force&&back<=z&&back>0){const oi=old.length-back;const q=brk.indexOf(oi);if(q>=0&&q+1===li){keep=q+1;break}}if(back===0)break}
  const lastLn=keep<0?p.ln.length:keep;let one=1;if(o.one&&lns.length){const w=lns[0].c.x1-p.ln[L0].l,m=p.lim-p.ln[L0].l;if(w>m){one=Math.max(.5,m/w);for(const c of lns[0].c){c.nx=p.ln[L0].l+(c.nx-p.ln[L0].l)*one}}}
  const rm=new Set();for(let k=L0;k<lastLn;k++){for(const g of p.ln[k].g)rm.add(g);for(const g of p.ln[k].dup||[])rm.add(g)}
  // 命令の並びを作る
  const res=page.node.normalizedEntries?page.node.normalizedEntries():null;const keys=new Map();const key=F=>{if(!keys.has(F))keys.set(F,page.node.newFontDictionary('EdF',F.ref).asString().slice(1));return keys.get(F)};
  let out='';for(const l of lns)for(const c of l.c){if(!c.ch)continue;const s=c.neu?c.st:c.g,f=c.neu?(c.F?key(c.F):c.f):s.f,sz=c.neu?c.size:s.size,h=(c.neu?c.hs:s.hs)*one;let hx;if(c.neu&&c.F){try{hx=c.F.encodeText(c.ch).toString()}catch(e){continue}}else{const cd=c.neu?c.cd:s.c;hx='<'+hex(cd,P.fonts[f].two?2:1)+'>'}if(!c.neu&&c.g===out.g)continue;
    const nk=PDFName.of(f).toString();const bs=c.neu&&c.F&&c.bd&&s.tr===0;out+=`${s.col}\n`+(bs?`${s.col.replace(/\b(g|rg|k|cs|sc|scn)(?=\s|$)/g,m=>m.toUpperCase())}\n${(sz*.03).toFixed(4)} w 2 Tr\n`:s.tr===2?`${s.sc}\n${s.lw.toFixed(4)} w 2 Tr\n`:`${s.tr} Tr\n`)+`${nk} 1 Tf ${(sz*h).toFixed(4)} 0 0 ${sz.toFixed(4)} ${c.nx.toFixed(3)} ${l.y.toFixed(3)} Tm ${hx} Tj\n`}
  const body=removeGlyphs(P,rm),ctx=doc.context,all='q\n'+body+'\nQ\nq\n/EdP BMC\nBT\n0 Tc 0 Tw 100 Tz 0 Ts\n'+out+'ET\nEMC\nQ\n';
  page.node.set(N('Contents'),ctx.register(ctx.flateStream(bytes(all))));
  const botY=lns.length?lns[lns.length-1].y:p.bot,ext=keep<0&&lns.length+L0>p.ln.length;let hit=false;if(ext){for(const g of P.gl)if(!rm.has(g)&&g.u.trim()&&g.y<p.bot&&g.y>botY-p.size*.6&&g.ex>p.l&&g.x<p.lim)hit=true}
  return{miss:[...miss],removed:rm.size,hit,squeeze:one,low:botY}}
function spc(p,st){const l=p.ln.find(l=>l.g.includes(st));if(!l)return 0;const i=l.g.indexOf(st),n=l.g[i+1];if(!n)return 0;return(n.x-st.x)/st.size-st.w*st.hs}
/* TJの送り量の単位（文字サイズ×横倍率）を各文字に持たせる */
const read0=read;function read2(page){const P=read0(page);let fs=1,tz=1,st=[];const at=[];P.O.forEach((o,i)=>{if(o.op==='q')st.push([fs,tz]);else if(o.op==='Q'){const s=st.pop();if(s)[fs,tz]=s}else if(o.op==='Tf')fs=+o.a[1]?.v||1;else if(o.op==='Tz')tz=(+o.a[0]?.v||100)/100;at[i]=fs*tz});for(const g of P.gl)g.k=at[g.oi]||1;return P}
G.PdfText={read:read2,paras,edit,strip(page,P){const s=removeGlyphs(P,new Set(P.gl.filter(g=>g.flat&&g.ok&&g.tr!==3))),x=page.doc.context;page.node.set(N('Contents'),x.register(x.flateStream(bytes(s))))},depth(page){let d=0,m=0;const C=page.node.Contents(),ar=C instanceof PDFArray?C.asArray().map(r=>page.doc.context.lookup(r)):C?[C]:[];for(const o of ops(ar.filter(x=>x instanceof PDFStream).map(x=>L1(sdata(x))).join('\n'))){if(o.op==='q')d++;else if(o.op==='Q')d=Math.max(0,d-1)}return d}};
})(typeof window!=='undefined'?window:globalThis);
