// check/page.mjs: does the page play each lesson through to its loop? node check/page.mjs <folder for pictures> [exercises, with commas]. Its own small server, silent browsers (tests/e2e/quiet.mjs), at phone, landscape and TV size.
import {createServer} from 'http'; import {createRequire} from 'module'; import {createReadStream,statSync,readFileSync} from 'fs'; import {fileURLToPath} from 'url';
const root=fileURLToPath(new URL('../../page/lesson/',import.meta.url)),e2e=new URL('../../../../tests/e2e/',import.meta.url),{launch}=await import(new URL('quiet.mjs',e2e)),pw=createRequire(new URL('x.js',e2e))('playwright'),out=process.argv[2];
const type={html:'text/html',json:'application/json',mp4:'video/mp4'};
const srv=createServer((q,a)=>{      // with byte ranges, which video seeking needs
 const f=root+new URL(q.url,'http://x').pathname.slice(1); let n; try{n=statSync(f).size}catch{a.writeHead(404).end();return}
 const m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||''),s=m?+m[1]:0,e=Math.min(m&&m[2]?+m[2]:n-1,n-1);
 a.writeHead(m?206:200,{'Content-Type':type[f.split('.').pop()]||'text/plain','Accept-Ranges':'bytes','Content-Length':e-s+1,...(m&&{'Content-Range':`bytes ${s}-${e}/${n}`})}); createReadStream(f,{start:s,end:e}).pipe(a)});
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const url=`http://127.0.0.1:${srv.address().port}/index.html`; let bad=0;
try{ for(const[b,w,h,n]of[['chromium',402,780,'phone'],['chromium',852,340,'landscape'],['chromium',1920,1080,'tv'],['webkit',402,780,'phone-webkit'],['webkit',852,340,'landscape-webkit']]){
 const B=await launch(pw[b],b==='chromium'?{channel:'chrome'}:{}); try{ const p=await B.newPage({viewport:{width:w,height:h}}),er=[]; p.on('pageerror',e=>er.push(e.message)); p.on('console',m=>m.type()==='error'&&er.push(m.text()+' '+(m.location().url||''))); await p.goto(url);
 const all=await p.$$eval('#pick [data-x]',b=>b.map(x=>x.dataset.x));      // every exercise the page has a button for; or those named after the folder, with commas
 for(const x of(process.argv[3]?.split(',')??all)){
  const plan=JSON.parse(readFileSync(`${root}${x}/lesson.json`)),mid=plan.lines.find(l=>l.clip==='move1'); await p.click(`#pick [data-x=${x}]`); await p.waitForTimeout(1200); await p.screenshot({path:`${out}/${n}-${x}-0.png`});
  const st=()=>p.evaluate(()=>{const a=document.getElementById('lesson'),b=document.getElementById('loop');return{t:a.currentTime,paused:a.paused,lt:b.currentTime,lpaused:b.paused,looping:document.getElementById('app').classList.contains('looping'),say:document.getElementById('say').textContent,words:document.getElementById('words').innerText.replace(/\s+/g,' ').trim(),name:document.getElementById('name').textContent,over:document.documentElement.scrollWidth-innerWidth,err:a.error?.message||b.error?.message}});
  const seek=t=>p.evaluate(t=>{document.getElementById('lesson').currentTime=t},t),want=(ok,what,s)=>{if(!ok){bad++;console.log('OFF',n,x,what,JSON.stringify(s))}};
  let s=await st(); want(s.name===plan.name&&s.over<=0&&!s.err,'opens',s); await p.click('#big'); await p.waitForTimeout(2500); s=await st(); want(!s.paused&&s.t>1,'plays',s);
  await seek(mid.at+1); await p.waitForFunction(()=>!document.getElementById('lesson').seeking,null,{timeout:10000}); await p.waitForTimeout(700); s=await st(); want(s.say===mid.text,'shows the line being said',s); const w=plan.words.find(w=>w.at<=s.t&&s.t<w.until); want(!w||s.words===[w.title,w.sub].filter(Boolean).join(' '),'shows the words for it',s); await p.screenshot({path:`${out}/${n}-${x}-1.png`});
  await seek(plan.seconds-1); await p.waitForTimeout(3500);
  if(plan.getin){const g=()=>p.evaluate(()=>{const v=document.getElementById('getin');return{getting:document.getElementById('app').classList.contains('getting'),paused:v.paused,t:v.currentTime}}); s=await g(); want(s.getting&&!s.paused&&s.t>.5,'goes on to getting in',s); await p.screenshot({path:`${out}/${n}-${x}-getin.png`}); await p.evaluate(t=>{document.getElementById('getin').currentTime=t},plan.getin-1); await p.waitForTimeout(3500)}
  s=await st(); want(s.looping&&!s.lpaused&&s.lt>.5,'goes on to the loop',s); await p.screenshot({path:`${out}/${n}-${x}-2.png`});
  await p.click('#pp'); s=await st(); want(s.lpaused,'pauses',s); await p.click('#again'); await p.waitForTimeout(900); s=await st(); want(!s.looping&&!s.paused&&s.t<3,'starts again',s)}
 want2(er,n)}finally{await B.close()} console.log(n,'done')}}finally{srv.close()}
function want2(er,n){if(er.length){bad++;console.log('OFF',n,er)}}
console.log(bad,'off'); process.exit(bad?1:0);
