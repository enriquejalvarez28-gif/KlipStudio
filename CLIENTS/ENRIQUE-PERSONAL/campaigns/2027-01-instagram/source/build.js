// node build.js  -> renders every design to ../png (2160x2700 JPEG)
const fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const font=(n,f,w='400')=>`@font-face{font-family:'${n}';src:url(data:font/woff2;base64,${fs.readFileSync(path.join(__dirname,'fonts',f)).toString('base64')});font-weight:${w}}`;
const fonts=[font('Reenie','reenie.woff2'),font('Schib','schibsted.woff2','400 900'),font('Shrik','shrikhand.woff2'),font('Barlow','barlow500.woff2','500'),font('Barlow','barlow700.woff2','700'),font('SpaceM','spacemono400.woff2','400'),font('SpaceM','spacemono700.woff2','700'),font('Archivo','archivo.woff2','100 900'),font('Shoulders','shoulders.woff2','900'),font('PublicS','publicsans.woff2','100 900')].join('');
const base=`*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:Schib}
.a{position:absolute}.foot{position:absolute;left:72px;right:72px;bottom:44px;white-space:nowrap;display:flex;justify-content:space-between;align-items:center;font:600 23px/1.4 Schib}.foot svg{width:54px;height:54px;flex:none}svg{display:block}p{text-wrap:pretty}h1{text-wrap:balance}`;
const eho=c=>`<svg viewBox="0 0 54 54" fill="none" stroke="${c}" stroke-width="5"><path d="M4 25 27 6l23 19M9 23v26h36V23"/><path d="M18 31h18M18 40h18"/></svg>`;
const foot=(c)=>`<div class="foot" style="color:${c}"><div><b style="font-weight:800">Enrique Alvarez</b> &nbsp;Realtor, Luxe &nbsp;|&nbsp; Loan Officer, NMLS #1884120<br>SentriPoint Lending Solutions, Inc. &nbsp;|&nbsp; NMLS #2244462</div><div style="display:flex;gap:14px;align-items:center;text-align:right">Equal Housing<br>Opportunity ${eho(c)}</div></div>`;
const grain=(o,id='g')=>`<svg class="a" style="inset:0;mix-blend-mode:multiply;opacity:${o};pointer-events:none" width="1080" height="1350"><filter id="${id}"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1.4 -.45"/></filter><rect width="1080" height="1350" filter="url(#${id})"/></svg>`;
const P={};

