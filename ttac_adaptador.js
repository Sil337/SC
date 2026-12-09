/* T-TAC · ADAPTADOR DE ENLACE NO INVASIVO v1.1
   Enlaza —sin modificarlos— (1) el motor del Laboratorio (window.__labCompute) y (2) la memoria/verificación UIS-OMEGA
   (window.pywebview.api.inspeccionar_json / verificar_json, el mismo puente que usa la página).
   Reglas: este módulo NO decide certificación (la decide el verificador; aquí solo se registra su veredicto literal),
   NO escribe en el estado global S de la página, NO redefine ninguna función existente y NO tiene límites de criba
   sobre primos certificados (aritmética BigInt exacta). */
(function () {
  'use strict';
  var VERSION = 'T-TAC-ADAPTADOR v1.1';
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
  var A = { VERSION: VERSION };
  A.capacidades = function () { return { lab: typeof window !== 'undefined' && typeof window.__labCompute === 'function', uis: hasM('inspeccionar_json') && hasM('verificar_json') }; };

  /* —— Laboratorio: primos de [a, b) tal como los entrega el motor existente (sin reimplementarlo) —— */
  A.primosLab = function (a, b) {
    if (!(A.capacidades().lab)) return { ok: false, motivo: 'motor del Laboratorio no disponible en esta página' };
    a = Math.max(2, Math.floor(Number(a))); b = Math.floor(Number(b));
    if (!isFinite(a) || !isFinite(b) || b <= a) return { ok: false, motivo: 'intervalo inválido' };
    if (b > 5000000) return { ok: false, motivo: 'el motor del Laboratorio criba [0,b): este enlace se limita a b ≤ 5·10^6 (límite del motor existente, no del enlace)' };
    var R = window.__labCompute(a, b, 1), out = [], i, ps = R && R.primes;
    if (!ps) return { ok: false, motivo: 'el motor del Laboratorio no devolvió la lista de primos' };
    for (i = 0; i < ps.length; i++) out.push(BigInt(ps[i]));
    return { ok: true, primos: out, fuente: 'Lab (window.__labCompute)', intervalo: [a, b] };
  };

  /* —— UIS: registrar un certificado SOLO si el verificador existente lo declara PRIMO_CERTIFICADO —— */
  A.certificar = async function (raw, nombre) {
    var rej = function (m, extra) { var r = { ok: false, motivo: m, nombre: nombre || null }; if (extra) r.detalle = extra; RECH.push(r); return r; };
    if (typeof raw !== 'string' || !raw.length) return rej('entrada vacía o no textual');
    if (!(A.capacidades().uis)) return rej('verificador UIS no disponible (puente pywebview.api ausente): no se acepta nada sin verificación');
    var js; try { js = JSON.parse(raw); } catch (e) { return rej('JSON ilegible'); }
    var Nraw = js && js.certificado && js.certificado.N; if (typeof Nraw !== 'string' && typeof Nraw !== 'number') Nraw = js && js.identidad && js.identidad.N;
    var ins, ver;
    try { ins = await api().inspeccionar_json(raw); } catch (e) { return rej('error del puente (inspección): ' + String(e && e.message || e)); }
    if (!ins || ins.estado === 'CERTIFICADO_INVALIDO' || ins.estado === 'ENTRADA_INVALIDA') return rej('el verificador rechazó la estructura', ins && (ins.justificacion || ins.error));
    var Ns = String(ins.N_str === undefined ? '' : ins.N_str);
    if (!/^[0-9]+$/.test(Ns) || Ns.length > 1 && Ns[0] === '0') return rej('N_str inválido en la inspección');
    if (Nraw !== undefined && String(Nraw) !== Ns) return rej('N de la inspección ≠ N declarado en el JSON (posible manipulación)');
    var N = BigInt(Ns); if (N < 2n) return rej('N < 2');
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
    var rec = { N: N, nombre: nombre || null, bits: N.toString(2).length, estado_meta: ins.estado_metadatos || null, veredicto: vd, sha256_N: shaOK, huella: h, fuente: 'UIS verificador (pywebview.api.verificar_json)', t: Date.now() };
    REG.push(rec); return { ok: true, duplicado: false, registro: rec };
  };
  A.listarRepositorio = async function () { if (!hasM('listar_certificados')) return { ok: false, motivo: 'puente no disponible' }; try { return { ok: true, r: await api().listar_certificados() }; } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; } };
  A.cargarRepositorio = async function (nombre) {
    if (!hasM('cargar_certificado')) return { ok: false, motivo: 'puente no disponible' };
    var r; try { r = await api().cargar_certificado(nombre); } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; }
    if (!r || typeof r.contenido !== 'string') return { ok: false, motivo: 'el repositorio no devolvió contenido' };
    return A.certificar(r.contenido, r.nombre || nombre);
  };
  A.registro = function () { return REG.slice(); };
  A.rechazos = function () { return RECH.slice(); };
  A.limpiar = function () { REG.length = 0; RECH.length = 0; };

  /* —— residuos r = N mod M en BigInt, con colisiones explícitas (varios primos → mismo residuo) —— */
  A.residuos = function (lista, M) {
    M = BigInt(M); if (M < 1n) throw new Error('M ≥ 1'); var m = new Map(), out = [], i, r, k;
    for (i = 0; i < lista.length; i++) { r = ((lista[i] % M) + M) % M; k = r.toString(); if (!m.has(k)) m.set(k, []); m.get(k).push(lista[i]); }
    m.forEach(function (v, key) { out.push({ r: BigInt(key), primos: v }); });
    out.sort(function (a, b) { return a.r < b.r ? -1 : a.r > b.r ? 1 : 0; });
    return { M: M, celdas: out, colisiones: out.filter(function (c) { return c.primos.length > 1; }), total: lista.length };
  };
  A.residuosCertificados = function (M) { return A.residuos(REG.map(function (x) { return x.N; }), M); };
  if (typeof window !== 'undefined') window.TTAC_ADAPTADOR = A;
  if (typeof module !== 'undefined' && module.exports) module.exports = A;
})();
