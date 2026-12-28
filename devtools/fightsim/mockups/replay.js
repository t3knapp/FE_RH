// Plays fights handed over by test_mockups.py with the mockups' own rules, and prints how each one ended.
const fs = require("fs"), path = require("path");
const read = f => fs.readFileSync(path.join(__dirname, f), "utf8");
const jobs = JSON.parse(fs.readFileSync(0, "utf8"));

// Same rounding as fight.py, so equal moves tie on both sides.
const encoreRules = read("encore.js").replace("if(v>best.v)best={v,x:u.x,y:u.y,t:t.id}", "v=Math.round(v*1e6)/1e6;if(v>best.v)best={v,x:u.x,y:u.y,t:t.id}");

const encore = new Function("job", encoreRules + `
let i=0;const rnd=()=>job.dice[i++];
const s={roar:3,round:1,hits:0,u:job.units.map((q,j)=>mk("u"+j,"",q[0],q[7],q[8],q[1],q[2],q[3],q[4],q[5],q[6]?1:0))};
let lost=0,saved=0;
const over=()=>!live(s,0).length||!live(s,1).length;
const end=()=>[live(s,0).length>0&&!live(s,1).length,lost,saved,s.round,s.roar];
const pick=l=>l.map(u=>({u,b:think(s,u)})).sort((a,b)=>b.b.v-a.b.v)[0];
const act=(u,b)=>{begin(u);u.x=b.x;u.y=b.y;if(b.t){for(const e of strike(s,u,who(s,b.t),rnd))if("lives" in e)e.lives?saved++:lost++}else u.br=1;done(u)};
for(;;){
  for(const foe of [0,1]){
    for(;;){const l=live(s,foe).filter(u=>!u.gone);if(!l.length||over())break;const{u,b}=pick(l);act(u,b)}
    if(over())return end();
    if(!foe&&job.encore&&s.roar>=COST){const{u,b}=pick(live(s,0));if(b.t){s.roar-=COST;act(u,b)}if(over())return end()}
  }
  if(s.round>=20)return end();
  s.round++;s.roar=Math.max(0,s.roar-1-(s.hits?0:1));s.hits=0;for(const u of s.u){u.gone=0;u.ans=1}
}`);

const kinds = {bruiser: "axe", plain: "axe", trapper: "trap", enchanter: "staff", hexer: "hex", captain: "crest"};
const tricks = new Function("job", "kinds", read("tricks.js") + `
const s={roar:3,turn:1,lost:0,traps:[],ev:null,u:job.units.map((q,i)=>unit(q[0]=="hexer"?"moth":"u"+i,"n"+i,kinds[q[0]]||q[0],q[4]%8,q[4]>>3,q[1],q[2],q[3],q[5]?1:0))};
return job.turns.map(turn=>{
  for(const [i,p,k,onUnit,to] of turn){
    const a=s.u[i];a.x=p%8;a.y=p>>3;
    const t=onUnit?s.u[to]:to==null?a:trapAt(s,to%8,to>>3)||{x:to%8,y:to>>3};
    if(!aims(s,a,k).some(q=>q===t||(q.x==t.x&&q.y==t.y)))return "not allowed: "+k;
    act(s,a,k,t);
  }
  if(!over(s))rivals(s);
  return [s.roar,s.turn,s.lost,s.traps.map(t=>[t.x+t.y*8,t.k,t.ench]).sort((a,b)=>a[0]-b[0]),
    s.u.map(u=>[u.hp,u.hp>0?u.x+u.y*8:-1,u.left,u.ench,Object.keys(u.tr).sort(),u.foe?0:u.glory])];
})`);

console.log(JSON.stringify(jobs.map(j => j.set == "encore" ? encore(j) : tricks(j, kinds))));