/* ---------- 1. DOOR FRAME GROWTH CHART ---------- */
const Y='#F6C22E',INK='#17181A',RED='#D5271D',PEN='#4a4b50';
const rough=`<filter id="r" x="-5%" y="-30%" width="110%" height="160%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter>`;
const jamb=(x,w)=>`<div class="a" style="left:${x}px;width:${w}px;top:0;bottom:0;background:linear-gradient(90deg,#d9d6cd 0,#fffefa 2.5%,#f4f1e9 5%,#cfcbc0 6%,#faf8f2 7.5%,#f6f3eb 92%,#d4d0c5 93.5%,#fffefa 95%,#e6e2d8 100%);box-shadow:-14px 0 26px -6px rgba(90,55,0,.42)"></div>`;
const baseb=`<div class="a" style="left:0;right:0;bottom:0;height:164px;background:linear-gradient(#cbc7bb 0,#fffefa 5px,#f7f4ec 16px,#d2cec2 19px,#f9f7f0 24px,#f1eee5);box-shadow:0 -8px 20px -6px rgba(90,55,0,.3)"></div>`;
const wall=`background:radial-gradient(900px 1100px at 20% 20%,#FBD047,${Y} 55%,#E5AC18)`;
const mark=(x,w,y,yr,amt,c,s=1)=>`<svg class="a" style="left:0;top:0" width="1080" height="1350">${rough}<g filter="url(#r)" fill="${c}" stroke="none" font-family="Reenie"><path d="M${x} ${y} L${x+w} ${y-3}" stroke="${c}" stroke-width="${s>1?9:5}" stroke-linecap="round"/><text x="${x+6}" y="${y-16}" font-size="${62*s}">${yr}</text><text x="${x+w-4}" y="${y-16}" font-size="${84*s}" text-anchor="end">${amt}</text></g></svg>`;
const doorway=`<div class="a" style="left:1000px;right:0;top:0;bottom:0;background:linear-gradient(90deg,#122a33,#2d5866)"></div>`;
P['1a_door-frame_cover']=`<body style="${wall}">${doorway}${jamb(540,470)}${baseb}
<h1 class="a" style="left:68px;top:150px;width:480px;font:900 132px/.9 Schib;letter-spacing:-6px;color:${INK}">Look<br>who<br>grew.</h1>
<p class="a" style="left:74px;top:566px;width:400px;font:600 42px/1.22 Schib;color:${INK};letter-spacing:-.8px">The conforming loan limit just got its 2027 mark on the door frame.</p>
<p class="a" style="left:74px;top:1062px;width:410px;font:600 29px/1.3 Schib;color:${INK}">What it means if you're buying in South Florida&nbsp;→</p>
${mark(592,368,1086,'2024','$766,550',PEN)}${mark(592,368,802,'2025','$806,500',PEN)}${mark(592,368,615,'2026','$832,750',PEN)}${mark(592,368,420,'2027','$855,400',RED,1.001)}
${grain(.1)}${foot(INK)}</body>`;
const head=(t,y=110,s=92,w=930)=>`<h1 class="a" style="left:72px;top:${y}px;width:${w}px;font:900 ${s}px/.95 Schib;letter-spacing:-3.6px;color:${INK}">${t}</h1>`;
P['1b_door-frame_what-changed']=`<body style="background:#f8f5ed">${jamb(-50,1180)}
${head('One year of growth: $22,650',120,98,900)}
${mark(150,640,1010,'2026','$832,750',PEN,1.55)}${mark(150,640,620,'2027','$855,400',RED,1.75)}
<svg class="a" style="left:0;top:0" width="1080" height="1350"><g filter="url(#r)" stroke="${RED}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M850 1000V632M822 668l28-38 28 38M822 964l28 38 28-38"/></g></svg>
<p class="a" style="left:150px;top:1066px;width:720px;font:600 34px/1.3 Schib;color:${INK}">That's for a one-unit home in most counties, including Miami-Dade, Broward and Palm Beach.</p>
${grain(.07)}${foot(INK)}</body>`;
P['1c_door-frame_the-line']=`<body style="${wall}">
<div class="a" style="left:0;right:0;top:0;height:610px;background:#F8F5ED"></div>
<div class="a" style="left:72px;top:120px;width:900px;color:${INK}"><h1 style="font:900 104px/.95 Schib;letter-spacing:-4px">Above the line: jumbo</h1><p style="font:500 42px/1.3 Schib;margin-top:30px;letter-spacing:-.5px">Each lender sets its own rules. Expect a closer look at credit, savings and down payment.</p></div>
<svg class="a" style="left:0;top:0" width="1080" height="1350">${rough}<g filter="url(#r)"><path d="M-10 612L1090 606" stroke="${RED}" stroke-width="12"/><text x="1008" y="584" text-anchor="end" font-family="Reenie" font-size="112" fill="${RED}">$855,400</text></g></svg>
<div class="a" style="left:72px;top:690px;width:900px;color:${INK}"><h1 style="font:900 104px/.95 Schib;letter-spacing:-4px">Below it: conforming</h1><p style="font:500 42px/1.3 Schib;margin-top:30px;letter-spacing:-.5px">Your loan can fit Fannie Mae and Freddie Mac rules, as long as you and the property qualify too.</p></div>
${grain(.08)}${foot(INK)}</body>`;
P['1d_door-frame_what-it-isnt']=`<body style="background:#17343E">
<div class="a" style="inset:0;background:radial-gradient(800px 900px at 85% 15%,#2f6070,transparent)"></div>
<h1 class="a" style="left:72px;top:120px;width:920px;font:900 92px/.97 Schib;letter-spacing:-4px;color:#F8F5ED">The limit grew.<br>Your approval didn't.</h1>
<div class="a" style="left:72px;top:490px;width:900px;color:#F8F5ED;font:500 40px/1.32 Schib;letter-spacing:-.5px"><p>Your income, debts, credit and savings still decide how much you can borrow.</p><p style="margin-top:38px">And the limit applies to the <b style="color:${Y};font-weight:800">loan</b>, not the price of the house.</p></div><svg class="a" style="left:0;top:0" width="1080" height="1350">${rough}<defs><clipPath id="h"><path d="M120 930L330 770 540 930V1180H120Z"/></clipPath></defs><g clip-path="url(#h)"><rect x="100" y="760" width="460" height="430" fill="#F8F5ED"/><rect x="100" y="960" width="460" height="230" fill="${Y}"/></g><rect x="290" y="1070" width="80" height="110" fill="#17343E"/><g filter="url(#r)"><path d="M72 930H1010" stroke="${RED}" stroke-width="9"/><text x="1006" y="912" text-anchor="end" font-family="Reenie" font-size="92" fill="#F8F5ED">limit</text></g><g font-family="Schib" font-size="31" font-weight="600" fill="#F8F5ED"><text x="590" y="850">Down payment</text><text x="590" y="1010" fill="${Y}">Loan, under the line</text><text x="590" y="1056" font-weight="500">Can still be conforming, even</text><text x="590" y="1100" font-weight="500">if the house costs more.</text></g></svg>
${foot('#F8F5ED')}</body>`;
P['1e_door-frame_cta']=`<body style="${wall}">${doorway}${jamb(700,310)}${baseb}
<h1 class="a" style="left:68px;top:140px;width:620px;font:900 112px/.93 Schib;letter-spacing:-5px;color:${INK}">Buying close to the line?</h1>
<p class="a" style="left:74px;top:590px;width:560px;font:600 42px/1.26 Schib;color:${INK};letter-spacing:-.6px">Send me <b style="font-weight:900">LIMIT</b> and we'll see which side your loan lands on.</p>
<p class="a" style="left:74px;top:806px;width:560px;font:500 36px/1.3 Schib;color:${INK}">También en español: escríbeme <b style="font-weight:900">LÍMITE</b>.</p>
<p class="a" style="left:74px;top:1040px;width:580px;font:500 24px/1.35 Schib;color:${INK}">Source: FHFA, 2027 conforming loan limits, one-unit properties. Educational only. Not a loan offer or a commitment to lend.</p>
${mark(742,222,400,'','you?',PEN)}${mark(742,222,600,'','$855,400',RED,.88)}${mark(742,222,800,'','or you?',PEN)}
${grain(.1)}${foot(INK)}</body>`;

