const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async()=>{const br=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let fails=0;const ok=(c,m)=>{console.log((c?'OK   ':'FALLA ')+m);if(!c)fails++;};
const pg=await br.newPage({viewport:{width:1280,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));pg.on('console',m=>{if(m.type()==='error'&&!/jsdelivr|Failed to load|net::|pyodide|Python/.test(m.text()))errs.push(m.text())});
await pg.addInitScript(()=>{window.__cnt={add:0,rem:0,workers:0,live:0,raf:0};const a=window.addEventListener,r=window.removeEventListener;window.addEventListener=function(t,...x){if(t==='resize')window.__cnt.add++;return a.call(this,t,...x)};window.removeEventListener=function(t,...x){if(t==='resize')window.__cnt.rem++;return r.call(this,t,...x)};
const W=window.Worker;window.Worker=function(u){const ours=/ttGetWorker/.test(new Error().stack);window.__cnt.workers++;window.__cnt.live++;if(ours){window.__cnt.ours=(window.__cnt.ours||0)+1;(window.__ev=window.__ev||[]).push('new@'+Math.round(performance.now())+(document.getElementById('view-tor').classList.contains('hidden')?' STACK='+new Error().stack.replace(/file:[^ )]*/g,'F').replace(/\n/g,'|'):'')+(document.getElementById('view-tor')&&document.getElementById('view-tor').classList.contains('hidden')?' HIDDEN':''));}(window.__cnt.log=window.__cnt.log||[]).push(new Error().stack.split('\n').slice(2,4).join('>').replace(/file:[^ )]*/g,'F'));const w=new W(u);const t=w.terminate.bind(w);w.terminate=function(){window.__cnt.live--;if(ours){window.__cnt.ours--;(window.__ev=window.__ev||[]).push('term@'+Math.round(performance.now()));}return t()};return w};});
await pg.goto('file://'+path.resolve('index_ttac.html'));await pg.waitForFunction(()=>typeof showTab==='function'&&window.__ttac);
const set=async(id,v)=>{await pg.fill('#'+id,String(v));await pg.dispatchEvent('#'+id,'change');};
const base=await pg.evaluate(()=>window.__cnt.live);await pg.evaluate(()=>showTab('tor'));await pg.waitForTimeout(400);
const meas={};
// 1) Worker: la interfaz no se bloquea durante el recorrido del dominio (B=158, K≈3.94e6)
await pg.evaluate(()=>{window.__tick=0;window.__ti=setInterval(()=>window.__tick++,10)});
await set('tt-B','158');await pg.waitForTimeout(200);const t1=await pg.evaluate(()=>window.__tick);
await pg.waitForFunction(()=>/Worker/.test(document.getElementById('tt-status').textContent)&&window.__ttac.M.sieve,null,{timeout:60000});
const t2=await pg.evaluate(()=>window.__tick);await pg.evaluate(()=>clearInterval(window.__ti));
ok(t1>=5,'durante el cálculo en Worker el hilo de interfaz sigue respondiendo ('+t1+' ticks de 10 ms en los primeros 200 ms)');
ok(await pg.evaluate(()=>!!window.__ttac.M.sieve&&window.__ttac.M.scan),'el Worker devolvió la criba y las densidades (B=158, K=3.944.312)');
console.log(await pg.textContent('#tt-status'));
// 2) resultado obsoleto descartado
await set('tt-B','150');await set('tt-B','40');await pg.waitForTimeout(1500);
ok(await pg.evaluate(()=>String(__ttac.M.B)==='40'&&__ttac.M.sieve&&__ttac.M.sieve.K===64000),'cambios rápidos de parámetros: solo vale el último resultado (B=40, K=64000)');
// 3) medición de cálculo matemático por B
meas.calculo={};for(const B of [7,26,27,60,100,158]){await set('tt-B',String(B));await pg.waitForFunction(()=>!/segundo plano/.test(document.getElementById('tt-status').textContent),null,{timeout:60000});meas.calculo[B]=await pg.evaluate(()=>({ms_total:__ttac.M.ms,cells:__ttac.M.cells,K:String(__ttac.M.K),bytes_celdas:__ttac.C.N*(4*3+4*4+1+2*4+2)}));}
console.log('cálculo',JSON.stringify(meas.calculo));
// 4) WebGL2
await set('tt-B','26');await pg.waitForTimeout(400);
const glok=await pg.evaluate(()=>{__ttac.setRenderer('gl');return {ok:__ttac.GL.ok,err:__ttac.GL.err||null,on:__ttac.GL.on}});
console.log('GL',JSON.stringify(glok));
if(glok.on){ok(true,'WebGL2 disponible y activo');
 await pg.evaluate(()=>{document.getElementById('tt-play').click();document.getElementById('tt-cv').scrollIntoView();__ttac.V.dirty=true;__ttac.draw()});
 const nonblank=await pg.evaluate(()=>{__ttac.V.dirty=true;__ttac.draw();const c=document.getElementById('tt-gl'),t=document.createElement('canvas');t.width=c.width;t.height=c.height;const x=t.getContext('2d');x.drawImage(c,0,0);const d=x.getImageData(0,0,t.width,t.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>0)n++;return n});
 ok(nonblank>2000,'el canvas WebGL2 contiene celdas dibujadas ('+nonblank+' píxeles no transparentes)');
 await (await pg.$('#tt-cv')).screenshot({path:'cap_gl.png'});
 meas.dibujo={};meas.dibujo.gl_ms=await pg.evaluate(()=>{__ttac.bench(5);return __ttac.bench(60)});await pg.evaluate(()=>__ttac.setRenderer('canvas'));meas.dibujo.canvas_ms=await pg.evaluate(()=>{__ttac.bench(5);return __ttac.bench(60)});meas.dibujo.celdas_visibles=await pg.evaluate(()=>__ttac.C.nvis);
 console.log('dibujo por fotograma',JSON.stringify(meas.dibujo));await pg.evaluate(()=>__ttac.setRenderer('gl'));
 const bufs=await pg.evaluate(()=>{const g=__ttac.GL.gl;return g.isBuffer(__ttac.GL.ibuf)});ok(bufs===true,'buffers GL creados');}
