(()=>{
"use strict";
const $=id=>document.getElementById(id),data=window.RecallRouteData,model=window.RecallRoute.fit(data),rr=window.RecallRoute;
let cards=[];
const demo=["A watershed is the land area that drains into one outlet.","First collect the measurements, then calculate the mean and finally check the units.","A map shows a location, whereas a route shows how to reach it.","If the sample is too small, the estimate may be unstable.","For example, a report observed fewer errors after adding clearer labels.","Skyscraper quartz orbit violet."];
function el(tag,cls,text){const x=document.createElement(tag);if(cls)x.className=cls;if(text!==undefined)x.textContent=text;return x;}
function render(){
 const list=$("cards");list.replaceChildren();const review=cards.filter(c=>c.label==="review").length;
 $("stats").textContent=cards.length?cards.length+" recall cards • "+review+" to review":"Add notes to begin.";
 $("export").disabled=!cards.length;
 if(!cards.length){list.append(el("p","fine","Enter at least one note."));return;}
 for(const card of cards){
  const article=el("article","card"+(card.label==="review"?" is-review":""));
  const top=el("div","card-top");const label=data.labels.find(l=>l.id===card.label);
  top.append(el("span","badge"+(card.label==="review"?" review":""),label?.name||"Review"),el("span","conf",card.manual?"Edited by learner":Math.round(card.prediction.confidence*100)+"% model score"));article.append(top);
  article.append(el("h3","",card.question),el("p","hint",card.hint));
  if(card.prediction.cues.length)article.append(el("p","cue","Learned cues: "+card.prediction.cues.join(" · ")));
  const note=el("p","note",card.note);note.hidden=!card.revealed;article.append(note);
  const controls=el("div","card-controls");const select=el("select");select.setAttribute("aria-label","Choose recall question type");const opts=[...data.labels,{id:"review",name:"Review"}];
  for(const l of opts){const op=el("option","",l.name);op.value=l.id;op.selected=l.id===card.label;select.append(op);}
  select.addEventListener("change",()=>{const chosen=data.labels.find(l=>l.id===select.value);card.label=select.value;card.question=chosen?.question||"Write a recall question for this note.";card.hint=chosen?.hint||"Choose your own study approach.";card.manual=true;render();});
  const reveal=el("button","reveal",card.revealed?"Hide source":"Reveal source");reveal.type="button";reveal.setAttribute("aria-expanded",String(!!card.revealed));reveal.addEventListener("click",()=>{card.revealed=!card.revealed;note.hidden=!card.revealed;reveal.textContent=card.revealed?"Hide source":"Reveal source";reveal.setAttribute("aria-expanded",String(card.revealed));});controls.append(select,reveal);article.append(controls);list.append(article);
 }
}
function count(){let n=rr.splitNotes($("notes").value).length;$("counter").textContent=n+" note"+(n===1?"":"s")+" • local";return n;}
$("notes").addEventListener("input",count);$("sample").addEventListener("click",()=>{$("notes").value=demo.join("\n");count();});
$("analyse").addEventListener("click",()=>{cards=rr.splitNotes($("notes").value).map(n=>rr.makeCard(model,data,n));render();});
$("export").addEventListener("click",()=>{const blob=new Blob([JSON.stringify(cards.map(({note,label,question,hint,prediction,manual})=>({note,label,question,hint,modelScore:prediction.confidence,learnedCues:prediction.cues,manual:!!manual})),null,2)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="recallroute-deck.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);});
const m=rr.evaluate(model,data.holdout);const metrics=$("modelMetrics");for(const [v,k] of [[model.totalDocs,"training examples"],[Math.round(m.accuracy*100)+"%","held-out top-1"],[Math.round(m.coverage*100)+"%","confidence coverage"]]){const box=el("div","metric");box.append(el("strong","",String(v)),el("small","",k));metrics.append(box);}
count();
})();