/* ---------- 2. VENTANITA MENU ---------- */
const cr='#FFF3DC',tom='#C7291E';
const rows=[['Cafecito','Conventional','The classic. Steady income, established credit.'],['Cortadito','FHA','A little softer. More forgiving on credit.'],['Café con leche','VA','For eligible veterans and service members.'],['Colada','Co-borrowers','Made to share. Two or more people on the loan.'],['Sin azúcar','Bank statement','Self-employed. Deposits instead of W-2s.'],['Doble','DSCR','For investors. The rent helps it qualify.']];
const awn=Array.from({length:10},(_,i)=>`<path d="M${i*108} 0h108v150a54 54 0 0 1-108 0z" fill="${i%2?cr:'#0E6F6C'}"/>`).join('');
P['2_ventanita_loan-menu']=`<body style="background:#F3A99A">
<div class="a" style="left:48px;right:48px;top:120px;bottom:150px;background:${tom};border:12px solid ${cr};border-radius:20px;box-shadow:0 20px 40px rgba(90,20,10,.35)"></div>
<svg class="a" style="left:0;top:0;filter:drop-shadow(0 14px 12px rgba(70,10,5,.4))" width="1080" height="215">${awn}<rect width="1080" height="26" fill="#0a5553"/></svg>
<h1 class="a" style="left:104px;top:246px;font:400 112px/1 Shrik;color:${cr}">¿Qué te sirvo?</h1>
<p class="a" style="left:108px;top:360px;font:500 41px/1.2 Barlow;color:${cr}">Every buyer takes their loan a little differently.</p>
<div class="a" style="left:108px;right:104px;top:432px;color:${cr}">${rows.map(r=>`<div style="height:112px;border-top:3px solid rgba(255,243,220,.38);padding-top:9px"><div style="display:flex;justify-content:space-between;align-items:baseline"><span style="font:400 42px/1.1 Shrik">${r[0]}</span><span style="font:700 44px/1.1 Barlow;color:#FFD36B">${r[1]}</span></div><div style="font:500 31px/1.1 Barlow;margin-top:2px">${r[2]}</div></div>`).join('')}</div>
<p class="a" style="left:108px;top:1120px;font:700 36px/1.2 Barlow;color:#FFD36B">Tell me how you take yours. Dime cómo lo tomas.</p>
<svg class="a" style="left:806px;top:1036px" width="230" height="170" viewBox="0 0 230 170"><ellipse cx="110" cy="146" rx="104" ry="17" fill="#e2cfae"/><ellipse cx="110" cy="140" rx="104" ry="17" fill="${cr}"/><path d="M170 62c48-10 48 52-8 46" fill="none" stroke="${cr}" stroke-width="13"/><path d="M42 44h136c0 54-18 94-68 94s-68-40-68-94z" fill="#fffaf0"/><path d="M42 44h30c0 54 10 84 38 94-50 0-68-40-68-94z" fill="#ecdcc0"/><ellipse cx="110" cy="44" rx="68" ry="15" fill="#fffaf0"/><ellipse cx="110" cy="46" rx="59" ry="11" fill="#3a1a0c"/><ellipse cx="104" cy="46" rx="44" ry="7" fill="#c98a4b"/></svg>
${grain(.09)}${foot('#3A100B')}</body>`;

