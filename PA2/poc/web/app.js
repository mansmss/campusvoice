const $=id=>document.getElementById(id), cat=$('category'), actor=$('actor'), form=$('form'), modal=$('modal');
const categories=['Connectivity','Equipment','Facilities','Schedule','Study spaces'];
const states=['Submitted','Under Review','In Progress','Resolved'];
const options=items=>items.map(s=>'<option>'+s+'</option>').join('');
cat.innerHTML=options(['All categories',...categories]);
form.elements.category.innerHTML=options(categories);
$('status').innerHTML=options(['All statuses',...states]);
let data=[], current=null, timer, revision=0;
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const statusLabel=r=>'<span class="status s'+states.indexOf(r.state)+'">'+r.state+'</span>';
const student=()=>actor.selectedIndex<2;
function toast(s){
  $('toast').textContent=s;$('toast').hidden=false;
  clearTimeout(timer);timer=setTimeout(()=>$('toast').hidden=true,2200);
}
async function api(op,payload={}){
  const res=await fetch('/demo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({op,actor:actor.value,...payload})});
  const result=await res.json();if(!res.ok)throw Error(result.error);return result;
}
window.onunhandledrejection=e=>{if(modal.open)$('suggest').textContent=e.reason.message;else toast(e.reason.message)};
function detail(on){document.querySelector('.layout').classList.toggle('detail',on)}
function show(id){
  current=id;detail(true);render();
  if(innerWidth<=800)$('side').scrollIntoView({block:'start'});
}
async function refresh(){data=await api('feed');render()}
function reset(){cat.selectedIndex=$('status').selectedIndex=0;current=null;detail(false)}
actor.onchange=()=>{reset();refresh()};
[cat,$('status'),$('sort')].forEach(el=>el.onchange=()=>{current=null;detail(false);render()});
function render(){
  const admin=actor.selectedIndex===3;
  $('heading').textContent=student()?'Campus issues':admin?'Admin overview':'Moderation queue';
  $('new').hidden=!student();$('stats').hidden=!admin;
  $('stats').innerHTML=states.map(s=>'<span><strong>'+data.filter(r=>r.state===s).length+'</strong>'+s+'</span>').join('');
  const list=data.filter(r=>(!cat.selectedIndex||cat.value===r.category)&&(!$('status').selectedIndex||$('status').value===r.state));
  if($('sort').selectedIndex)list.sort((a,b)=>b.id-a.id);
  $('count').textContent=list.length+' reports';
  const r=list.find(x=>x.id===current)||list[0];
  if(!r){$('feed').innerHTML='<div class="panel">No reports match these filters.</div>';$('side').innerHTML='';return}
  current=r.id;
  $('feed').innerHTML=list.map(x=>`<article data-id="${x.id}" class="${x.id===current?'focus':''}">
    <button class="vote ${x.voted?'active':''}" aria-label="Support report ${x.id}" aria-pressed="${x.voted}" ${student()?'':'disabled'}><span>↑</span>${x.votes}</button>
    <div class="body"><div class="meta"><b>${x.category}</b> · ${esc(x.location)} ${statusLabel(x)} ${x.hidden?'Hidden':''} ${x.urgent?'Urgent':''}</div>
    <h3><button class="link">${esc(x.title)}</button></h3><p>${esc(x.details)}</p>
    <div class="foot">#${x.id} &nbsp;·&nbsp; ${x.author} &nbsp;·&nbsp; ${x.days?x.days+'d ago':'Today'} &nbsp;·&nbsp; ${x.comments.length} comments &nbsp;·&nbsp; ${x.score} points</div></div></article>`).join('');
  $('side').innerHTML=`<div class="panel"><div class="row"><span class="eyebrow">REPORT #${r.id}</span>${statusLabel(r)} </div>
    <h2>${esc(r.title)}</h2><p>${esc(r.details)}</p><div class="meta">${r.category} · ${esc(r.location)} · ${r.author}</div>
    <div class="score"><b>Priority &nbsp; ${r.score} points</b>${r.votes*2} from votes + ${Math.min(r.days,14)} for age + ${r.score-2*r.votes-Math.min(r.days,14)-(r.urgent?10:0)} for category${r.urgent?' + 10 urgent':''}</div>
    <div class="actions">${student()?`<button data-op="vote">${r.voted?'Remove vote':'↑ Support this report'}</button>`:admin?`<button data-op="urgent">${r.urgent?'Clear urgency':'Mark urgent'}</button>${r.state==='Resolved'||r.hidden?'':'<button class="primary" data-op="advance">Move to '+states[states.indexOf(r.state)+1]+'</button>'}`:`<button data-op="hide">${r.hidden?'Restore':'Hide from feed'}</button>`}</div>
    <hr><h3>Discussion (${r.comments.length})</h3>${r.comments.map(c=>'<p>'+esc(c)+'</p>').join('')||'<p>No comments yet.</p>'}
    ${student()?'<form id="reply"><textarea aria-label="Comment" placeholder="Add useful details…" required maxlength="300" rows="2"></textarea><button class="primary wide">Post comment</button></form>':''}
    <button class="wide" id="back">Back to feed</button></div>`;
  $('back').onclick=()=>{detail(false);document.querySelector('article.focus').scrollIntoView({block:'nearest'})};
  if(student())$('reply').onsubmit=e=>{e.preventDefault();change('comment',r,{comment:e.target.querySelector('textarea').value})};
}
async function change(op,r,extra={}){
  await api(op,{id:r.id,enabled:!r.voted,...extra});current=r.id;
  if(op==='advance')$('status').selectedIndex=0;
  await refresh();toast('Report updated');
}
$('feed').onclick=e=>{
  const box=e.target.closest('article');if(!box)return;
  const r=data.find(x=>x.id===+box.dataset.id);
  if(e.target.closest('.vote'))change('vote',r);else show(r.id);
};
$('side').onclick=e=>{if(e.target.dataset.op)change(e.target.dataset.op,data.find(r=>r.id===current))};
$('new').onclick=()=>{form.reset();$('suggest').textContent='';modal.showModal()};
$('close').onclick=()=>modal.close();
modal.onclose=()=>revision++;
function fields(){return {...Object.fromEntries(new FormData(form)),masked:form.elements.masked.checked}}
form.oninput=async e=>{
  if(['masked','details'].includes(e.target.name))return;
  const rev=++revision,q=fields();$('suggest').textContent='';
  if(!q.title.trim()||!q.location.trim())return;
  const result=await api('match',q);if(rev!==revision)return;
  $('suggest').innerHTML=result.length?'<b>Similar reports</b> · Open a match or continue submitting.'+result.map(r=>`<button type="button" data-id="${r.id}">#${r.id} &nbsp; ${esc(r.title)} · ${esc(r.location)}</button>`).join(''):'No close match. You can submit a new report.';
};
$('suggest').onclick=e=>{if(e.target.dataset.id){modal.close();reset();show(+e.target.dataset.id)}};
form.onsubmit=async e=>{
  e.preventDefault();const result=await api('create',fields());
  modal.close();reset();$('sort').selectedIndex=1;await refresh();show(result.id);toast('Report #'+result.id+' submitted');
};
refresh();
