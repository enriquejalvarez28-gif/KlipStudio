// node post.js -> intro-2027.png. photo.png = unretouched frame from Enrique's own mortgage video (12.45s)
const fs=require('fs');const {chromium}=require('playwright');const b64=f=>fs.readFileSync(__dirname+'/'+f).toString('base64');
const h=`<meta charset=utf-8><style>@font-face{font-family:S;src:url(data:font/woff2;base64,${b64('font.woff2')});font-weight:400 900}
*{margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0b0b0b;color:#fff;font-family:S}
.p{position:absolute;left:0;top:-230px;width:1080px;filter:grayscale(1) contrast(1.06) brightness(.97)}
.g{position:absolute;inset:0;background:linear-gradient(rgba(11,11,11,0) 54%,rgba(11,11,11,.55) 62%,#0b0b0b 69.5%)}
.t{position:absolute;left:64px;right:64px}</style>
<img class=p src="data:image/png;base64,${b64('photo.png')}"><div class=g></div>
<div class=t style="top:868px;font-size:36px;font-weight:500">Happy 2027. I’m Enrique.</div>
<div class=t style="top:928px;font-size:136px;line-height:.96;font-weight:700;letter-spacing:-.045em">The house.<br>The loan.</div>
<div class=t style="bottom:52px;font-size:20px;line-height:1.45;color:#b4b4b4">Enrique Alvarez. Realtor, Luxe. Loan Officer, NMLS #1884120.<br>SentriPoint Lending Solutions, Inc., NMLS #2244462. Equal Housing Opportunity.</div>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:__dirname+'/intro-2027.png'});await b.close()})()
