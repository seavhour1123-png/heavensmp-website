/* Small local web server for the tests. server(true) sends tiny pictures, so it is faster. /noip.html is the same page without a server address. Results go to tests/out. */
const http=require('http'),fs=require('fs'),path=require('path');const D=path.join(__dirname,'..')+path.sep,M={html:'text/html; charset=utf-8',webp:'image/webp'};
const TINY=Buffer.from('UklGRh4AAABXRUJQVlA4TBEAAAAvAAAAAAdQvGpVtf+BiOh/AAA=','base64');
process.chdir(__dirname);fs.mkdirSync('out',{recursive:true});
module.exports=light=>new Promise(r=>{const s=http.createServer((q,a)=>{const u=decodeURIComponent(q.url.split('?')[0]).slice(1)||'index.html';let f=path.join(D,u==='noip.html'?'index.html':u);if(!f.startsWith(D)||!fs.existsSync(f)){a.writeHead(404);return a.end()}
 if(light&&/\.webp$/.test(f)&&!/kit-/.test(f)){a.writeHead(200,{'content-type':'image/webp'});return a.end(TINY)}
 let b=fs.readFileSync(f);if(u==='noip.html')b=Buffer.from(b.toString().replace(/const SERVER_IP='[^']*';/,"const SERVER_IP='';"));a.writeHead(200,{'content-type':M[u.split('.').pop()]||'text/plain'});a.end(b)}).listen(0,'127.0.0.1',()=>r({url:`http://localhost:${s.address().port}/`,stop:()=>s.close()}))});
