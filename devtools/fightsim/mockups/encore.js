// Copied unchanged from the stored Encore mockup (between RULES-START and RULES-END). Don't edit.
const W=8,H=7,PIL=["3,1","4,5","0,0","7,0","0,6","7,6"],BEATS={sword:"axe",axe:"lance",lance:"sword"},COST=3;
const mk=(id,n,k,x,y,hp,pow,def,skl,mv,foe)=>({id,n,k,x,y,hp,max:hp,pow,def,skl,mv,foe,gone:0,ans:1,off:0,br:0});
const fresh=()=>({roar:3,round:1,enc:0,hits:0,log:[],u:[
mk("orsa","Orsa","axe",2,4,27,15,6,5,4,0),mk("kesh","Kesh","sword",2,2,22,13,4,9,5,0),mk("sen","Sen","bow",1,3,18,12,3,8,4,0),
mk("spear","Spear","lance",5,2,20,14,4,5,4,1),mk("brute","Brute","axe",5,4,23,16,4,3,4,1),mk("cap","Captain","sword",6,3,22,14,4,7,5,1),mk("arch","Archer","bow",6,5,15,13,2,6,4,1)]});
const live=(s,f)=>s.u.filter(u=>u.hp>0&&(f===undefined||u.foe==f)),who=(s,i)=>s.u.find(u=>u.id==i),at=(s,x,y)=>s.u.find(u=>u.hp>0&&u.x==x&&u.y==y);
const wall=(x,y)=>x<0||y<0||x>=W||y>=H||PIL.includes(x+","+y),gap=(a,b)=>Math.abs(a.x-b.x)+Math.abs(a.y-b.y),inR=(a,b)=>gap(a,b)==(a.k=="bow"?2:1);
const DIR=[[1,0],[-1,0],[0,1],[0,-1]];
function reach(s,u,mv=u.mv){const m={[u.x+","+u.y]:0},q=[[u.x,u.y]];while(q.length){const[x,y]=q.shift(),n=m[x+","+y];if(n<mv)for(const[a,b]of DIR){const X=x+a,Y=y+b,k=X+","+Y,o=at(s,X,Y);if(k in m||wall(X,Y)||(o&&o.foe!=u.foe))continue;m[k]=n+1;q.push([X,Y])}}for(const k in m){const[x,y]=k.split(","),o=at(s,+x,+y);if(o&&o!=u)delete m[k]}return m}
const caught=(s,b)=>[[1,0],[0,1]].some(([x,y])=>{const p=at(s,b.x+x,b.y+y),q=at(s,b.x-x,b.y-y);return p&&q&&p.foe!=b.foe&&q.foe!=b.foe});
function cast(s,a,b){const crit=!!b.off,full=Math.max(1,a.pow-b.def),pct=crit?100:Math.max(20,Math.min(100,65+5*(a.skl-b.skl)));let dmg=crit?full*2:full,graze=Math.ceil(full/2);if(b.br){dmg=Math.ceil(dmg/2);graze=Math.ceil(graze/2)}
return{crit,dmg,graze,pct,trip:!crit&&!b.br&&(BEATS[a.k]==b.k?"weapon":caught(s,b)?"caught":"")}}
function blow(s,a,b,rnd,reply){const c=cast(s,a,b),solid=rnd()*100<c.pct,d=solid?c.dmg:c.graze;b.hp=Math.max(0,b.hp-d);const e={a:a.id,b:b.id,d,crit:c.crit,solid,reply,trip:0,roar:0};if(c.crit)b.off=0;b.br=0;if(b.hp>0&&solid&&c.trip)b.off=e.trip=1;
if(!a.foe){if(c.crit)e.roar++;if(b.hp<1&&!reply)e.roar++;s.roar=Math.min(10,s.roar+e.roar)}if(b.hp<1&&!b.foe)e.lives=s.roar>=5;return e}
const answers=(a,b)=>b.hp>0&&b.ans&&!b.off&&inR(b,a);
function strike(s,a,b,rnd){const ev=[blow(s,a,b,rnd,0)];if(!a.foe)s.hits=1;if(answers(a,b)){b.ans=0;ev.push(blow(s,b,a,rnd,1))}return ev}
const begin=u=>{u.off=0;u.br=0},done=u=>{u.gone=1};
function think(s,u){const o={x:u.x,y:u.y,off:u.off,br:u.br};begin(u);let best={v:-1e9};const m=reach(s,u);for(const k in m){[u.x,u.y]=k.split(",").map(Number);const danger=live(s,1-u.foe).reduce((t,e)=>t+(gap(e,u)<=e.mv+(e.k=="bow"?2:1)?1:0),0);
for(const t of live(s,1-u.foe)){if(!inR(u,t))continue;const c=cast(s,u,t),ex=(c.pct*c.dmg+(100-c.pct)*c.graze)/100;let v=20+ex+(c.dmg>=t.hp?15*c.pct/100:0)+(c.trip?5*c.pct/100:0)+(c.crit?6:0)-danger*.6;if(!(c.trip&&c.pct>60)&&c.graze<t.hp&&t.ans&&!t.off&&inR(t,u)){const r=cast(s,t,u);v-=r.dmg*.6+(r.dmg>=u.hp?12:0)}if(v>best.v)best={v,x:u.x,y:u.y,t:t.id}}
const near=Math.min(...live(s,1-u.foe).map(e=>gap(e,u)));const v=-near-danger*.3;if(v>best.v)best={v,x:u.x,y:u.y,t:null}}Object.assign(u,o);return best}
