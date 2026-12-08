// Auditoria independente do 4I5 (Node.js; sem dependencias).
// Executar: node validacao_4I5.js CAMINHO_DA_INSTANCIA
'use strict';
const fs = require('node:fs');
const file = process.argv[2];
if (!file) { console.error('Uso: node validacao_4I5.js CAMINHO_DA_INSTANCIA'); process.exit(2); }
const raw = fs.readFileSync(file, 'utf8').trim().split(/\s+/);
if (raw.some(x=>!/^\d+$/.test(x))) throw Error('Token invalido');
const t=raw.map(Number), [n,m,C]=t;
if(n<=0||t.length!==3+2*n+2*m||t.some(x=>!Number.isSafeInteger(x)))throw Error('Cabecalho ou tamanho invalido');
const p=t.slice(3,3+n),w=t.slice(3+n,3+2*n),A=Array.from({length:n},()=>new Uint8Array(n));
for(let k=3+2*n;k<t.length;k+=2){const a=t[k]-1,b=t[k+1]-1;if(a<0||b<0||a>=n||b>=n||a===b||A[a][b])throw Error('Aresta invalida ou duplicada');A[a][b]=A[b][a]=1;}
const ids=Array.from({length:n},(_,i)=>i),order=ids.filter(i=>p[i]>0);
// Emula a ordenacao introsort da libstdc++ para reproduzir os empates
// do codigo original. Para 4I5, checksum conferido com std::sort/GCC 14.2.
const lt=(a,b)=>p[a]>p[b]||(p[a]===p[b]&&w[a]<w[b]);
function swap(a,b){[order[a],order[b]]=[order[b],order[a]];}
function med(res,a,b,c){if(lt(order[a],order[b])){if(lt(order[b],order[c]))swap(res,b);else if(lt(order[a],order[c]))swap(res,c);else swap(res,a);}else if(lt(order[a],order[c]))swap(res,a);else if(lt(order[b],order[c]))swap(res,c);else swap(res,b);}
function intro(l,h,depth){while(h-l>16){if(!depth)throw Error('Limite de profundidade do introsort; emulacao nao cobre este caso');depth--;med(l,l+1,l+Math.floor((h-l)/2),h-1);let a=l+1,b=h;for(;;){while(lt(order[a],order[l]))a++;b--;while(lt(order[l],order[b]))b--;if(a>=b)break;swap(a,b);a++;}intro(a,h,depth);h=a;}}
if(order.length)intro(0,order.length,2*Math.floor(Math.log2(order.length)));
for(let i=1;i<order.length;i++){const v=order[i];let j=i;while(j>0&&lt(v,order[j-1])){order[j]=order[j-1];j--;}order[j]=v;}
let checksum=2166136261;for(const i of order)checksum=Math.imul(checksum^i,16777619)>>>0;
const sum=(s,v)=>s.reduce((z,i)=>z+v[i],0);
function verify(s){const conflicts=s.reduce((z,a,i)=>z+s.slice(i+1).filter(b=>A[a][b]).length,0);const weight=sum(s,w);if(conflicts||weight>C||new Set(s).size!==s.length)throw Error('Solucao inviavel');return {items:s.map(i=>i+1),count:s.length,profit:sum(s,p),weight,conflicts};}
function fill(s,o=order){s=s.slice();let W=sum(s,w);const chosen=new Uint8Array(n),blocked=new Uint8Array(n);for(const a of s){chosen[a]=1;for(let b=0;b<n;b++)if(A[a][b])blocked[b]=1;}for(const i of o)if(!chosen[i]&&!blocked[i]&&p[i]>0&&W+w[i]<=C){s.push(i);chosen[i]=1;W+=w[i];for(let b=0;b<n;b++)if(A[i][b])blocked[b]=1;}return s.sort((a,b)=>a-b);}
// VND independente, com a mesma ordem de vizinhancas e First Improvement.
function vnd(s){s=s.slice();for(;;){const W=sum(s,w),chosen=new Uint8Array(n),cc=new Uint16Array(n);for(const i of s){chosen[i]=1;for(let u=0;u<n;u++)cc[u]+=A[i][u];}let rem=[],add=[];
for(let u=0;u<n;u++)if(!chosen[u]&&p[u]>0&&cc[u]===0&&W+w[u]<=C){add=[u];break;}
if(!add.length){outer:for(const i of s)for(let u=0;u<n;u++)if(!chosen[u]&&p[u]>p[i]&&cc[u]===A[i][u]&&W-w[i]+w[u]<=C){rem=[i];add=[u];break outer;}}
if(!add.length){outer:for(let a=0;a<s.length;a++)for(let b=a+1;b<s.length;b++){const i=s[a],j=s[b];for(let u=0;u<n;u++)if(!chosen[u]&&p[u]>p[i]+p[j]&&cc[u]===A[i][u]+A[j][u]&&W-w[i]-w[j]+w[u]<=C){rem=[i,j];add=[u];break outer;}}}
if(!add.length){outer:for(const i of s){const cand=ids.filter(u=>!chosen[u]&&cc[u]===A[i][u]&&W-w[i]+w[u]<=C);for(let a=0;a<cand.length;a++)for(let b=a+1;b<cand.length;b++){const u=cand[a],v=cand[b];if(p[u]+p[v]>p[i]&&!A[u][v]&&W-w[i]+w[u]+w[v]<=C){rem=[i];add=[u,v];break outer;}}}}
if(!add.length)return s;s=s.filter(i=>!rem.includes(i)).concat(add).sort((a,b)=>a-b);}}
const g=fill([]),s=vnd(g),key=s.join(','),P0=sum(s,p),q=Math.min(4,s.length);
const histogram=Array(s.length+1).fill(0);for(const i of ids)if(!s.includes(i))histogram[s.reduce((z,j)=>z+A[i][j],0)]++;
const stats={n:0,unchangedRepair:0,unchangedVND:0,strictGain:0,equalDifferent:0,lower:0,maxProfit:null};
function examine(rm){const repaired=fill(s.filter(i=>!rm.includes(i))),z=vnd(repaired);verify(repaired);verify(z);stats.n++;stats.unchangedRepair+=+(repaired.join(',')===key);stats.unchangedVND+=+(z.join(',')===key);const P=sum(z,p);if(P>P0)stats.strictGain++;else if(P===P0&&z.join(',')!==key)stats.equalDifferent++;else if(P<P0)stats.lower++;stats.maxProfit=stats.maxProfit===null?P:Math.max(stats.maxProfit,P);}
function combinations(pos,rm){if(rm.length===q){examine(rm);return;}for(let j=pos;j<=s.length-(q-rm.length);j++)combinations(j+1,rm.concat(s[j]));}
combinations(0,[]);
// Diagnostico exploratorio separado: 2500 construcoes diversificadas + VND.
let state=162;function rand(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;}
let best=[],bestAt=0;for(let k=0;k<2500;k++){const score=ids.map(i=>p[i]*(0.3+0.7*rand()));const o=ids.slice().sort((a,b)=>score[b]-score[a]);const z=vnd(fill([],o));verify(z);if(sum(z,p)>sum(best,p)){best=z;bestAt=k+1;}}
console.log(JSON.stringify({instance:file,header:{n,m,C,density:2*m/n/(n-1),pMinusWAll:p.every((x,i)=>x===w[i]+10)},orderChecksum:checksum,greedy:verify(g),vnd:verify(s),conflictHistogram:histogram,perturbation:stats,multistart:{runs:2500,seed:162,bestAt,...verify(best)}},null,2));
