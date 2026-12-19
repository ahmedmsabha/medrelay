// Redraw the article charts: node scripts/article/charts.js gaza_map/site/data/data.json docs/article
const { chromium } = require('playwright'); const fs=require('fs');
const d=JSON.parse(fs.readFileSync(process.argv[2])); const M=d.months;
const ser=(dis,l)=>Object.fromEntries(d.monthly[dis][l].map(x=>[M[x[0]],x[3]]));
const cons=l=>Object.fromEntries(d.monthly.ari[l].map(x=>[M[x[0]],x[2]]));
const range=(a,b)=>M.filter(m=>m>=a&&m<=b);
const C1='#257de0',C2='#f47230';
const MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const lab=m=>MN[+m.slice(5)-1]+(m.slice(5)==='01'||true? " ’"+m.slice(2,4):'');
function chart({title,sub,months,series,ymax,yfmt=v=>v,unit,note}){
  const W=1060,H=580,L=70,R=240,T=135,B=80,pw=W-L-R,ph=H-T-B;
  const x=i=>L+i*pw/(months.length-1), y=v=>T+ph-v/ymax*ph;
  let s=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" font-family="Inter,Arial,sans-serif"><rect width="${W}" height="${H}" fill="#fff"/>`;
  s+=`<text x="${L-40}" y="44" font-size="26" font-weight="700" fill="#191919">${title}</text><text x="${L-40}" y="76" font-size="17" fill="#666">${sub}</text>`;
  for(let k=0;k<=4;k++){const v=ymax*k/4;s+=`<line x1="${L}" x2="${L+pw}" y1="${y(v)}" y2="${y(v)}" stroke="#e6e6e6"/><text x="${L-10}" y="${y(v)+5}" font-size="14" fill="#666" text-anchor="end">${yfmt(v)}</text>`;}
  const step=Math.ceil(months.length/12);
  months.forEach((m,i)=>{if(i%step===0)s+=`<text x="${x(i)}" y="${T+ph+26}" font-size="14" fill="#666" text-anchor="middle">${MN[+m.slice(5)-1]}</text>`;
    if(m.slice(5)==='01'||i===0)s+=`<text x="${x(i)}" y="${T+ph+46}" font-size="14" font-weight="600" fill="#191919" text-anchor="middle">${m.slice(0,4)}</text>`;});
  series.forEach(se=>{let pts=months.map((m,i)=>se.v[m]==null?null:[x(i),y(se.v[m])]);
    let dstr='';let pen=false;pts.forEach(p=>{if(!p){pen=false;return;}dstr+=(pen?'L':'M')+p[0]+','+p[1];pen=true;});
    s+=`<path d="${dstr}" fill="none" stroke="${se.c}" stroke-width="3" stroke-linejoin="round"/>`;
    pts.forEach(p=>{if(p)s+=`<circle cx="${p[0]}" cy="${p[1]}" r="4.5" fill="${se.c}" stroke="#fff" stroke-width="2"/>`;});
    const last=[...pts].reverse().find(p=>p);s+=`<text x="${last[0]+12}" y="${last[1]+5+(se.dy||0)}" font-size="16" font-weight="600" fill="#191919">${se.n}</text>`;
    (se.ann||[]).forEach(([m,t,dy])=>{const i=months.indexOf(m);s+=`<text x="${x(i)}" y="${y(se.v[m])+(dy||-14)}" font-size="14" fill="#191919" text-anchor="middle">${t}</text>`;});
  });
  // legend
  series.forEach((se,i)=>{s+=`<rect x="${L-40+i*280}" y="98" width="18" height="4" fill="${se.c}"/><text x="${L-40+i*280+26}" y="104" font-size="14" fill="#191919">${se.n}</text>`;});
  s+=`<text x="${L-40}" y="${H-14}" font-size="12" fill="#666">${note}</text></svg>`;return s;}
const src='Source: WHO / Palestinian MoH EWARS (public dashboard), to epi week 45 of 2026. Rates are a proxy, not incidence.';
const m1=range('2025-01','2026-10');
const c1=chart({title:'Respiratory infections rise in winter; watery diarrhoea rises in summer',sub:'Gaza Strip, suspected cases per 1,000 consultations, by month',months:m1,ymax:200,
 series:[{n:'Respiratory (ARI)',c:C1,v:ser('ari','strip'),ann:[['2026-01','176.7']]},{n:'Watery diarrhoea',c:C2,v:ser('awd','strip'),ann:[['2025-07','63.9 (Jul)'],['2025-11','72.0 (Nov)'],['2026-06','49.6 (Jun)']]}],note:src});
const m2=range('2025-10','2026-11');
const c2=chart({title:'Impetigo followed scabies by about three months',sub:'Gaza Strip, suspected cases per 1,000 consultations, by month (both added to the system mid-2025)',months:m2,ymax:50,
 series:[{n:'Scabies and lice',c:C1,v:ser('ectoparasitic','strip'),ann:[['2026-06','44.3 (Jun)']]},{n:'Impetigo',c:C2,v:ser('impetigo','strip'),ann:[['2026-08','24.3 (Aug)']]}],note:src});
const m3=range('2025-05','2026-02'); const G=['gaza','north_gaza','deir_al_balah','khan_yunis','rafah'];
const share=(ls)=>Object.fromEntries(m3.map(m=>{const t=G.reduce((a,l)=>a+(cons(l)[m]||0),0);return [m,100*ls.reduce((a,l)=>a+(cons(l)[m]||0),0)/t];}));
const sg=share(['gaza']), sdk=share(['deir_al_balah','khan_yunis']);
const r=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k,Math.round(v)]));
const c3=chart({title:'Where people sought care moved south, then back',sub:'Share of all reported consultations in the Gaza Strip, by governorate, %',months:m3,ymax:100,yfmt:v=>v+'%',
 series:[{n:'Deir al-Balah + Khan Yunis',c:C1,v:r(sdk),ann:[['2025-10','94%']]},{n:'Gaza governorate',c:C2,v:r(sg),ann:[['2025-07','37%'],['2025-10','5%',24],['2025-12','26%']]}],note:'Source: WHO / Palestinian MoH EWARS (public dashboard). Consultations at reporting facilities only.'});
console.log(JSON.stringify({sg:r(sg),sdk:r(sdk)}));
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});
 for(const [n,svg] of [['chart1-seasons',c1],['chart2-scabies-impetigo',c2],['chart3-consultation-share',c3]]){
  await p.setContent(`<body style="margin:0">${svg}</body>`);await p.locator('svg').screenshot({path:`${process.argv[3]}/${n}.png`});}
 await b.close();})();
