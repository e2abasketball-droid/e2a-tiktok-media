const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1});
const fd='/home/user/e2a-tiktok-media/template/public/fonts';
const css=`@font-face{font-family:'Big Shoulders Display';font-weight:900;src:url(file://${fd}/studio4/BigShouldersDisplay-900.woff2)}@font-face{font-family:'Antonio';font-weight:700;src:url(file://${fd}/studio4/Antonio-700.woff2)}@font-face{font-family:'Kanit';font-weight:800;font-style:italic;src:url(file://${fd}/studio4/Kanit-800i.woff2)}@font-face{font-family:'Kanit';font-weight:600;src:url(file://${fd}/studio4/Kanit-600.woff2)}html,body{margin:0;background:transparent}`;
for(const it of process.argv.slice(2)){const [svg,out,w,h]=it.split(':');
const s=fs.readFileSync(svg,'utf8').replace(/width="\d+" height="\d+"/,`width="${w}" height="${h}"`);
await p.setViewportSize({width:+w,height:+h});fs.writeFileSync('/tmp/v4/_r.html',`<html><head><style>${css}</style></head><body>${s}</body></html>`);await p.goto('file:///tmp/v4/_r.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
await p.screenshot({path:out,omitBackground:true,clip:{x:0,y:0,width:+w,height:+h}});}
await b.close();})();