else ok(true,'WebGL2 no disponible en este entorno: alternativa Canvas 2D conservada ('+glok.err+')');
// 5) fugas: ciclos mostrar/ocultar
const c0=await pg.evaluate(()=>({...window.__cnt}));
for(let i=0;i<10;i++){await pg.evaluate(()=>showTab('audit'));await pg.evaluate(()=>showTab('tor'));await pg.waitForTimeout(80);}
await pg.evaluate(()=>showTab('audit'));await pg.waitForTimeout(200);const c1=await pg.evaluate(()=>({...window.__cnt,gl:__ttac.GL.gl===null||__ttac.GL.ok===null,raf:__ttac.V.raf}));
ok(c1.add-c1.rem<=1,'manejadores resize: añadidos '+(c1.add)+' / retirados '+c1.rem+' (sin acumulación tras 10 ciclos)');
ok(c1.raf===0,'ningún ciclo de animación activo fuera de la pestaña');console.log('EV',JSON.stringify(await pg.evaluate(()=>window.__ev.filter(e=>/HIDDEN|STACK/.test(e)).slice(-2))));ok((c1.ours||0)===0,'workers de T-TAC vivos fuera de la pestaña: '+(c1.ours||0)+' (los workers propios de la página, p. ej. el motor Python, no cuentan: '+c1.live+' en total)');
ok(c1.gl,'recursos WebGL liberados al abandonar la pestaña');
await pg.evaluate(()=>showTab('tor'));await pg.waitForTimeout(500);
ok(await pg.evaluate(()=>__ttac.GL.on===true||__ttac.GL.ok!==true),'al volver, el renderizador se restablece');
// 6) detener experimento
await pg.click('#view-tor .tt-sub button[data-st=exp]');
await pg.evaluate(()=>{document.querySelectorAll('#tt-exps details')[5].open=true;const i=document.querySelector('input[data-e="5"][data-k="B"]');i.value='150';document.querySelector('button[data-run="5"]').click();});
await pg.waitForTimeout(150);await pg.evaluate(()=>document.querySelector('button[data-stop="5"]').click());await pg.waitForTimeout(2500);
ok(/detenido|stopped/.test(await pg.textContent('#tt-e5')),'E-06 detenido: no llega ningún resultado después');
// 7) E-12 contra el Laboratorio
await pg.evaluate(()=>{document.querySelectorAll('#tt-exps details')[11].open=true;document.querySelector('input[data-e="11"][data-k="B"]').value='40';document.querySelector('input[data-e="11"][data-k="L"]').value='2';document.querySelector('button[data-run="11"]').click();});await pg.waitForTimeout(2500);
const e12=await pg.textContent('#tt-e11');ok(/laboratorio_actual/.test(e12)&&/"coincide_con_analitico": true/.test(e12),'E-12 incluye comparación con el motor del Laboratorio y coincide');console.log(e12.replace(/\s+/g,' ').slice(0,600));
meas.e12=e12.replace(/\s+/g,' ');
// 8) idioma
await pg.click('#view-tor .tt-sub button[data-st=geo]');await set('tt-B','9');await pg.fill('#tt-go','37');await pg.click('#tt-gob');await pg.evaluate(()=>{__ttac.V.ry=77});
await pg.evaluate(()=>setLang('en'));await pg.waitForTimeout(500);
ok(await pg.evaluate(()=>document.getElementById('tab-tor').textContent==='Toroidal Theory'),'cambio de idioma: pestaña en inglés');
ok(await pg.evaluate(()=>document.getElementById('tt-B').value==='9'&&String(__ttac.M.sel)==='37'&&__ttac.V.ry===77&&/Theorems/.test(document.querySelector('#view-tor .tt-sub').textContent)),'cambio de idioma: parámetros, selección y orientación conservados');
await pg.evaluate(()=>setLang('es'));await pg.waitForTimeout(400);
// 9) táctil: pinza y toque
const zb=await pg.evaluate(()=>__ttac.V.zoom);
await pg.evaluate(()=>{const c=document.getElementById('tt-cv'),r=c.getBoundingClientRect(),mk=(t,id,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:id,pointerType:'touch',clientX:r.left+x,clientY:r.top+y,bubbles:true,isPrimary:id===1,button:0}));
 mk('pointerdown',1,400,270);mk('pointerdown',2,500,270);mk('pointermove',2,700,270);mk('pointerup',2,700,270);mk('pointerup',1,400,270);});
