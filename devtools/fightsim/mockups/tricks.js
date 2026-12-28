// Copied unchanged from the stored Dirty Tricks mockup (its rules, without the drawing). Don't edit.
const W=8,H=7,DIR=[[1,0],[-1,0],[0,1],[0,-1]],PIL=["3,1","4,5","0,0","7,0","0,6","7,6"];
const UNDO=14,CRACK=5,BURN=5,SPARK=5,SNARE=3,SPIKES=9,MAXTRAPS=3;
const unit=(id,n,k,x,y,hp,pow,mv,foe)=>({id,n,k,x,y,hp,max:hp,pow,mv,foe,gone:0,tricked:0,guard:0,ench:"",left:0,tr:{},glory:0,lives:0});
const fresh=()=>({roar:3,turn:1,lost:0,traps:[],ev:null,u:[
unit("orsa","Orsa","axe",2,3,28,10,4,0),unit("wick","Wick","trap",1,4,20,5,5,0),unit("vey","Vey","staff",1,2,18,4,4,0),unit("moth","Moth","hex",0,3,18,4,4,0),
unit("spear","Spear","lance",6,2,24,10,4,1),unit("brute","Brute","axe",6,4,30,13,3,1),unit("cap","Captain","crest",7,3,28,12,4,1),unit("arch","Archer","bow",7,1,18,9,3,1)]});
const live=(s,f)=>s.u.filter(u=>u.hp>0&&(f===undefined||u.foe==f)),at=(s,x,y)=>s.u.find(u=>u.hp>0&&u.x==x&&u.y==y),who=(s,i)=>s.u.find(u=>u.id==i),trapAt=(s,x,y)=>s.traps.find(t=>t.x==x&&t.y==y);
const wall=(x,y)=>x<0||y<0||x>=W||y>=H||PIL.includes(x+","+y),gap=(a,b)=>Math.abs(a.x-b.x)+Math.abs(a.y-b.y),clone=o=>JSON.parse(JSON.stringify(o));
const over=s=>!live(s,0).length||!live(s,1).length,cheer=(s,n)=>s.roar=Math.max(0,Math.min(10,s.roar+n));
// One thing the player sees: the board as it is now, numbers that pop up, and a sentence.
const show=(s,text,pops=[])=>{if(s.ev)s.ev.push({s:clone({...s,ev:null}),text,pops})};
function reach(s,u,mv=u.mv){const m={[u.x+","+u.y]:{n:0,p:null}},q=[[u.x,u.y]];while(q.length){const[x,y]=q.shift(),n=m[x+","+y].n;if(n<mv)for(const[a,b]of DIR){const X=x+a,Y=y+b,k=X+","+Y,o=at(s,X,Y);if(k in m||wall(X,Y)||(o&&o.foe!=u.foe))continue;m[k]={n:n+1,p:x+","+y};q.push([X,Y])}}return m}
const stops=(s,u,m)=>Object.keys(m).filter(k=>{const[x,y]=k.split(",").map(Number),o=at(s,x,y);return!o||o==u});

