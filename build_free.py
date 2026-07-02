import json
corpus = json.load(open("corpus.json", encoding="utf-8"))
corpus_js = json.dumps(corpus, ensure_ascii=False)

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wildfire Labs — Ask the Archive</title>
<style>
:root{color-scheme:light;--bg:#fbf9f6;--card:#fff;--ink:#1c1a17;--muted:#6b6457;--line:#e7e1d8;--accent:#d6451f;--accent2:#f0772c;--chipbg:#f4efe8;--quote:#fff7f1;}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55}
.wrap{max-width:840px;margin:0 auto;min-height:100vh;display:flex;flex-direction:column}
header{padding:22px 22px 14px;border-bottom:1px solid var(--line);background:#fff}
.brand{display:flex;align-items:center;gap:12px}
.flame{width:34px;height:34px;border-radius:9px;background:linear-gradient(145deg,var(--accent2),var(--accent));display:flex;align-items:center;justify-content:center;font-size:19px}
h1{font-size:19px;margin:0;font-weight:700;letter-spacing:-.01em}
.sub{font-size:13px;color:var(--muted);margin-top:2px}
#chat{flex:1;overflow-y:auto;padding:20px 22px;display:flex;flex-direction:column;gap:16px}
.msg{display:flex;gap:11px}
.msg .av{flex:none;width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:700}
.msg.user .av{background:#eceae5}
.msg.bot .av{background:linear-gradient(145deg,var(--accent2),var(--accent));color:#fff}
.bubble{font-size:15px;min-width:0}
.bubble p{margin:0 0 10px}
.lead{font-weight:600;margin-bottom:12px}
.passage{border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--quote);border-radius:9px;padding:11px 13px;margin-bottom:11px}
.passage .txt{font-size:14.5px;color:#332f2a}
.passage .src{margin-top:8px;font-size:12px}
.passage .src a{color:var(--accent);text-decoration:none;font-weight:650}
.passage .src a:hover{text-decoration:underline}
.passage .src .meta{color:var(--muted)}
.related{margin-top:6px}
.related .lab{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-bottom:7px;font-weight:700}
.srccard{display:block;border:1px solid var(--line);border-radius:9px;padding:9px 11px;margin-bottom:7px;text-decoration:none;color:inherit;background:#fff}
.srccard:hover{border-color:var(--accent)}
.srccard .t{font-weight:650;font-size:13.5px}.srccard .d{font-size:12px;color:var(--muted);margin-top:1px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:4px}
.chip{border:1px solid var(--line);background:var(--chipbg);border-radius:999px;padding:7px 13px;font-size:13px;cursor:pointer;color:#4a443c}
.chip:hover{border-color:var(--accent);color:var(--accent)}
mark{background:#ffe3b3;padding:0 1px;border-radius:2px}
form{display:flex;gap:10px;padding:14px 22px 20px;border-top:1px solid var(--line);background:#fff}
#q{flex:1;padding:12px 14px;border:1px solid var(--line);border-radius:11px;font-size:15px;resize:none;font-family:inherit}
#q:focus{outline:none;border-color:var(--accent)}
#send{border:none;background:linear-gradient(145deg,var(--accent2),var(--accent));color:#fff;border-radius:11px;padding:0 18px;font-weight:600;cursor:pointer}
.count{font-size:11px;color:var(--muted);text-align:center;padding-bottom:8px}
.empty{color:var(--muted)}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">
      <div class="flame">&#128293;</div>
      <div><h1>Ask the Wildfire Labs Archive</h1><div class="sub">Search 30 of Todd Gagne's essays &mdash; surfaces his own words, with links. No login, no cost.</div></div>
    </div>
  </header>
  <div id="chat"></div>
  <div class="count" id="count"></div>
  <form id="f"><textarea id="q" rows="1" placeholder="Ask about fundraising, hiring, AI adoption, customer loyalty..."></textarea><button id="send" type="submit">Search</button></form>
</div>
<script>
const CORPUS = __CORPUS_JSON__;
const STOP=new Set("the a an and or but of to in on for with at by from as is are was be been being this that these those it its your you i we our their his her he she they them what when where why how do does did not no into over under about can should would could will more most than then them there here".split(" "));
const $=s=>document.querySelector(s);const chat=$("#chat");
// Build paragraph index
const PARAS=[];
CORPUS.forEach(a=>{
  (a.text.split(/\n{2,}/)).forEach(p=>{
    p=p.trim();
    if(p.length>=60) PARAS.push({art:a,text:p});
  });
});
$("#count").textContent=CORPUS.length+" articles · "+PARAS.length+" passages indexed";
function tok(s){return (s.toLowerCase().match(/[a-z0-9']+/g)||[]).filter(w=>w.length>2&&!STOP.has(w));}
function esc(t){return t.replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function hl(t,terms){let h=esc(t);terms.forEach(tm=>{h=h.replace(new RegExp("\\b("+tm.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+")","gi"),"<mark>$1</mark>");});return h;}

function rankArticles(qt,n){
  return CORPUS.map(a=>{const ti=a.title.toLowerCase(),su=(a.subtitle||"").toLowerCase(),bo=a.text.toLowerCase();let s=0;
    qt.forEach(t=>{if(ti.includes(t))s+=8;if(su.includes(t))s+=4;let i=0,c=0;while((i=bo.indexOf(t,i))!==-1&&c<6){c++;i+=t.length;}s+=c;});
    return{a,s};}).filter(x=>x.s>0).sort((x,y)=>y.s-x.s).slice(0,n).map(x=>x.a);
}
function rankParas(qt,n){
  const scored=PARAS.map(p=>{const lo=p.text.toLowerCase(),ti=p.art.title.toLowerCase();let s=0,uniq=0;
    qt.forEach(t=>{let i=0,c=0;while((i=lo.indexOf(t,i))!==-1){c++;i+=t.length;}if(c>0)uniq++;s+=Math.min(c,4)*2;if(ti.includes(t))s+=2;});
    s+=uniq*3; // reward covering multiple distinct query terms
    return{p,s};}).filter(x=>x.s>0).sort((x,y)=>y.s-x.s);
  // limit to 2 passages per article, keep variety
  const out=[],perArt={};
  for(const x of scored){const id=x.p.art.id;perArt[id]=(perArt[id]||0);if(perArt[id]>=2)continue;perArt[id]++;out.push(x.p);if(out.length>=n)break;}
  return out;
}
function clip(t,terms){
  // center the snippet around first matched term, ~480 chars
  if(t.length<=520)return t;
  const lo=t.toLowerCase();let pos=-1;for(const tm of terms){const i=lo.indexOf(tm);if(i!==-1){pos=i;break;}}
  if(pos<0)return t.slice(0,500)+"…";
  let start=Math.max(0,pos-160);let end=Math.min(t.length,start+500);
  return (start>0?"…":"")+t.slice(start,end).trim()+(end<t.length?"…":"");
}
function srcMeta(a){return (a.source==="substack"?"Wildfire Labs · Substack":"Wildfire Labs archive")+(a.date?(" · "+a.date):"");}

function addMsg(role,c){const m=document.createElement("div");m.className="msg "+role;
  m.innerHTML='<div class="av">'+(role==="bot"?"&#128293;":"&#128100;")+'</div><div class="bubble">'+c+'</div>';
  chat.appendChild(m);chat.scrollTop=chat.scrollHeight;return m;}

function welcome(){const qs=["coachable founders","why customers stay when unhappy","getting a team to use AI","niche down vs go broad","systems thinking","founder self-awareness"];
  addMsg("bot",'<p>Type a question or topic. I&rsquo;ll pull the most relevant passages from Todd&rsquo;s 30 essays and link the full pieces. Try:</p><div class="chips">'+qs.map(q=>'<span class="chip">'+esc(q)+'</span>').join("")+'</div>');
  document.querySelectorAll(".chip").forEach(c=>c.onclick=()=>{$("#q").value=c.textContent;$("#f").dispatchEvent(new Event("submit"));});}

function answer(query){
  const qt=[...new Set(tok(query))];
  if(!qt.length){addMsg("bot",'<p class="empty">Try a few keywords, like &ldquo;fundraising&rdquo; or &ldquo;hiring your first salesperson.&rdquo;</p>');return;}
  const paras=rankParas(qt,5);
  const arts=rankArticles(qt,4);
  if(!paras.length&&!arts.length){addMsg("bot",'<p class="empty">I couldn&rsquo;t find anything on that in the archive. Try different words, or browse a related topic above.</p>');return;}
  let out='<div class="lead">Here&rsquo;s what Todd has written about &ldquo;'+esc(query)+'&rdquo;:</div>';
  paras.forEach(p=>{
    out+='<div class="passage"><div class="txt">&ldquo;'+hl(clip(p.text,qt),qt)+'&rdquo;</div>'
      +'<div class="src">'+(p.art.url?('<a href="'+p.art.url+'" target="_blank">'+esc(p.art.title)+' &rarr;</a>'):('<span style="font-weight:650">'+esc(p.art.title)+'</span>'))
      +' <span class="meta">&middot; '+srcMeta(p.art)+'</span></div></div>';
  });
  if(arts.length){
    out+='<div class="related"><div class="lab">Full articles to read</div>'
      +arts.map(a=>'<a class="srccard" href="'+(a.url||"#")+'" target="_blank"><div class="t">'+esc(a.title)+'</div><div class="d">'+srcMeta(a)+(a.subtitle?(" &mdash; "+esc(a.subtitle)):"")+'</div></a>').join("")+'</div>';
  }
  addMsg("bot",out);
}

$("#f").addEventListener("submit",e=>{e.preventDefault();const q=$("#q").value.trim();if(!q)return;addMsg("user",esc(q));$("#q").value="";$("#q").style.height="auto";answer(q);});
$("#q").addEventListener("input",e=>{e.target.style.height="auto";e.target.style.height=Math.min(e.target.scrollHeight,140)+"px";});
$("#q").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();$("#f").dispatchEvent(new Event("submit"));}});
welcome();
</script>
</body>
</html>"""
open("Wildfire_Labs_Chatbot_Free.html","w",encoding="utf-8").write(TEMPLATE.replace("__CORPUS_JSON__",corpus_js))
print("wrote Wildfire_Labs_Chatbot_Free.html")
