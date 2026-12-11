/* T-TAC · ADAPTADOR DE ENLACE NO INVASIVO v1.1
   Enlaza —sin modificarlos— (1) el motor del Laboratorio (window.__labCompute) y (2) la memoria/verificación UIS-OMEGA
   (window.pywebview.api.inspeccionar_json / verificar_json, el mismo puente que usa la página).
   Reglas: este módulo NO decide certificación (la decide el verificador; aquí solo se registra su veredicto literal),
   NO escribe en el estado global S de la página, NO redefine ninguna función existente y NO tiene límites de criba
   sobre primos certificados (aritmética BigInt exacta). */
(function () {
  'use strict';
  var VERSION = 'T-TAC-ADAPTADOR v1.2';
  var REG = [];                                  /* primos certificados aceptados: {N, nombre, bits, estado_meta, veredicto, huella, fuente, t} */
  var RECH = [];                                 /* certificados rechazados, con motivo */
  function api() { return typeof window !== 'undefined' && window.pywebview && window.pywebview.api; }
  function hasM(m) { var a = api(); return !!(a && typeof a[m] === 'function'); }
  function huella(raw) {                         /* huella determinista (FNV-1a 64 bits, BigInt) del texto exacto del certificado: detecta duplicados idénticos; NO es criptográfica */
    var h = 0xcbf29ce484222325n, i; for (i = 0; i < raw.length; i++) { h ^= BigInt(raw.charCodeAt(i)); h = (h * 0x100000001b3n) & 0xffffffffffffffffn; } return h.toString(16);
  }
  async function sha256hex(s) {
    var c = (typeof globalThis !== 'undefined' && globalThis.crypto) || null; if (!c || !c.subtle) return null;
    var buf = await c.subtle.digest('SHA-256', new TextEncoder().encode(s)), b = new Uint8Array(buf), o = '', i; for (i = 0; i < b.length; i++) o += (b[i] < 16 ? '0' : '') + b[i].toString(16); return o;
  }
  /* Inmutabilidad de la evidencia: lo registrado se congela en profundidad y toda salida es una copia independiente. */
  function clona(x) { var o, k; if (x === null || typeof x !== 'object') return x; if (Array.isArray(x)) return x.map(clona); o = {}; for (k in x) if (Object.prototype.hasOwnProperty.call(x, k)) o[k] = clona(x[k]); return o; }
  function congela(x) { if (x !== null && typeof x === 'object') { Object.keys(x).forEach(function (k) { congela(x[k]); }); Object.freeze(x); } return x; }
  var A = { VERSION: VERSION };
  A.capacidades = function () { return { lab: typeof window !== 'undefined' && typeof window.__labCompute === 'function', uis: hasM('inspeccionar_json') && hasM('verificar_json'), numero: hasM('verificar_numero_manual') }; };
  /* clasificación de un entero por el motor existente del auditor (verificar_numero_manual); se devuelve el resultado literal */
  A.verificarNumero = async function (n) { if (!hasM('verificar_numero_manual')) return null; return api().verificar_numero_manual(String(n)); };

  /* presupuesto adaptativo de memoria para el motor existente del Laboratorio (criba de [0,b), ~1 byte por entero): memoria del dispositivo / 64, con 5·10^6 como mínimo garantizado */
  A.limiteLab = function () { var gb = (typeof navigator !== 'undefined' && navigator.deviceMemory) || 4; return Math.floor(gb * 1073741824 / 64); };   /* presupuesto de memoria del dispositivo (criba [0,b) del Laboratorio: 1 byte por entero); sin mínimo fijo */
  /* —— Laboratorio: primos de [a, b) tal como los entrega el motor existente (sin reimplementarlo) —— */
  A.primosLab = function (a, b) {
    if (!(A.capacidades().lab)) return { ok: false, motivo: 'motor del Laboratorio no disponible en esta página' };
    a = Math.max(2, Math.floor(Number(a))); b = Math.floor(Number(b));
    if (!isFinite(a) || !isFinite(b) || b <= a) return { ok: false, motivo: 'intervalo inválido' };
    if (b > A.limiteLab()) return { ok: false, motivo: 'el motor del Laboratorio criba [0,b) en memoria del hilo principal: b = ' + b + ' supera el presupuesto de memoria de este dispositivo (' + A.limiteLab() + '); no es una condición matemática; para este dominio use primos certificados o generadores' };
    var R = window.__labCompute(a, b, 1), out = [], i, ps = R && R.primes;
    if (!ps) return { ok: false, motivo: 'el motor del Laboratorio no devolvió la lista de primos' };
    for (i = 0; i < ps.length; i++) out.push(BigInt(ps[i]));
    return { ok: true, primos: out, fuente: 'Lab (window.__labCompute)', intervalo: [a, b] };
  };

  /* —— UIS: registrar un certificado SOLO si el verificador existente lo declara PRIMO_CERTIFICADO —— */
  A.certificar = async function (raw, nombre) {
    var Nrech = null, rej = function (m, extra) { var r = { ok: false, motivo: m, nombre: nombre || null, N: Nrech }; if (extra) r.detalle = extra; RECH.push(congela(clona(r))); return clona(r); };
    if (typeof raw !== 'string' || !raw.length) return rej('entrada vacía o no textual');
    if (!(A.capacidades().uis)) return rej('verificador UIS no disponible (puente pywebview.api ausente): el registro permanece sin cambios');
    var js; try { js = JSON.parse(raw); } catch (e) { return rej('JSON ilegible'); }
    var Nraw = js && js.certificado && js.certificado.N; if (typeof Nraw !== 'string' && typeof Nraw !== 'number') Nraw = js && js.identidad && js.identidad.N;
    var ins, ver;
    try { ins = await api().inspeccionar_json(raw); } catch (e) { return rej('error del puente (inspección): ' + String(e && e.message || e)); }
    if (!ins || ins.estado === 'CERTIFICADO_INVALIDO' || ins.estado === 'ENTRADA_INVALIDA') return rej('el verificador rechazó la estructura', ins && (ins.justificacion || ins.error));
    var Ns = String(ins.N_str === undefined ? '' : ins.N_str);
    if (!/^[0-9]+$/.test(Ns) || Ns.length > 1 && Ns[0] === '0') return rej('N_str inválido en la inspección');
    if (Nraw !== undefined && String(Nraw) !== Ns) return rej('N de la inspección ≠ N declarado en el JSON (posible manipulación)');
    var N = BigInt(Ns); Nrech = N; if (N < 2n) return rej('N < 2');
    if (ins.bits !== undefined && Number(ins.bits) !== N.toString(2).length) return rej('bits de la inspección ≠ longitud binaria de N (inconsistente)');
    var idn = js && js.identidad, shaOK = 'no_comprobado';
    if (idn && idn.bits_N !== undefined && Number(idn.bits_N) !== N.toString(2).length) return rej('identidad.bits_N ≠ longitud binaria de N (manipulado)');
    if (idn && typeof idn.sha256_N === 'string') { var hx = await sha256hex(Ns); if (hx !== null) { if (hx !== idn.sha256_N.toLowerCase()) return rej('identidad.sha256_N ≠ SHA-256 del decimal de N (manipulado)'); shaOK = 'coincide'; } }
    try { ver = await api().verificar_json(raw); } catch (e) { return rej('error del puente (verificación): ' + String(e && e.message || e)); }
    var vd = ver && ver.veredicto_matematico;
    if (vd !== 'PRIMO_CERTIFICADO' || ver.primo_certificado !== true) return rej('veredicto del verificador: ' + (vd || (ver && ver.estado)), ver && (ver.justificacion || ver.motivo_es));
    if (ver.N_str !== undefined && String(ver.N_str) !== Ns) return rej('el N verificado ≠ el N inspeccionado (respuesta incoherente del puente)');
    var h = huella(raw), i;
    for (i = 0; i < REG.length; i++) { if (REG[i].N === N) return { ok: true, duplicado: true, N: N, nota: REG[i].huella === h ? 'certificado idéntico ya registrado' : 'otro certificado distinto para el mismo N (se conserva el primero)' }; }
    var rec = { N: N, nombre: nombre || null, bits: N.toString(2).length, estado_meta: ins.estado_metadatos || null, veredicto: vd, sha256_N: shaOK, sha256_N_valor: (typeof hx === 'string' ? hx : null), huella: h, fuente: 'UIS verificador (pywebview.api.verificar_json)', t: Date.now() };
    REG.push(congela(clona(rec))); return { ok: true, duplicado: false, registro: clona(rec) };
  };
  A.listarRepositorio = async function () { if (!hasM('listar_certificados')) return { ok: false, motivo: 'puente no disponible' }; try { return { ok: true, r: await api().listar_certificados() }; } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; } };
  A.cargarRepositorio = async function (nombre) {
    if (!hasM('cargar_certificado')) return { ok: false, motivo: 'puente no disponible' };
    var r; try { r = await api().cargar_certificado(nombre); } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; }
    if (!r || typeof r.contenido !== 'string') return { ok: false, motivo: 'el repositorio no devolvió contenido' };
    return A.certificar(r.contenido, r.nombre || nombre);
  };
  /* —— Sincronización con el repositorio (v1.2.9): contrato existente listar_certificados / cargar_certificado del puente pywebview.api.
     Del certificado solo se lee el N DECLARADO para elegir cuáles corresponden al objetivo (dominio o n); la certificación la decide
     exclusivamente el verificador existente a través de A.certificar (inspeccionar_json / verificar_json). —— */
  var IDX = null;
  A.indiceRepositorio = async function (forzar) {
    if (IDX && !forzar) return { ok: true, entradas: IDX.slice(), ilegibles: IDX.ilegibles || 0, cache: true };
    if (!hasM('listar_certificados') || !hasM('cargar_certificado')) return { ok: false, motivo: 'puente no disponible: pywebview.api.listar_certificados / cargar_certificado ausentes' };
    var r; try { r = await api().listar_certificados(); } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; }
    var nombres = (r && r.certificados) || [], out = [], bad = 0, i, c, js, Nd;
    for (i = 0; i < nombres.length; i++) {
      try { c = await api().cargar_certificado(nombres[i]); js = JSON.parse(c.contenido); Nd = js && js.certificado && js.certificado.N; if (Nd === undefined) Nd = js && js.identidad && js.identidad.N;
        if (/^[0-9]+$/.test(String(Nd))) out.push({ nombre: c.nombre || nombres[i], N: BigInt(String(Nd)), contenido: c.contenido }); else bad++; } catch (e) { bad++; }
    }
    IDX = out; IDX.ilegibles = bad; return { ok: true, entradas: out.slice(), ilegibles: bad, cache: false };
  };
  A.sincronizar = async function (filtro) {          /* automático: todos los certificados cuyo N declarado cumple filtro(N) pasan por el verificador */
    var ix = await A.indiceRepositorio(); if (!ix.ok) return ix;
    var sel = ix.entradas.filter(function (e) { return filtro(e.N); }), res = [], i;
    for (i = 0; i < sel.length; i++) res.push(await A.certificar(sel[i].contenido, sel[i].nombre));
    return { ok: true, examinados: ix.entradas.length, ilegibles: ix.ilegibles, coincidentes: sel.length, resultados: res };
  };
  A.sincronizarN = async function (n) { n = BigInt(n); var r = await A.sincronizar(function (N) { return N === n; }); if (r.ok) r.n = n; return r; };   /* individual */
  A.certificadoDe = function (n) { n = BigInt(n); for (var i = 0; i < REG.length; i++) if (REG[i].N === n) return clona(REG[i]); return null; };
  A.esCertificado = function (n) { n = BigInt(n); for (var i = 0; i < REG.length; i++) if (REG[i].N === n) return true; return false; };
  A.esRechazado = function (n) { n = BigInt(n); for (var i = 0; i < RECH.length; i++) if (RECH[i].N === n) return true; return false; };
  A.registro = function () { return REG.map(clona); };
  A.rechazos = function () { return RECH.map(clona); };
  A.limpiar = function () { REG.length = 0; RECH.length = 0; IDX = null; };

  /* —— residuos r = N mod M en BigInt, con colisiones explícitas (varios primos → mismo residuo) —— */
  A.residuos = function (lista, M) {
    M = BigInt(M); if (M < 1n) throw new Error('M ≥ 1'); var m = new Map(), out = [], i, r, k;
    for (i = 0; i < lista.length; i++) { r = ((lista[i] % M) + M) % M; k = r.toString(); if (!m.has(k)) m.set(k, []); m.get(k).push(lista[i]); }
    m.forEach(function (v, key) { out.push({ r: BigInt(key), primos: v }); });
    out.sort(function (a, b) { return a.r < b.r ? -1 : a.r > b.r ? 1 : 0; });
    return { M: M, celdas: out, colisiones: out.filter(function (c) { return c.primos.length > 1; }), total: lista.length };
  };
  A.residuosCertificados = function (M) { return A.residuos(REG.map(function (x) { return x.N; }), M); };
  Object.freeze(A);                              /* el adaptador no puede ser reemplazado ni ampliado por código externo */
  if (typeof window !== 'undefined') window.TTAC_ADAPTADOR = A;
  if (typeof module !== 'undefined' && module.exports) module.exports = A;
})();