// ---- Troubles. Three different ones on a rival and they come undone. ----
const TROUBLES={held:"held",burning:"burning",frozen:"frozen",shocked:"shocked",cracked:"cracked",blinded:"blinded",lured:"lured"};
const count=u=>Object.keys(u.tr).length;
const credit=(s,id,n)=>{const u=who(s,id);if(u)u.glory+=n};
// Damage by one of yours to a rival. Returns the sentence; pushes the numbers.
function harm(s,by,b,d,pops){if(b.hp<1)return"";if(b.tr.cracked){credit(s,b.tr.cracked.by,Math.min(CRACK,b.hp));d+=CRACK;credit(s,by,Math.max(0,Math.min(d,b.hp)-CRACK))}else credit(s,by,Math.min(d,b.hp));b.hp=Math.max(0,b.hp-d);pops.push([b.id,"-"+d]);if(b.hp<1){b.tr={};cheer(s,1);return` ${b.n} takes ${d} and is down.`}return` ${b.n} takes ${d}.`}
function trouble(s,by,b,k,pops){if(b.hp<1)return"";b.tr[k]={by,t:2};let t=` ${b.n} is ${TROUBLES[k]}.`;if(count(b)>2){const team=[...new Set(Object.values(b.tr).map(q=>q.by))];b.tr={};const d=Math.min(UNDO,b.hp);b.hp-=d;for(const id of team)credit(s,id,Math.round(d/team.length));cheer(s,2);pops.push([b.id,"Undone! -"+UNDO]);t+=` That makes three: ${b.n} comes undone for ${UNDO}`+(b.hp<1?" and is down.":".");if(b.hp<1)cheer(s,1)}return t}
function element(s,by,b,k,pops){let t="";if(k=="fire")t=trouble(s,by,b,"burning",pops);if(k=="frost")t=trouble(s,by,b,"frozen",pops);if(k=="spark"){t=trouble(s,by,b,"shocked",pops);const o=live(s,1).filter(f=>f!=b&&gap(f,b)<3).sort((p,q)=>gap(p,b)-gap(q,b)||p.hp-q.hp)[0];if(o)t+=" It jumps."+harm(s,by,o,SPARK,pops)+trouble(s,by,o,"shocked",pops)}return t}

// ---- What your fighters can do. to = a unit or a tile. ----
const KIT={axe:["hit","brace"],trap:["snare","spikes","hit","brace"],staff:["fire","frost","spark","hit","brace"],hex:["crack","blind","lure","hit","brace"]};
const ACT={hit:["Hit","Hit a neighbor."],brace:["Brace","Take half until your next turn."],
snare:["Snare","Set it within 3 tiles. The first rival to step there takes 3, stops dead, and is held."],spikes:["Spikes","Set them within 3 tiles. The first rival to step there takes 9 and keeps going."],
fire:["Fire","On a friend's weapon for 2 hits, or on a trap. Burning costs 5 health a turn."],frost:["Frost","On a friend's weapon for 2 hits, or on a trap. Frozen rivals can't move next turn."],spark:["Spark","On a friend's weapon for 2 hits, or on a trap. Shocks, and jumps to another rival nearby for 5."],
crack:["Crack","A rival within 3 takes 5 more from everything."],blind:["Blind","A rival within 3 hits for half."],lure:["Lure","A rival within 3 must chase Moth."]};
function aims(s,a,k){if(a.tricked&&k!="hit"&&k!="brace")return[];if(k=="brace")return[a];if(k=="hit")return live(s,1).filter(b=>gap(a,b)==1);
if(k=="crack"||k=="blind"||k=="lure")return live(s,1).filter(b=>gap(a,b)<4);
if(k=="snare"||k=="spikes"){const o=[];if(s.traps.length<MAXTRAPS)for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(!wall(x,y)&&!at(s,x,y)&&!trapAt(s,x,y)&&gap(a,{x,y})<4)o.push({x,y});return o}
return[...live(s,0).filter(b=>gap(a,b)<4),...s.traps.filter(t=>gap(a,t)<4)]}
function act(s,a,k,to){const pops=[];let t="";if(k=="hit"||k=="brace")a.gone=1;else a.tricked=1;
if(k=="brace"){a.guard=1;t=`${a.n} braces.`}
else if(k=="hit"){t=`${a.n} hits.`+harm(s,a.id,to,a.pow,pops);if(a.left){const by=a.by,e=a.ench;if(!--a.left)a.ench="";if(to.hp>0||e=="spark")t+=element(s,by,to,e,pops)}}
else if(k=="snare"||k=="spikes"){s.traps.push({x:to.x,y:to.y,k,ench:"",by:a.id});t=`${a.n} hides ${k=="snare"?"a snare":"spikes"} in the sand.`}
else if(to.id){if(to.foe)t=`${a.n} hexes ${to.n}.`+trouble(s,a.id,to,{crack:"cracked",blind:"blinded",lure:"lured"}[k],pops);else{to.ench=k;to.left=2;to.by=a.id;t=`${a.n} puts ${k} on ${to==a?"their own":to.n+"'s"} weapon for 2 hits.`}}
else{to.ench=k;to.eby=a.id;t=`${a.n} puts ${k} on the ${to.k=="snare"?"snare":"spikes"}. It will go off all around.`}
show(s,t,pops)}

