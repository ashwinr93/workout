// lengths.mjs: how long the working muscles are through the deadlift, from the project's published muscle paths (Delp's leg model, ../anatomy).
// The film's knees bend less than that model's rep, so its thigh and shin are turned the same way pose.py turns them. Writes data/lengths.json: per step 0..40, each muscle's whole length and its flesh (tendon keeps its length), cm.
import { writeFileSync } from "node:fs";
const A=new URL("../../anatomy/",import.meta.url), imp=(f)=>import(new URL(f,A));
const {solve,muscleLength}=await imp("engine.mjs"),{EXERCISES}=await imp("exercises.mjs"),{MUSCLES}=await imp("muscles.mjs");
const rz=(d)=>{const c=Math.cos(d*Math.PI/180),s=Math.sin(d*Math.PI/180);return[[c,-s,0],[s,c,0],[0,0,1]]}, mul=(a,b)=>a.map(r=>[0,1,2].map(j=>r[0]*b[0][j]+r[1]*b[1][j]+r[2]*b[2][j])), ap=(a,v)=>a.map(r=>r[0]*v[0]+r[1]*v[1]+r[2]*v[2]);
const e=EXERCISES.find(e=>e.id==="rdl"), KEYS={bf:"bifem",st:"semiten",sm:"semimem",gmax:"glutmax"}, out={};
const trunk=(F)=>Math.abs(Math.atan2(-F.R.pelvis[0][1],F.R.pelvis[1][1])*180/Math.PI);
const rows=[];
for(let k=0;k<=40;k++){
  const F=solve(e.pose(k/40)), g=Math.min(1,trunk(F)/84), a=rz(-9.5*g), b=rz(6*g), h=F.P.femurR, kn=F.P.tibiaR, d=ap(a,[0,1,2].map(i=>kn[i]-h[i]));
  F.R.femurR=mul(a,F.R.femurR); F.P.tibiaR=[0,1,2].map(i=>h[i]+d[i]); F.R.tibiaR=mul(b,F.R.tibiaR); F.knee.R-=15.5*g; rows.push(F);
}
for(const[n,key]of Object.entries(KEYS)){
  const m=MUSCLES[key], L=rows.map(F=>muscleLength(F,key,"R")), share=m.tendonFibres?m.tendonFibres.reduce((s,t)=>s+t[0]+t[1],0)/m.tendonFibres.length:m.tendon[0]+m.tendon[1], T=share*Math.max(...L);
  out[n]={name:m.name,whole:L.map(x=>+x.toFixed(2)),flesh:L.map(x=>+(x-T).toFixed(2)),tendon:+T.toFixed(1)};
  console.log(m.name,"| whole, bottom to top",L[1].toFixed(1),"to",L[40].toFixed(1),`${(100*(L[40]/L[1]-1)).toFixed(0)}%`,"| flesh",(L[1]-T).toFixed(1),"to",(L[40]-T).toFixed(1),`${(100*((L[40]-T)/(L[1]-T)-1)).toFixed(0)}%`,"| thicker by",`${(100*(Math.sqrt((L[1]-T)/(L[40]-T))-1)).toFixed(0)}%`, "| ever the wrong way:",L.some((x,i)=>i&&x>L[i-1]+.02));
}
out.knee=rows.map(F=>+F.knee.R.toFixed(1)); console.log("knee",out.knee[0],out.knee[20],out.knee[40]);
writeFileSync(new URL("../data/lengths.json",import.meta.url),JSON.stringify(out));
