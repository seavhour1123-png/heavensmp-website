/* Makes img/share.jpg: the picture that Telegram, Discord and Facebook show under a shared link (1200 x 630). Run: node tools/pictures/share.js */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const R=path.join(__dirname,'../..'),d=f=>`data:image/webp;base64,${fs.readFileSync(path.join(R,'img',f)).toString('base64')}`;
(async()=>{const b=await chromium.launch(process.env.HTTPS_PROXY?{proxy:{server:process.env.HTTPS_PROXY}}:{}),p=await b.newPage({viewport:{width:1200,height:630}});
 await p.setContent(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@800&family=Outfit:wght@500;600&display=block"><style>
 body{margin:0;width:1200px;height:630px;position:relative;overflow:hidden;color:#fff;background:#0f2553}
 .p{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:62% 60%}
 i{position:absolute;inset:0;background:linear-gradient(90deg,#0a1a40f2 0,#0f2553d9 34%,#0f255366 58%,#0f255300 78%)}
 div{position:absolute;left:64px;top:0;height:630px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
 .l{width:210px;margin:0 0 14px -6px}h1{margin:0;font:800 84px/1.05 Cinzel,serif}p{margin:14px 0 26px;font:500 34px/1.3 Outfit,sans-serif;color:#e4edff}b{padding:13px 24px;border-radius:12px;background:#ffc62b;color:#0f2553;font:600 32px/1.2 Outfit,sans-serif}</style>
 <img class="p" src="${d('hero.webp')}"><i></i><div><img class="l" src="${d('logo.webp')}"><h1>Heaven SMP</h1><p>Khmer Minecraft server<br>City, dungeon, ranks and keys</p><b>heavensmp.lol:62077</b></div>`,{waitUntil:'networkidle'});
 await p.evaluate(()=>document.fonts.ready);console.log('fonts:',await p.evaluate(()=>['800 84px Cinzel','600 32px Outfit'].map(f=>document.fonts.check(f)).join()));
 await p.screenshot({path:path.join(R,'img/share.jpg'),type:'jpeg',quality:86});console.log(Math.round(fs.statSync(path.join(R,'img/share.jpg')).size/1024)+' KB');await b.close()})();
