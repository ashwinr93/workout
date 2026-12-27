// neutral-pose body + muscles, and joint rotations through each rep, from the staging tree
import { writeFileSync, mkdirSync } from "node:fs";
const T="../design/scan-body/", O=new URL("../data/",import.meta.url).pathname; mkdirSync(O,{recursive:true});
const imp=(f)=>import(new URL(T+f,import.meta.url));
const {PERSON_BODY}=await imp("person-body-fittedLean.mjs"), {solve}=await imp("engine.mjs"), S=await imp("surface.mjs"), {MUSCLES}=await imp("muscles.mjs"), {EXERCISES,repAt}=await imp("exercises.mjs");
const bytes=(s)=>Buffer.from(s,"base64"),u16=(s)=>{const b=bytes(s);return new Uint16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const D=PERSON_BODY.body,q=u16(D.pos),N=D.vertices,R=new Float32Array(N*3);for(let i=0;i<N*3;i++)R[i]=D.lo[i%3]+q[i]*D.step[i%3];
writeFileSync(O+"rest.f32",Buffer.from(R.buffer));
const F0=solve({pelvis:{x:0,y:0}}),mus=[];
for(const s of S.SURFACES)for(const side of["R","L"]){const uv=new Float32Array(s.pos.length/3*4),P=S.poseSurface(F0,s,side,null,uv);mus.push({name:s.name,key:s.key,group:MUSCLES[s.key].group,side,pos:[...P].map(v=>+v.toFixed(3)),idx:[...s.idx],uv:[...uv].map(v=>+v.toFixed(4))})}
writeFileSync(O+"muscles.json",JSON.stringify(mus));
const frames={};
for(const id of["gobletsquat","rdl","sarow","boxsquat"]){const e=EXERCISES.find(e=>e.id===id);frames[id]={cam:e.view,tempo:e.tempo,f:[]};for(let k=0;k<=40;k++){const F=solve(e.pose(k/40));frames[id].f.push({R:F.R,P:F.P,knee:F.knee,elbow:F.elbow})}}
frames.neutral={R:F0.R,P:F0.P};writeFileSync(O+"frames.json",JSON.stringify(frames));
console.log(N,mus.length,Object.keys(frames),frames.rdl.f[0].knee,frames.rdl.f[40].knee,frames.sarow.f[0].elbow,frames.sarow.f[40].elbow);