const za=await pg.evaluate(()=>__ttac.V.zoom);ok(za>zb*1.3,'pinza táctil: zoom '+zb.toFixed(2)+' → '+za.toFixed(2));
await pg.evaluate(()=>{const c=document.getElementById('tt-cv'),r=c.getBoundingClientRect(),p=__ttac.proj;let i=p.ids.length-1;for(;i>=0&&p.ids[i]<0;i--);window.__tp={x:p.x[i],y:p.y[i]};__ttac.U.torus=false;__ttac.draw();const p2=__ttac.proj;let j=p2.ids.length-1;window.__tp={x:p2.x[j],y:p2.y[j]};__ttac.M.sel=null;const mk=(t)=>c.dispatchEvent(new PointerEvent(t,{pointerId:3,pointerType:'touch',clientX:r.left+window.__tp.x,clientY:r.top+window.__tp.y,bubbles:true,isPrimary:true,button:0}));mk('pointerdown');mk('pointerup');});
ok(await pg.evaluate(()=>__ttac.M.sel!==null),'toque en una celda selecciona un entero exacto');
// 10) geometría independiente: la animación no recalcula
ok(errs.length===0,'sin errores de página '+errs.join('|'));
fs.writeFileSync('mediciones_tab.json',JSON.stringify(meas,null,1));console.log(fails?'FALLOS '+fails:'TODO OK');await br.close();})();
