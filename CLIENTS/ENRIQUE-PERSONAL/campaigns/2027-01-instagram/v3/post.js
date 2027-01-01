// node post.js [render.png] -> loan-limit.png
const fs=require('fs');const {chromium}=require('playwright');const img=fs.readFileSync(process.argv[2]||'house.png').toString('base64');
const h=`<meta charset=utf-8><style>*{margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#F5F5F7;color:#1D1D1F;text-align:center;font-family:'Inter Display'}
div,img{position:absolute;left:0;width:1080px}</style>
<img src="data:image/png;base64,${img}" style="top:336px;-webkit-mask-image:linear-gradient(transparent 4%,#000 20%,#000 84%,transparent 99%)">
<div style="top:112px;font-weight:600;font-size:176px;line-height:1;letter-spacing:-.05em">$855,400</div>
<div style="top:312px;font-weight:500;font-size:44px;line-height:1.25;letter-spacing:-.018em">The new conforming loan limit for 2027.</div>
<div style="bottom:64px;font:400 20px/1.5 Inter;color:#6E6E73">Enrique Alvarez. Realtor, Luxe. Loan Officer, NMLS #1884120.<br>SentriPoint Lending Solutions, Inc., NMLS #2244462. Equal Housing Opportunity.<br>One-unit homes in most U.S. counties.</div>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'loan-limit.png'});await b.close()})()
