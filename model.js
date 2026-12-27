/* Browser-local multinomial Naive Bayes intent classifier. */
(function(root,factory){let api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.RecallRoute=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
"use strict";
const labelsOf=data=>data.labels.map(l=>l.id);
function tokens(input){
 const words=String(input||"").normalize("NFKC").toLowerCase().match(/[a-z]+(?:'[a-z]+)?|[0-9]+/g)||[];
 const f=Object.create(null);
 function inc(k,w){f[k]=(f[k]||0)+w;}
 for(let i=0;i<words.length;i++){
   const x=words[i]; inc("w:"+(/[0-9]/.test(x)?"<num>":x),1);
   if(i+1<words.length)inc("b:"+x+"_"+words[i+1],0.7);
 }
 return f;
}
function fit(data,alpha=.8){
 const ids=labelsOf(data),vocab=new Set(),groups={};let totalDocs=0;
 for(const label of ids){
   const counts=Object.create(null);let mass=0;const docs=data.train[label]||[];
   if(!docs.length)throw new Error("Missing class examples: "+label);
   for(const doc of docs){totalDocs++;for(const [k,v] of Object.entries(tokens(doc))){counts[k]=(counts[k]||0)+v;mass+=v;vocab.add(k);}}
   groups[label]={counts,mass,docs:docs.length};
 }
 return {ids,groups,vocab,alpha,totalDocs};
}
function posterior(model,input){
 const features=Object.entries(tokens(input)).filter(([k])=>model.vocab.has(k));
 const values=model.ids.map(id=>{const g=model.groups[id],norm=g.mass+model.alpha*model.vocab.size;
   return {id,logScore:Math.log(g.docs/model.totalDocs)+features.reduce((s,[k,v])=>s+v*Math.log(((g.counts[k]||0)+model.alpha)/norm),0)};
 });
 const max=Math.max(...values.map(v=>v.logScore));let denom=0;
 for(const v of values){v.p=Math.exp(v.logScore-max);denom+=v.p;}
 for(const v of values)v.p/=denom;
 values.sort((a,b)=>b.p-a.p||a.id.localeCompare(b.id));
 const first=values[0],second=values[1];
 const ga=model.groups[first.id],gb=model.groups[second.id];
 const cueScores=features.map(([k,v])=>({token:k.slice(2).replace(/_/g," "),score:v*(Math.log((ga.counts[k]||0)+model.alpha)-Math.log((gb.counts[k]||0)+model.alpha)-Math.log((ga.mass+model.alpha*model.vocab.size)/(gb.mass+model.alpha*model.vocab.size)))})).filter(x=>x.score>0.15).sort((a,b)=>b.score-a.score);
 return {top:first.id,confidence:first.p,margin:first.p-second.p,recognized:features.length,all:values.map(v=>({id:v.id,p:v.p})),cues:[...new Set(cueScores.map(x=>x.token))].slice(0,3)};
}
function classify(model,input,{abstain=true,minConfidence=.62,minMargin=.16,minRecognized=3}={}){
 const p=posterior(model,input);
 return {...p,label:abstain&&(p.recognized<minRecognized||p.confidence<minConfidence||p.margin<minMargin)?"review":p.top};
}
function evaluate(model,holdout){
 const stats={total:0,correct:0,accepted:0,acceptedCorrect:0,confusion:{},perClass:{}};
 for(const id of model.ids){stats.confusion[id]=Object.fromEntries(model.ids.map(k=>[k,0]));stats.perClass[id]={total:0,correct:0};}
 for(const [id,examples] of Object.entries(holdout)){
   if(!model.ids.includes(id))throw new Error("Unknown evaluation label");
   for(const text of examples){const p=classify(model,text);stats.total++;stats.perClass[id].total++;stats.confusion[id][p.top]++;if(p.top===id){stats.correct++;stats.perClass[id].correct++;}
     if(p.label!=="review"){stats.accepted++;if(p.label===id)stats.acceptedCorrect++;}
   }
 }
 return {...stats,accuracy:stats.correct/stats.total,coverage:stats.accepted/stats.total,selectiveAccuracy:stats.accepted?stats.acceptedCorrect/stats.accepted:0};
}
function splitNotes(text){
 return String(text||"").split(/\r?\n+/).map(line=>line.replace(/^\s*(?:[-*•]|\d+[.)])\s+/u,"").trim()).filter(Boolean).flatMap(line=>{
   const parts=line.match(/[^.!?]+(?:[.!?]+(?=\s|$)|$)/g)||[line];
   return parts.map(p=>p.trim()).filter(p=>p.length>0);
 }).slice(0,60);
}
function makeCard(model,data,note){
 const prediction=classify(model,note);const label=data.labels.find(l=>l.id===prediction.label);
 return {note,label:prediction.label,question:label?.question||"Write a recall question for this note.",hint:label?.hint||"The classifier is uncertain. Choose the best study approach.",prediction};
}
return {tokens,fit,posterior,classify,evaluate,splitNotes,makeCard};
});