/* ---------- 3. RECEIPT ---------- */
const zig=(w,h,n)=>{let p='0% 0%,100% 0%,100% calc(100% - 20px)';for(let i=n*2-1;i>=0;i--)p+=`,${(i/(n*2)*100).toFixed(2)}% ${i%2?'100%':'calc(100% - 20px)'}`;return p};
const li=(a,b)=>`<div style="display:flex;justify-content:space-between"><span>${a}</span><span>${b}</span></div>`;
let bars='';{let x=0,s=7;while(x<560){s=(s*73+11)%101;const w=3+s%8;bars+=`<rect x="${x}" width="${w}" height="74"/>`;x+=w+4+s%6}}
P['3_receipt_before-you-close']=`<body style="background:#FF5A1F">
<h1 class="a" style="left:66px;top:84px;width:960px;font:900 124px/.9 Archivo;letter-spacing:-6px;color:#1b0d06">The sofa that cost a house</h1>
<div class="a" style="left:196px;top:366px;width:700px;height:812px;transform:rotate(-3deg);filter:drop-shadow(0 26px 24px rgba(80,15,0,.45))"><div style="height:100%;background:linear-gradient(97deg,#fff 0,#f4f1ea 30%,#fffefb 52%,#efebe2 78%,#fbf9f4);clip-path:polygon(${zig(700,812,26)});padding:42px 50px;font:400 30px/1.56 SpaceM;letter-spacing:-.8px;color:#1f1d1b">
<div style="text-align:center;font-weight:700;font-size:35px">FURNITURE STORE</div><div style="text-align:center;font-size:26px">10 days before closing</div>
<div style="border-top:3px dashed #888;margin:16px 0"></div>
${li('1 sectional sofa','2,400.00')}${li('1 new store card','ADDED')}${li('1 hard credit pull','ADDED')}${li('1 new monthly bill','ADDED')}${li('1 call from lender','ADDED')}
<div style="border-top:3px dashed #888;margin:16px 0"></div>
<div style="font-weight:700;font-size:42px;line-height:1.3">${li('TOTAL','1 CLOSING')}</div>
<div style="text-align:center;margin-top:20px;font-size:27px;line-height:1.4">Buy the sofa after you have the keys.<br>Compra el sofá con las llaves en mano.</div>
<svg width="560" height="74" style="margin:22px auto 0" fill="#1f1d1b">${bars}</svg></div></div>
${grain(.1)}${foot('#1b0d06')}</body>`;

