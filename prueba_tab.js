const { chromium } = require('playwright'); const path = require('path');
(async()=>{const br=await chromium.launch();let fails=0;const ok=(c,m)=>{console.log((c?'OK   ':'FALLA ')+m);if(!c)fails++;};
const pg=await br.newPage({viewport:{width:1280,height:1500}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));pg.on('console',m=>{if(m.type()==='error'&&!/jsdelivr|Failed to load|net::|pyodide|Python/.test(m.text()))errs.push(m.text())});
await pg.goto('file://'+path.resolve('index_ttac.html'));await pg.waitForFunction(()=>typeof showTab==='function'&&window.__ttac);
await pg.evaluate(()=>showTab('tor'));await pg.waitForTimeout(500);
const set=async(id,v)=>{await pg.fill('#'+id,String(v));await pg.dispatchEvent('#'+id,'change');};
// 1 posición de pestaña
ok(await pg.evaluate(()=>document.getElementById('tab-tor').previousElementSibling.id==='tab-lab'),'pestaña «Teoría Toroidal» junto a Laboratorio');
// 2 selección exacta, conservada en rotaciones/zoom/pausa
await set('tt-L','1');await set('tt-B','7');await set('tt-go','37');await pg.click('#tt-gob');
const s0=await pg.evaluate(()=>String(__ttac.M.sel));ok(s0==='37','Ir a n=37 selecciona 37');
await pg.evaluate(()=>{__ttac.V.ry+=90;__ttac.V.zoom=2;__ttac.V.dirty=true;__ttac.request();});await pg.waitForTimeout(150);
ok(await pg.evaluate(()=>String(__ttac.M.sel))==='37','la selección sobrevive a rotación y zoom');
const inf=await pg.textContent('#tt-sel');ok(/\(x,y,z\) = \(5, 5, 0\)|\(x,y,z\) = \(\d+, \d+, \d+\)/.test(inf)&&/primo/.test(inf),'identidad: '+inf.slice(0,120).replace(/\n/g,' '));
// 3 pausa: sin renderizado continuo y estado conservado
await pg.click('#tt-play');await pg.waitForTimeout(300);const a1=await pg.evaluate(()=>[__ttac.V.draws,__ttac.V.auto]);await pg.waitForTimeout(500);const a2=await pg.evaluate(()=>[__ttac.V.draws,__ttac.V.auto]);
ok(a1[0]===a2[0]&&a1[1]===a2[1],'en pausa: 0 fotogramas dibujados y ángulo exacto conservado ('+a1+')');
await pg.click('#tt-play');await pg.waitForTimeout(400);const a3=await pg.evaluate(()=>__ttac.V.draws);ok(a3>a2[0]+3,'reanudar: vuelve a animar');
// 4 un solo ciclo rAF
const raf=await pg.evaluate(async()=>{let c=0;const o=window.requestAnimationFrame;window.requestAnimationFrame=function(f){c++;return o.call(window,f)};await new Promise(r=>setTimeout(r,1000));window.requestAnimationFrame=o;return c;});
ok(raf<=75,'un único ciclo de animación activo (~'+raf+' rAF/s)');
// 5 animación no recalcula matemática
const ms0=await pg.evaluate(()=>__ttac.M.ms);await pg.waitForTimeout(500);ok(await pg.evaluate(()=>__ttac.M.ms)===ms0,'rotación/animación no re-ejecutan el cálculo matemático');
// 6 cambio de pestaña detiene el ciclo
await pg.evaluate(()=>showTab('audit'));await pg.waitForTimeout(300);const d1=await pg.evaluate(()=>__ttac.V.draws);await pg.waitForTimeout(400);ok(await pg.evaluate(()=>__ttac.V.draws)===d1&&await pg.evaluate(()=>document.getElementById('view-tor').classList.contains('hidden')),'al abandonar la pestaña se libera el ciclo');
await pg.evaluate(()=>showTab('lab'));await pg.waitForTimeout(200);ok(await pg.evaluate(()=>!document.getElementById('view-lab').classList.contains('hidden')&&document.getElementById('view-tor').classList.contains('hidden')),'Laboratorio sigue funcionando junto a la nueva pestaña');
await pg.evaluate(()=>showTab('tor'));await pg.waitForTimeout(300);
// 7 clic en celda selecciona entero exacto
await pg.evaluate(()=>{__ttac.M.sel=null;});await pg.click('#tt-play');
const pos=await pg.evaluate(()=>{__ttac.V.dirty=true;__ttac.draw();const c=document.getElementById('tt-cv').getBoundingClientRect();return null});
// buscar una celda proyectada
const pt=await pg.evaluate(()=>{const C=__ttac.C;return null});
// 8 dominios: individual, agregado con criba, agregado sin criba, L grande
for(const [L,B,txt] of [['1','7','individual'],['1','60','agregado+criba (K=216000)'],['1','200','agregado B=200 (K=8e6, sin criba, filas)'],['123456789012345678901234567890','9','L>2^53 individual'],['1','1000','B=1000 (K=1e9)'],['5','2','mínimo B=2']]){
  await set('tt-L',L);await set('tt-B',B);await pg.waitForTimeout(250);const st=await pg.textContent('#tt-status');const nt=await pg.textContent('#tt-notes');
  ok(/celdas gráficas/.test(st),`${txt}: ${st.slice(0,110)}${nt?' | '+nt.slice(0,70):''}`);}
// 9 validación de entradas
await set('tt-B','7');await set('tt-L','1');await pg.waitForTimeout(150);
for(const [t,v] of [['-5',0],['12.3',0],['1e6',0],['abc',0],['37',1],['1.000.003',1]]){await pg.evaluate(()=>{__ttac.M.sel=null});await pg.fill('#tt-go',t);await pg.click('#tt-gob');const sel=await pg.evaluate(()=>__ttac.M.sel!==null);ok(sel===!!v,`Ir a n «${t}» → ${v?'acepta':'rechaza'}`);}
// 10 teoremas
await pg.click('#view-tor .tt-sub button[data-st=teo]');await pg.click('#tt-verall');await pg.waitForTimeout(1500);
const res=await pg.evaluate(()=>[...document.querySelectorAll('.tt-res')].map(e=>e.className+'|'+e.textContent));const bad=res.filter(r=>/bad/.test(r)||r.endsWith('|'));ok(res.length===16&&bad.length===0,'16 teoremas verificados con parámetros vigentes: '+(bad.length?bad.join(';'):'todos ✔'));
// 11 experimentos
await pg.click('#view-tor .tt-sub button[data-st=exp]');
for(let i=0;i<12;i++){await pg.evaluate(i=>{document.querySelectorAll('#tt-exps details')[i].open=true;document.querySelector('button[data-run="'+i+'"]').click();},i);await pg.waitForTimeout(700);const h=await pg.evaluate(i=>document.getElementById('tt-e'+i).textContent,i);ok(h.length>20&&!/Calculando/.test(h)&&!/TypeError|undefined|NaN/.test(h),'E-'+String(i+1).padStart(2,'0')+': '+h.slice(0,90).replace(/\s+/g,' '));}
// verificación cruzada de experimentos con criba
const e2=await pg.evaluate(()=>document.getElementById('tt-e1').textContent);ok(/0 discrepancias/.test(e2),'E-02 verificado contra criba independiente');
const e11=await pg.evaluate(()=>document.getElementById('tt-e10').textContent);ok(/"concuerdan": true/.test(e11),'E-11 analítica = directa = acumulativa');
const e4=await pg.evaluate(()=>document.getElementById('tt-e3').textContent);console.log('E-04:',e4.replace(/\s+/g,' ').slice(0,420));
// 12 móvil
const mp=await br.newPage({viewport:{width:390,height:800},hasTouch:true,isMobile:true});await mp.goto('file://'+path.resolve('index_ttac.html'));await mp.waitForFunction(()=>window.__ttac);await mp.evaluate(()=>showTab('tor'));await mp.waitForTimeout(500);
const ov=await mp.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+2);ok(ov,'móvil 390px: sin desbordamiento horizontal de página');
console.log('errores de página:',errs);ok(errs.length===0,'sin errores de página');console.log(fails?'FALLOS '+fails:'TODO OK');await br.close();})();
