// lengths.mjs: how long the working muscles are through the deadlift, from the project's published muscle paths (Delp's leg model, ../anatomy).
// The film hinges further than that model's rep and bends its knees less, so its pelvis, thigh and shin are turned the same way pose.py turns them. Writes data/lengths.json: per step 0..40, each muscle's whole length and its flesh (tendon keeps its length), cm.
import { readFileSync, writeFileSync } from "node:fs";
const A=new URL("../../anatomy/",import.meta.url), imp=(f)=>import(new URL(f,A));
const {solve,muscleLength}=await imp("engine.mjs"),{EXERCISES}=await imp("exercises.mjs"),{MUSCLES}=await imp("muscles.mjs");
const rz=(d)=>{const c=Math.cos(d*Math.PI/180),s=Math.sin(d*Math.PI/180);return[[c,-s,0],[s,c,0],[0,0,1]]}, mul=(a,b)=>a.map(r=>[0,1,2].map(j=>r[0]*b[0][j]+r[1]*b[1][j]+r[2]*b[2][j])), ap=(a,v)=>a.map(r=>r[0]*v[0]+r[1]*v[1]+r[2]*v[2]);
const e=EXERCISES.find(e=>e.id==="rdl"), KEYS={bf:"bifem",st:"semiten",sm:"semimem",gmax:"glutmax"}, out={};
const trunk=(F)=>Math.abs(Math.atan2(-F.R.pelvis[0][1],F.R.pelvis[1][1])*180/Math.PI);
const DEEP=[5,-6.5,5], rows=[];      // how much further than the app's old data he hinges at the bottom, degrees: romanian.py goes as low to within a few
for(let k=0;k<=40;k++){
  const F=solve(e.pose(k/40)), g=Math.min(1,trunk(F)/84), [o,a,b]=[-DEEP[0],DEEP[1],DEEP[2]].map(d=>rz(d*g)), h=F.P.femurR, kn=F.P.tibiaR, d=ap(a,[0,1,2].map(i=>kn[i]-h[i])), u=ap(o,[0,1,2].map(i=>F.P.pelvis[i]-h[i]));
  F.R.pelvis=mul(o,F.R.pelvis); F.P.pelvis=[0,1,2].map(i=>h[i]+u[i]); F.R.femurR=mul(a,F.R.femurR); F.P.tibiaR=[0,1,2].map(i=>h[i]+d[i]); F.R.tibiaR=mul(b,F.R.tibiaR); F.knee.R-=(DEEP[2]-DEEP[1])*g; rows.push(F);
}
for(const[n,key]of Object.entries(KEYS)){
  const m=MUSCLES[key], L=rows.map(F=>muscleLength(F,key,"R")), share=m.tendonFibres?m.tendonFibres.reduce((s,t)=>s+t[0]+t[1],0)/m.tendonFibres.length:m.tendon[0]+m.tendon[1], T=share*Math.max(...L);
  out[n]={name:m.name,whole:L.map(x=>+x.toFixed(2)),flesh:L.map(x=>+(x-T).toFixed(2)),tendon:+T.toFixed(1)};
  console.log(m.name,"| whole, bottom to top",L[1].toFixed(1),"to",L[40].toFixed(1),`${(100*(L[40]/L[1]-1)).toFixed(0)}%`,"| flesh",(L[1]-T).toFixed(1),"to",(L[40]-T).toFixed(1),`${(100*((L[40]-T)/(L[1]-T)-1)).toFixed(0)}%`,"| thicker by",`${(100*(Math.sqrt((L[1]-T)/(L[40]-T))-1)).toFixed(0)}%`, "| ever the wrong way:",L.some((x,i)=>i&&x>L[i-1]+.02));
}
// the bridge: his pelvis and thigh turned from standing as the film turns them (turns.py), step 0 on the floor to 40 at the top
const T=JSON.parse(readFileSync(new URL("../data/bridge-turns.json",import.meta.url))), J=(F,a,b)=>[0,1,2].map(i=>F.P[b][i]-F.P[a][i]), S0=solve({pelvis:{x:0,y:90}});
const br=T.map(t=>{ const F=solve({pelvis:{x:0,y:90}}), o=J(S0,"pelvis","femurR"), k=J(S0,"femurR","tibiaR"); F.R.pelvis=mul(t.root,S0.R.pelvis); F.R.femurR=mul(t["upperleg01.R"],S0.R.femurR); F.R.tibiaR=mul(t["lowerleg01.R"],S0.R.tibiaR); F.P.femurR=ap(t.root,o).map((x,i)=>x+F.P.pelvis[i]); F.P.tibiaR=ap(t["upperleg01.R"],k).map((x,i)=>x+F.P.femurR[i]); return muscleLength(F,"glutmax","R"); });
out.bridge={gmax:{name:"Gluteus maximus",whole:Array.from({length:41},(_,k)=>{const i=Math.min(9,Math.floor(k/4)),f=k/4-i;return +(br[i]*(1-f)+br[i+1]*f).toFixed(2)})}};
console.log("bridge glutes, floor to top",br.map(x=>x.toFixed(1)).join(" "),`${(100*(br[10]/br[0]-1)).toFixed(0)}%`,"thicker by",`${(100*(Math.sqrt(br[0]/br[10])-1)).toFixed(0)}%`,"| standing",muscleLength(S0,"glutmax","R").toFixed(1));
// the squats: his hip and knee angles read off the film's own turns, given to the same model; step 0 stood to 40 at the bottom
const SQ=JSON.parse(readFileSync(new URL("../data/squat-turns.json",import.meta.url))), tr=(a)=>[0,1,2].map(i=>a.map(r=>r[i])), deg=(x)=>x*180/Math.PI;
for(const[ex,T]of Object.entries(SQ)){
  const F=T.map(t=>{ const r=mul(tr(t.root),t["upperleg01.R"]), kn=mul(tr(t["upperleg01.R"]),t["lowerleg01.R"]), fl=deg(Math.atan2(r[1][0],r[0][0])), x=mul(rz(-fl),r); /* r = rz(fl) rx(-ab) ry(-ro), near enough: what is left after the bend is small */ const ab=-deg(Math.atan2(x[2][1],x[1][1])), ro=-deg(Math.atan2(x[0][2],x[0][0])); return solve({pelvis:{x:0,y:90},R:{hip:[fl,ab,ro],knee:Math.max(0,-deg(Math.atan2(kn[1][0],kn[0][0])))}}); });
  out[ex]={};
  for(const[n,key]of Object.entries({gmax:"glutmax",rf:"rectfem",vl:"vaslat",vm:"vasmed"})){
    const m=MUSCLES[key], L=F.map(f=>muscleLength(f,key,"R")), share=m.tendonFibres?0:m.tendon[0]+m.tendon[1], T0=share*Math.min(...L), all=Array.from({length:41},(_,k)=>{const i=Math.min(9,Math.floor(k/4)),g=k/4-i;return L[i]*(1-g)+L[i+1]*g});
    out[ex][n]={name:m.name,whole:all.map(x=>+x.toFixed(2)),flesh:all.map(x=>+(x-T0).toFixed(2)),tendon:+T0.toFixed(1)};
    console.log(ex,m.name,"| whole, stood to bottom",L.map(x=>x.toFixed(1)).join(" "),`${(100*(L[10]/L[0]-1)).toFixed(0)}%`,"| flesh",`${(100*((L[10]-T0)/(L[0]-T0)-1)).toFixed(0)}%`);
  }
  console.log(ex,"knee",F.map(f=>f.knee.R.toFixed(0)).join(" "));
}
out.knee=rows.map(F=>+F.knee.R.toFixed(1)); console.log("knee",out.knee[0],out.knee[20],out.knee[40]);
writeFileSync(new URL("../data/lengths.json",import.meta.url),JSON.stringify(out));