/* ---------- 4. CONE ---------- */
const fl=JSON.parse(fs.readFileSync(path.join(__dirname,'florida.json'))).filter(Boolean);
const B=[[1000,1085],[760,1040],[470,920],[350,610]],bz=t=>[0,1].map(k=>(1-t)**3*B[0][k]+3*(1-t)**2*t*B[1][k]+3*(1-t)*t*t*B[2][k]+t**3*B[3][k]);
const L=[],R=[];for(let i=0;i<=40;i++){const t=i/40,[x,y]=bz(t),[x2,y2]=bz(t+.001);const a=Math.atan2(y2-y,x2-x)+Math.PI/2,r=10+t*195;L.push([x+r*Math.cos(a),y+r*Math.sin(a)]);R.unshift([x-r*Math.cos(a),y-r*Math.sin(a)])}
const f1=p=>p.map(v=>v.toFixed(1)).join(' ');
const cone=`M${f1(L[0])} L${L.map(f1).join(' ')} A205 205 0 0 0 ${f1(R[0])} L${R.map(f1).join(' ')}Z`;
const tr=Array.from({length:41},(_,i)=>f1(bz(i/40))).join(' L');
const dots=[['JAN',0],['MAR',.27],['JUN',.5],['SEP',.74],['DEC',1]].map(([m,t])=>{const[x,y]=bz(t);return `<circle cx="${x}" cy="${y}" r="31" fill="#101418"/><text x="${x}" y="${y+7.5}" text-anchor="middle" font-family="PublicS" font-weight="800" font-size="21" fill="#fff">${m}</text>`}).join('');
P['4_cone_rate-forecast']=`<body style="background:#8FC3E8">
<svg class="a" style="left:0;top:0" width="1080" height="1350"><g stroke="#fff" stroke-opacity=".45" stroke-width="2">${[140,404,668,932].map(x=>`<path d="M${x} 0V1350"/>`).join('')}${[555,700,845,990].map(y=>`<path d="M0 ${y}H1080"/>`).join('')}</g>
<g fill="#E9D9A8" stroke="#6b5f3d" stroke-width="2.5">${fl.map(d=>`<path d="${d}"/>`).join('')}</g>
<path d="${cone}" fill="#fff" fill-opacity=".66" stroke="#101418" stroke-width="4"/><path d="M${tr}" fill="none" stroke="#101418" stroke-width="4" stroke-dasharray="4 11" stroke-linecap="round"/>${dots}</svg>
<div class="a" style="left:0;right:0;top:0;height:344px;background:#101418;color:#fff;padding:62px 72px"><h1 style="font:900 88px/.98 PublicS;letter-spacing:-4px">Where are mortgage rates going in 2027?</h1><p style="font:500 33px/1.2 PublicS;margin-top:16px;color:#FFD400">Somewhere in here. Probably.</p></div>
<div class="a" style="left:624px;top:392px;width:392px;background:#101418;color:#fff;padding:26px 30px;font:500 28px/1.3 PublicS"><b style="font-weight:800;color:#FFD400">You can't pick the track.</b><br>You can be ready: budget set, documents in, pre-approval done.</div>
<div class="a" style="left:0;right:0;bottom:0;height:206px;background:#101418"></div><p class="a" style="left:72px;bottom:150px;font:500 24px/1.2 PublicS;color:#fff">Illustration only. This is not a rate forecast, and that's the point.</p>
${foot('#fff')}</body>`;

