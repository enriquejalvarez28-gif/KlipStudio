// node build.js -> ../png (2160x2700)
const {chromium}=require('playwright'),path=require('path');
const A='#FF5A4A';
const css=`*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0B0B0C;color:#fff;font-family:'Inter Display';-webkit-font-smoothing:antialiased}
.a{position:absolute;left:84px;right:84px}.n{top:84px;font-size:30px;font-weight:600;letter-spacing:-.2px}
.l{bottom:76px;font:400 21px/1.5 Inter;color:#8E8E93}
.h{font-weight:600;letter-spacing:-.045em;line-height:1}.s{font-size:42px;line-height:1.35;font-weight:400;color:#B4B4B9;letter-spacing:-.01em}em{font-style:normal;color:${A}}`;
const wrap=h=>`<div class="a n">Enrique Alvarez</div>${h}<div class="a l">Realtor, Luxe. Loan Officer, NMLS #1884120.<br>SentriPoint Lending Solutions, Inc., NMLS #2244462. Equal Housing Opportunity.</div>`;
const P={
'1_loan-limit':`<div class="a s" style="top:452px;color:#fff">2027 conforming loan limit</div><div class="a h" style="top:530px;font-size:222px;left:74px;right:0;letter-spacing:-.055em">$855,400</div><div class="a s" style="top:802px"><em>+$22,650</em> from 2026</div>`,
'2_before-you-close':`<div class="a h" style="top:392px;font-size:148px">Don’t buy furniture on credit <em>before you close.</em></div>`,
'3_conforming-or-jumbo':`<div class="a" style="top:330px"><div class="s">Up to $855,400</div><div class="h" style="font-size:150px;margin-top:18px">Conforming</div></div><div class="a" style="top:664px;height:4px;background:${A}"></div><div class="a" style="top:726px"><div class="s">Above $855,400</div><div class="h" style="font-size:150px;margin-top:18px">Jumbo</div></div>`,
'4_loan-types':`<div class="a s" style="top:250px;color:#fff">Which loan fits you?</div><div class="a" style="top:346px">${['Conventional','FHA','VA','Jumbo'].map(t=>`<div class="h" style="font-size:118px;height:184px;display:flex;align-items:center;border-top:2px solid #2C2C2F">${t}</div>`).join('')}</div>`,
'5_intro':`<div class="a h" style="top:410px;font-size:172px">Realtor.<br>Loan officer.</div><div class="a s" style="top:804px">South Florida<br>English / Español</div>`};
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
for(const k in P){await p.setContent(`<meta charset=utf-8><style>${css}</style>${wrap(P[k])}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:path.join(__dirname,'../png',k+'.png')})}await b.close()})();