// ---- Rivals. They walk the shortest road to the nearest of you, and never notice traps. ----
const range=r=>r.k=="bow"?2:1;
function road(s,r){const lured=r.tr.lured&&who(s,"moth");let foes=live(s,0);if(lured&&lured.hp>0)foes=[lured];if(!foes.length)return{path:[],t:null};
if(r.tr.frozen){const t=foes.filter(p=>gap(p,r)==range(r))[0];return{path:[[r.x,r.y]],t:t||null}}
const m=reach(s,r,30),ok=stops(s,r,m);let best=null;for(const p of foes)for(const k of ok){const[x,y]=k.split(",").map(Number);if(gap({x,y},p)!=range(r))continue;const c=m[k].n*100+p.hp;if(!best||c<best.c)best={c,k,p}}
let end=best&&best.k;if(!end){const p=foes.slice().sort((a,b)=>gap(a,r)-gap(b,r))[0];end=ok.sort((a,b)=>gap({x:+a[0],y:+a[2]},p)-gap({x:+b[0],y:+b[2]},p))[0]}
const path=[];for(let k=end;k;k=m[k].p)path.unshift(k.split(",").map(Number));let cut=path.slice(0,r.mv+1);while(cut.length>1&&at(s,...cut[cut.length-1])&&at(s,...cut[cut.length-1])!=r)cut.pop();return{path:cut,t:best&&cut.length==path.length?best.p:null}}
function spring(s,r,t){s.traps=s.traps.filter(q=>q!=t);const pops=[];cheer(s,1);let m=`${r.n} steps on the ${t.k=="snare"?"snare":"spikes"}!`+harm(s,t.by,r,t.k=="snare"?SNARE:SPIKES,pops);const near=t.ench?[r,...live(s,1).filter(f=>f!=r&&gap(f,r)==1)]:[];if(t.k=="snare")m+=trouble(s,t.by,r,"held",pops);for(const f of near)m+=element(s,t.eby,f,t.ench,pops);show(s,m,pops);return t.k=="snare"}
function rivals(s){for(const r of s.u.filter(u=>u.foe)){if(r.hp<1||over(s))continue;delete r.tr.held;
if(r.tr.burning){const pops=[],m=`${r.n} burns.`+harm(s,r.tr.burning.by,r,BURN,pops);show(s,m,pops);if(r.hp<1)continue}
const{path,t}=road(s,r);let stop=0;for(const[x,y]of path.slice(1)){r.x=x;r.y=y;const q=trapAt(s,x,y);if(q&&(spring(s,r,q)||r.hp<1||r.tr.frozen)){stop=1;break}}
if(stop||r.hp<1)continue;if(r.tr.frozen){r.tr.frozen.used=1;if(!t)show(s,`${r.n} is frozen in place.`)}
if(t&&gap(t,r)==range(r)){let d=r.pow;if(r.tr.blinded)d=Math.ceil(d/2);if(t.guard)d=Math.ceil(d/2);if(r.tr.blinded)credit(s,r.tr.blinded.by,r.pow-Math.ceil(r.pow/2));t.hp=Math.max(0,t.hp-d);let m=`${r.n} hits ${t.n} for ${d}.`;if(t.hp<1){t.lives=s.roar>4?1:0;if(!t.lives)s.lost++;m+=t.lives?` ${t.n} falls, but the crowd lets them live.`:` ${t.n} falls, and the crowd is too quiet. They die.`}show(s,m,[[t.id,"-"+d]])}else if(path.length>1)show(s,`${r.n} closes in.`)}
if(over(s))return;for(const r of live(s,1))for(const k in r.tr)if(k!="held"&&--r.tr[k].t<1||(k=="frozen"&&r.tr[k].used))delete r.tr[k];
s.turn++;cheer(s,-1);for(const u of s.u){u.gone=0;u.tricked=0;u.guard=0}}
