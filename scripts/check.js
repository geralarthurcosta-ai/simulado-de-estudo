// Confere o banco (e o podcast): node check.js <pasta_do_curso>
const fs=require("fs"),path=require("path"),d=process.argv[2];
eval(fs.readFileSync(path.join(d,"banco.js"),"utf8")+";global.B=P1");
const pf=path.join(d,"podcast.json"),POD=fs.existsSync(pf)?JSON.parse(fs.readFileSync(pf,"utf8")):[];
const err=[],ids=new Set(),temas=new Set(B.map(x=>x.tm));
for(const x of B){
  if(ids.has(x.id))err.push(`id repetido: ${x.id}`);ids.add(x.id);
  for(const k of ["id","tm","q","o","e","s","d"])if(x[k]===undefined)err.push(`${x.id}: falta ${k}`);
  if(new Set(x.o).size!==x.o.length)err.push(`${x.id}: alternativas iguais`);
  const L=x.o.map(o=>o.length),m=Math.max(...L.slice(1));
  if(L[0]>m*1.1&&L[0]>12)err.push(`${x.id}: certa ${(L[0]/m).toFixed(2)}x mais longa`);
}
POD.forEach((s,k)=>{if(!temas.has(s.tm))err.push(`podcast ${k}: tema "${s.tm}" não existe no banco`);if(!s.t||!s.p?.length)err.push(`podcast ${k}: falta t ou p`)});
const tf=path.join(d,"treino.json"),TRE=fs.existsSync(tf)?JSON.parse(fs.readFileSync(tf,"utf8")):{};
const tre=Object.entries(TRE).flatMap(([g,a])=>a.map(x=>({...x,g})));
for(const x of tre){const n=`treino ${x.id||"?"}`;
  if(!x.id||ids.has(x.id))err.push(`${n}: id ausente ou repetido`);ids.add(x.id);
  if(!x.tm||!x.e||!x.s)err.push(`${n}: falta tm, e ou s`);
  if(x.g==="ordene"&&!(x.i?.length>=3))err.push(`${n}: ordene precisa de 3 itens ou mais`);
  if(x.g==="classifique"&&(!(x.c?.length>=2)||x.i.some(([t,c])=>!t||!(c in x.c))))err.push(`${n}: categoria inválida`);
  if(x.g==="pares"&&(!(x.p?.length>=3)||new Set(x.p.map(p=>p[1])).size!==x.p.length))err.push(`${n}: pares precisam de 3+ e lados direitos distintos`);
  if(x.g==="pode"&&typeof x.r!=="boolean")err.push(`${n}: r precisa ser true ou false`);
  if(!["ordene","classifique","pares","pode"].includes(x.g))err.push(`${n}: jogo desconhecido "${x.g}"`);}
const af=path.join(d,"podaudio.json");if(fs.existsSync(af)){const A=JSON.parse(fs.readFileSync(af,"utf8"));
  const fr=p=>p.match(/[^.!?]+[.!?]+["”)]*\s*|[^.!?]+$/g)||[p];
  if(A.secs.length!==POD.length||A.secs.some((a,k)=>a.t!==POD[k].t||a.u.length!==1+POD[k].p.flatMap(fr).length))err.push("podaudio.json não bate com o podcast.json: rode o podaudio.py de novo")}
// cartas do kit (vão junto quando há treino): campos, raridade e figurinos que o molde sabe desenhar
if(tre.length){const A=path.join(__dirname,"..","assets"),C=JSON.parse(fs.readFileSync(path.join(A,"cartas.json"),"utf8")),
  fig=new Set([...fs.readFileSync(path.join(A,"molde.html"),"utf8").split("FIG={")[1].split("};")[0].matchAll(/^\s+(\w+):/gm)].map(m=>m[1]));
  C.forEach((c,k)=>{const n=`carta ${c.id||k}`;if(["id","nome","esp","sci","cred","img"].some(f=>!c[f]))err.push(`${n}: falta campo`);
    if(!["comum","incomum","rara","epica","lendaria"].includes(c.rar))err.push(`${n}: raridade "${c.rar}"`);if(!(c.v>=0&&c.v<=120))err.push(`${n}: recorte v fora de 0 a 120`);
    c.a?.length?c.a.forEach(f=>fig.has(f[0])||err.push(`${n}: figurino "${f[0]}" não existe`)):err.push(`${n}: sem figurino`)});
  if(new Set(C.map(c=>c.id)).size!==C.length)err.push("cartas: id repetido")}
const txt=JSON.stringify(B)+JSON.stringify(POD)+JSON.stringify(TRE);if(txt.includes("—"))err.push("há travessão (—) no texto");
const c={};B.forEach(x=>c[x.tm]=(c[x.tm]||0)+1);
console.log(`${B.length} questões, ${POD.length} trechos de podcast, ${tre.length} desafios de treino`,c);
console.log(err.length?err.join("\n"):"OK");process.exitCode=err.length?1:0;