/* ---------- 5. DOMINO ---------- */
const six=[[0,0],[1,0],[0,1],[1,1],[0,2],[1,2]];
const tile=(x,y,rot,a,b,s=1)=>{const pp={1:[[.5,1]],2:[[0,0],[1,2]],3:[[0,0],[.5,1],[1,2]],4:[[0,0],[1,0],[0,2],[1,2]],5:[[0,0],[1,0],[.5,1],[0,2],[1,2]],6:six};const h=(n,o)=>pp[n].map(([i,j])=>`<circle cx="${62+i*96}" cy="${o+48+j*62}" r="19" fill="#1c1c1c"/>`).join('');return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})"><rect x="10" y="16" width="220" height="440" rx="26" fill="#000" opacity=".35"/><rect width="220" height="440" rx="26" fill="#cfc3a4"/><rect width="220" height="432" rx="26" fill="#F7F0DD"/><path d="M22 216H198" stroke="#1c1c1c" stroke-width="5"/><circle cx="110" cy="216" r="9" fill="#b98d2f"/>${h(a,0)}${h(b,218)}</g>`};
const house=(x,y)=>`<path transform="translate(${x} ${y})" d="M-46 0 0-42 46 0H33V40H10V12H-10V40H-33V0Z" fill="#17181A"/>`;
const pct=(x,y)=>`<g transform="translate(${x} ${y})"><circle r="44" fill="#C22A1E"/><text y="21" text-anchor="middle" font-family="Archivo" font-weight="900" font-size="60" fill="#F7F0DD">$</text></g>`;
P['5_domino_two-licenses']=`<body style="background:radial-gradient(900px 1000px at 50% 50%,#1B7A57,#0D4D38)">${grain(.35)}
<svg class="a" style="left:0;top:0" width="1080" height="1350">
${tile(-120,560,0,3,6)}${tile(980,500,0,6,2)}
<g transform="translate(330 392) rotate(-4 222 400) scale(.95)"><rect x="18" y="30" width="444" height="790" rx="48" fill="#000" opacity=".38"/><rect width="444" height="796" rx="48" fill="#c9bb97"/><rect width="444" height="782" rx="48" fill="#F8F1DF"/><rect x="9" y="9" width="426" height="764" rx="40" fill="none" stroke="#fff" stroke-width="5"/><path d="M36 391H408" stroke="#17181A" stroke-width="7"/><circle cx="222" cy="391" r="16" fill="#b98d2f"/><circle cx="218" cy="387" r="5" fill="#f2d98c"/>
${six.map(([i,j])=>house(122+i*200,85+j*112)).join('')}${six.map(([i,j])=>pct(122+i*200,473+j*112)).join('')}</g></svg>
<h1 class="a" style="left:0;right:0;top:82px;text-align:center;font:900 150px/.86 Shoulders;color:#F8F1DF;letter-spacing:-1px">TWO LICENSES.<br>ONE TILE.</h1>
<p class="a" style="left:72px;top:1046px;width:240px;font:600 31px/1.22 Schib;color:#F8F1DF">The house and the loan. I'm licensed in both.</p>
<p class="a" style="left:822px;top:1046px;width:200px;font:600 31px/1.22 Schib;color:#F8F1DF">Dos licencias, una sola ficha.</p>
${foot('#F8F1DF')}</body>`;

(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});const out=path.join(__dirname,'../png');
for(const[k,h]of Object.entries(P)){await pg.setContent(`<!doctype html><meta charset=utf-8><style>${fonts}${base}</style>${h}`);await pg.evaluate(()=>document.fonts.ready);await pg.screenshot({path:`${out}/${k}.jpg`,type:'jpeg',quality:92})}
await b.close()})();
