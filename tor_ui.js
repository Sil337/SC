/* SPARTACO — Pestaña «Teoría Toroidal» (T-TAC v1.1 / T-RNAVE-T).  Interfaz, geometría 3D y experimentos.
   La geometría CONSUME el motor aritmético exacto (window.TTAC, BigInt). No tiene autoridad sobre primalidad ni clasificación. */
(function () {
  'use strict';
  var TT = window.TTAC, VERSION = 'T-TAC v1.1';
  function $(id) { return document.getElementById(id); }
  function isEn() { var l = 'es'; try { l = lang; } catch (e) {} return l === 'en'; }
  function Lg(es, en) { return isEn() ? en : es; }
  function esc(s) { return String(s).replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); }
  function fmtB(b) { var s = b.toString(), neg = s[0] === '-'; if (neg) s = s.slice(1); s = s.replace(/\B(?=(\d{3})+(?!\d))/g, '.'); return (neg ? '-' : '') + s; }
  function mod(a, m) { var r = a % m; return r < 0n ? r + m : r; }

  /* ===== Estado aritmético exacto (solo se recalcula al cambiar parámetros matemáticos) ===== */
  var M = { L: 0n, B: 7n, p: 7n, j: 3, sel: null, G: 0, indiv: true, cells: 0, K: 0n, sieve: null, scan: false, notes: [] };
  /* ===== Estado geométrico / cámara / animación / selección (no tocan la clasificación) ===== */
  var V = { rx: -22, ry: 35, rz: 0, zoom: 0.8, px: 0, py: 0, auto: 0, tauto: 0, playing: true, dir: 1, speed: 20, sync: true, tratio: 1.6, dirty: true, raf: 0, last: 0, user: false, frames: 0, draws: 0 };
  var U = { mode: 'mult', view: 'all', sec: 'none', secK: 0, layer: -1, sep: 0, sepMode: 'caras', alpha: 0.55, cube: true, torus: true, axes: true, center: true, conns: true, torKind: 'gen', Ct: 40, Ng: 300, onlyInc: false };
  var tok = 0, pend = 0, pendingRecalc = false, glWant = false;
  var BIG = { BMAXIND: 26, GAGG: 24, SIEVEMAX: 4000000, NUMMAX: 1000000000000 };   /* numéricos: serializables al Worker */

  /* ----- primos base (para generadores del toroide y clasificación hasta 10^12) ----- */
  var BASE = null;
  function basePrimes() { if (BASE) return BASE; var N = 1000000, c = new Uint8Array(N + 1), out = [], i, j; for (i = 2; i <= N; i++) { if (!c[i]) { out.push(i); for (j = i * i; j <= N; j += i) c[j] = 1; } } return (BASE = out); }
  function classify(n) {         /* clasificación EXACTA o estado explícito; nunca inferencia geométrica */
    M.ncl = (M.ncl || 0) + 1;
    if (n < 2n) return { st: 'ninguna', txt: Lg('ni primo ni compuesto', 'neither prime nor composite'), fac: [] };
    if (n > BIG.NUMMAX) return { st: 'nd', txt: Lg('clasificación no disponible aquí (n > 10^12); no se infiere', 'classification unavailable here (n > 10^12); not inferred'), fac: [] };
    var x = Number(n), fac = [], bp = basePrimes(), i, q;
    for (i = 0; i < bp.length; i++) { q = bp[i]; if (q * q > x) break; if (x % q === 0) { var e = 0; while (x % q === 0) { x /= q; e++; } fac.push([q, e]); } }
    if (x > 1) fac.push([x, 1]);
    if (fac.length === 1 && fac[0][1] === 1) return { st: 'primo', txt: Lg('primo', 'prime'), fac: fac };
    return { st: 'compuesto', txt: Lg('compuesto', 'composite') + ' = ' + fac.map(function (f) { return f[0] + (f[1] > 1 ? '^' + f[1] : ''); }).join(' · '), fac: fac };
  }

  /* ===== Construcción de celdas (microvirtualización): G = B (individual) o G = 24 (agregado, partición exacta ⌊iB/G⌋) ===== */
  var C = null;   /* arrays de celdas */
  function part(i, B, G) { return Math.floor(i * B / G); }
  function cellOfCoord(x, B, G) { var i = Math.floor(((x + 1) * G - 1) / B); if (i < 0) i = 0; if (i > G - 1) i = G - 1; while (part(i, B, G) > x) i--; while (part(i + 1, B, G) <= x) i++; return i; }
  /* ----- Trabajo pesado en un Worker (hilo separado); cancelable; los resultados obsoletos se descartan ----- */
  function scanJob(d) {
    /* d = { L, B, G, p, j, K, kind:'sieve'|'rows' } — recorrido exacto del dominio; devuelve fracciones por celda */
    var t0 = Date.now(), B = d.B, G = d.G, N = G * G * G, p = d.p, K = d.K, i, k, x, y, z;
    function part(i, B, G) { return Math.floor(i * B / G); }
    function cellOf(x, B, G) { var i = Math.floor(((x + 1) * G - 1) / B); if (i < 0) i = 0; if (i > G - 1) i = G - 1; while (part(i, B, G) > x) i--; while (part(i + 1, B, G) <= x) i++; return i; }
    var vol = new Float32Array(N); for (z = 0; z < G; z++) for (y = 0; y < G; y++) for (x = 0; x < G; x++) vol[x + G * (y + G * z)] = (part(x + 1, B, G) - part(x, B, G)) * (part(y + 1, B, G) - part(y, B, G)) * (part(z + 1, B, G) - part(z, B, G));
    var fMult = new Float32Array(N), fFam = new Float32Array(N), fPr = new Float32Array(N), fCo = new Float32Array(N), cx = new Uint16Array(B);
    for (i = 0; i < B; i++) cx[i] = cellOf(i, B, G);
    if (d.kind === 'rows') {
      var xs = new Array(G + 1); for (i = 0; i <= G; i++) xs[i] = part(i, B, G);
      for (z = 0; z < B; z++) { var cz = cx[z]; for (y = 0; y < B; y++) { var cy = cx[y], row = (d.Bp * (y % p) + d.B2p * (z % p) + d.Lp) % p, t = (p - row) % p;
        for (i = 0; i < G; i++) { var c0 = xs[i], c1 = xs[i + 1]; fMult[i + G * (cy + G * cz)] += Math.floor((c1 - 1 - t) / p) - Math.floor((c0 - 1 - t) / p); } } }
      for (k = 0; k < N; k++) fMult[k] /= (vol[k] || 1);
      return { fMult: fMult, fFam: fFam, fPr: fPr, fCo: fCo, spf: null, ms: Date.now() - t0 };
    }
    var Ln = d.L, bp = [], cc = new Uint8Array(1000001), a, q, s, st0, spf = new Uint32Array(K);
    for (i = 2; i <= 1000000; i++) { if (!cc[i]) { bp.push(i); for (var jj = i * i; jj <= 1000000; jj += i) cc[jj] = 1; } }
    for (a = 0; a < bp.length; a++) { q = bp[a]; if (q * q > Ln + K - 1) break; st0 = Math.max(q * q, Math.ceil(Ln / q) * q); for (s = st0; s < Ln + K; s += q) if (!spf[s - Ln]) spf[s - Ln] = q; }
    var pr = bp.slice(0, d.j), nm = pr.length, rs = pr.map(function (q) { return Ln % q; }), rp = Ln % p, xx = 0, yy = 0, zz = 0, cell, n, co, a2;
    for (i = 0; i < K; i++) {
      n = Ln + i; cell = cx[xx] + G * (cx[yy] + G * cx[zz]);
      if (rp === 0) fMult[cell]++;
      if (spf[i] === 0 && n >= 2) fPr[cell]++;
      if (spf[i] === p && n >= p * p) fFam[cell]++;
      co = 1; for (a2 = 0; a2 < nm; a2++) { if (rs[a2] === 0) co = 0; if (++rs[a2] === pr[a2]) rs[a2] = 0; }
      if (co) fCo[cell]++;
      if (++rp === p) rp = 0;
      if (++xx === B) { xx = 0; if (++yy === B) { yy = 0; zz++; } }
    }
    for (k = 0; k < N; k++) { var v = vol[k] || 1; fMult[k] /= v; fPr[k] /= v; fFam[k] /= v; fCo[k] /= v; }
    return { fMult: fMult, fFam: fFam, fPr: fPr, fCo: fCo, spf: spf, ms: Date.now() - t0 };
  }
  var worker = null, jobId = 0, jobs = {}, workerFail = false;
  var workerURL = null;
  function ttGetWorker() {
    if (worker || workerFail) return worker;
    try {
      var src = document.getElementById('ttac-motor').textContent + '\nvar BIG = ' + JSON.stringify(BIG) + ';\nvar LIB = (' + expLib.toString() + ')(self.TTAC, BIG);\nvar scanJob = ' + scanJob.toString() +
        ';\nself.onmessage = function (e) { var d = e.data, r, tr = []; try { if (d.t === "exp") r = LIB.EXPS[d.i].run(d.P); else { r = scanJob(d); ["fMult","fFam","fPr","fCo"].forEach(function (k) { tr.push(r[k].buffer); }); if (r.spf) tr.push(r.spf.buffer); } self.postMessage({ id: d.id, r: r }, tr); } catch (x) { self.postMessage({ id: d.id, err: String(x && x.message || x) }); } };';
      workerURL = URL.createObjectURL(new Blob([src], { type: 'text/javascript' })); worker = new Worker(workerURL);
      worker.onmessage = function (e) { var d = e.data, cb = jobs[d.id]; if (cb) { delete jobs[d.id]; cb(d); } };
      worker.onerror = function (ev) { workerFail = true; var pend0 = jobs; jobs = {}; try { worker.terminate(); } catch (x) {} worker = null; if (workerURL) { try { URL.revokeObjectURL(workerURL); } catch (x) {} workerURL = null; }
        Object.keys(pend0).forEach(function (id) { pend0[id]({ id: +id, err: 'Worker: ' + String(ev && ev.message || 'error de ejecución') }); }); };
    } catch (x) { workerFail = true; worker = null; }
    return worker;
  }
  function ttRunJob(msg, cb) {
    var w = ttGetWorker(), id = ++jobId; msg.id = id;
    if (!w) { setTimeout(function () { var d; try { d = { id: id, r: msg.t === 'exp' ? EXPS[msg.i].run(msg.P) : scanJob(msg) }; } catch (x) { d = { id: id, err: String(x.message || x) }; } cb(d); }, 10); return id; }
    jobs[id] = cb; w.postMessage(msg); return id;
  }
  function cancelJobs() { jobs = {}; if (worker) { try { worker.terminate(); } catch (x) {} worker = null; } if (workerURL) { try { URL.revokeObjectURL(workerURL); } catch (x) {} workerURL = null; } }

  function recompute() {
    if (wired && $('view-tor').classList.contains('hidden')) { pendingRecalc = true; return; }   /* pestaña oculta: no se lanza ningún cálculo; se hará al volver */
    var t0 = performance.now(), my = ++tok; M.notes = []; cancelJobs();      /* cualquier cálculo anterior queda obsoleto */
    var Lraw = ($('tt-L').value || '0').trim(), Braw = ($('tt-B').value || '').trim(), praw = ($('tt-p').value || '').trim();
    if (!/^[0-9]+$/.test(Lraw)) { return err(Lg('L debe ser un entero no negativo.', 'L must be a non-negative integer.')); }
    if (!/^[0-9]+$/.test(Braw) || BigInt(Braw) < 2n || BigInt(Braw) > 1000000000n) { return err(Lg('B debe ser un entero entre 2 y 10^9.', 'B must be an integer between 2 and 10^9.')); }
    if (!/^[0-9]+$/.test(praw) || BigInt(praw) < 2n || BigInt(praw) > 10000000n) { return err(Lg('El primo p debe ser un entero entre 2 y 10^7.', 'The prime p must be an integer between 2 and 10^7.')); }
    M.L = BigInt(Lraw); M.B = BigInt(Braw); M.p = BigInt(praw); M.K = M.B ** 3n;
    var pc = classify(M.p); if (pc.st !== 'primo') M.notes.push(Lg('p no es primo: se usa como módulo; los teoremas T-TAC exigen p primo.', 'p is not prime: used as a modulus; T-TAC theorems require prime p.'));
    err('');
    var B = Number(M.B), G = B <= BIG.BMAXIND ? B : BIG.GAGG, N = G * G * G, p = Number(M.p), Lp = Number(M.L % M.p), Bp = Number(M.B % M.p), B2p = Number((M.B * M.B) % M.p);
    M.G = G; M.indiv = G === B; M.cells = N; M.sieve = null; M.scan = false; M.multOK = false;
    var cx = new Float32Array(N), cy = new Float32Array(N), cz = new Float32Array(N), sz = 2 / G;
    var fMult = new Float32Array(N), fFam = new Float32Array(N), fPr = new Float32Array(N), fCo = new Float32Array(N);
    var bnd = new Uint8Array(N), lay = new Uint16Array(N), ix = new Uint16Array(N), iy = new Uint16Array(N), iz = new Uint16Array(N);
    var x, y, z, k, r = (G - 1) / 2;
    for (z = 0; z < G; z++) for (y = 0; y < G; y++) for (x = 0; x < G; x++) {
      k = x + G * (y + G * z); cx[k] = (x + 0.5) / G * 2 - 1; cy[k] = (y + 0.5) / G * 2 - 1; cz[k] = (z + 0.5) / G * 2 - 1; ix[k] = x; iy[k] = y; iz[k] = z;
      bnd[k] = (x === 0 || y === 0 || z === 0 || x === G - 1 || y === G - 1 || z === G - 1) ? 1 : 0;
      lay[k] = Math.round(Math.max(Math.abs(x - r), Math.abs(y - r), Math.abs(z - r)));
    }
    var Umax = M.L + M.K - 1n, canSieve = M.K <= BIG.SIEVEMAX && Umax <= BIG.NUMMAX, job = null;
    if (canSieve) job = { t: 'scan', kind: 'sieve', L: Number(M.L), B: B, G: G, p: p, j: M.j, K: Number(M.K) };
    else {
      M.notes.push(Lg('Dominio fuera del rango verificable aquí (K > 4·10^6 o L+K > 10^12): primos, familia T-PART y candidatos coprimos NO disponibles; las incidencias modulares siguen siendo exactas.', 'Domain beyond what can be verified here (K > 4·10^6 or L+K > 10^12): primes, T-PART family and coprime candidates NOT available; modular incidences remain exact.'));
      if (M.indiv) { for (z = 0; z < B; z++) for (y = 0; y < B; y++) for (x = 0; x < B; x++) { k = x + B * (y + B * z); fMult[k] = ((Lp + x + Bp * y + B2p * z) % p === 0) ? 1 : 0; } M.multOK = true; }
      else if (B * B * G <= 6e8) job = { t: 'scan', kind: 'rows', B: B, G: G, p: p, Lp: Lp, Bp: Bp, B2p: B2p };
      else M.notes.push(Lg('B demasiado grande para la densidad por recorrido de filas; la ocupación exacta se da por T-TAC-12 (forma cerrada).', 'B too large for row-scan density; exact occupancy is given by T-TAC-12 (closed form).'));
    }
    C = { cx: cx, cy: cy, cz: cz, sz: sz, fMult: fMult, fFam: fFam, fPr: fPr, fCo: fCo, bnd: bnd, lay: lay, ix: ix, iy: iy, iz: iz, G: G, N: N, B: B, dx: null, dy: null, dz: null, vis: null, nvis: 0, col: null, rgba: null };
    buildSep(); buildVis(); colorize(); buildTorus(); infoPanel(); selInfo(); V.dirty = true; request(); glUpload();
    function stat(extra) { M.ms = Math.round(performance.now() - t0); $('tt-status').textContent = Lg('Cálculo matemático: ', 'Mathematical computation: ') + M.ms + ' ms · ' + Lg('celdas gráficas: ', 'graphic cells: ') + fmtB(BigInt(N)) + ' ' + Lg('de ', 'of ') + fmtB(M.K) + ' ' + Lg('enteros', 'integers') + (M.indiv ? ' (' + Lg('individual', 'individual') + ')' : ' (' + Lg('agregado, partición exacta ⌊iB/G⌋', 'aggregated, exact partition ⌊iB/G⌋') + ')') + (extra || ''); $('tt-notes').innerHTML = M.notes.map(function (s) { return '<div>⚠ ' + esc(s) + '</div>'; }).join(''); }
    if (!job) { stat(''); return; }
    stat(' · ' + Lg('calculando en segundo plano…', 'computing in the background…'));
    ttRunJob(job, function (d) {
      if (my !== tok) return;                       /* resultado obsoleto: descartado */
      if (d.err) { M.notes.push('Worker: ' + d.err); stat(''); return; }
      var R = d.r; M.multOK = true; C.fMult = R.fMult; C.fFam = R.fFam; C.fPr = R.fPr; C.fCo = R.fCo;
      if (R.spf) { M.sieve = { spf: R.spf, L: job.L, K: job.K }; M.scan = true; }
      buildVis(); colorize(); buildTorus(); infoPanel(); selInfo(); glUpload(); V.dirty = true; request(); stat(' · ' + Lg('recorrido del dominio en Worker: ', 'domain scan in Worker: ') + R.ms + ' ms');
    });
  }
  function err(m) { var e = $('tt-err'); if (e) e.textContent = m || ''; return false; }

  /* separación reversible (transformación gráfica; no altera coordenadas aritméticas ni duplica identidades) */
  function buildSep() {
    var N = C.N, G = C.G, dx = new Float32Array(N), dy = new Float32Array(N), dz = new Float32Array(N), k, x, y, z, c = (G - 1) / 2;
    for (k = 0; k < N; k++) { x = C.ix[k]; y = C.iy[k]; z = C.iz[k];
      if (U.sepMode === 'caras') { dx[k] = x === 0 ? -1 : x === G - 1 ? 1 : 0; dy[k] = y === 0 ? -1 : y === G - 1 ? 1 : 0; dz[k] = z === 0 ? -1 : z === G - 1 ? 1 : 0; }
      else if (U.sepMode === 'capasZ') { dz[k] = (z - c) / G * 2; }
      else if (U.sepMode === 'capasY') { dy[k] = (y - c) / G * 2; }
      else if (U.sepMode === 'capasX') { dx[k] = (x - c) / G * 2; }
      else { var l = C.lay[k], m = Math.max(1, c), f = l / m; dx[k] = (x - c) / Math.max(1, G) * 2 * f; dy[k] = (y - c) / Math.max(1, G) * 2 * f; dz[k] = (z - c) / Math.max(1, G) * 2 * f; }
    }
    C.dx = dx; C.dy = dy; C.dz = dz;
  }
  function buildVis() {
    var N = C.N, vis = new Uint32Array(N), n = 0, k, ok, G = C.G, sk = Math.min(U.secK, C.B - 1), cs;
    for (k = 0; k < N; k++) { ok = true;
      if (U.view === 'frontera' && !C.bnd[k]) ok = false; if (U.view === 'interior' && C.bnd[k]) ok = false;
      if (ok && U.sec !== 'none') { cs = cellOfCoord(sk, C.B, G);
        if (U.sec === 'z') ok = C.iz[k] === cs; else if (U.sec === 'y') ok = C.iy[k] === cs; else if (U.sec === 'x') ok = C.ix[k] === cs;
        else if (U.sec === 'xy') ok = C.ix[k] === C.iy[k]; else if (U.sec === 'xz') ok = C.ix[k] === C.iz[k]; else if (U.sec === 'yz') ok = C.iy[k] === C.iz[k]; }
      if (ok && U.layer >= 0) ok = C.lay[k] === U.layer;
      if (ok && U.onlyInc) ok = metric(k) > 0;
      if (ok) vis[n++] = k; }
    C.vis = vis; C.nvis = n; C.depth = new Float32Array(N); C.order = new Uint32Array(N);
  }
  function metric(k) { var m = U.mode; return m === 'mult' ? C.fMult[k] : m === 'fam' ? C.fFam[k] : m === 'pr' ? C.fPr[k] : m === 'co' ? C.fCo[k] : 0; }
  function colorize() {
    var N = C.N, col = new Array(N), k, v, a, h, base = U.alpha, selCell = selCellIndex(), exp = 1 / Number(M.p);
    for (k = 0; k < N; k++) {
      if (U.mode === 'st') { h = 200 + 120 * (C.iz[k] / Math.max(1, C.G - 1)); col[k] = 'hsla(' + h + ',70%,' + (45 + 25 * C.ix[k] / Math.max(1, C.G - 1)) + '%,' + base + ')'; continue; }
      v = metric(k);
      if (v <= 0) col[k] = 'rgba(120,150,190,' + (base * 0.22) + ')';
      else { a = M.indiv ? 1 : Math.min(1, 0.25 + 0.75 * Math.min(1, v / (U.mode === 'mult' ? exp * 2 : 1))); h = U.mode === 'pr' ? 140 : U.mode === 'co' ? 45 : U.mode === 'fam' ? 300 : 20;
        col[k] = 'hsla(' + h + ',90%,' + (U.mode === 'pr' ? 55 : 62) + '%,' + a + ')'; }
    }
    C.col = col;
    var rg = new Float32Array(N * 4), c4, hh, ss, ll, aa, mm;
    for (k = 0; k < N; k++) { mm = /hsla\(([\d.]+),(\d+)%,([\d.]+)%,([\d.]+)\)/.exec(col[k]);
      if (mm) { c4 = hsl2rgb(+mm[1], +mm[2] / 100, +mm[3] / 100); rg[4 * k] = c4[0]; rg[4 * k + 1] = c4[1]; rg[4 * k + 2] = c4[2]; rg[4 * k + 3] = +mm[4]; }
      else { mm = /rgba\((\d+),(\d+),(\d+),([\d.]+)\)/.exec(col[k]); rg[4 * k] = mm[1] / 255; rg[4 * k + 1] = mm[2] / 255; rg[4 * k + 2] = mm[3] / 255; rg[4 * k + 3] = +mm[4]; } }
    C.rgba = rg; if (GL.on) glUpload();
  }
  function hsl2rgb(h, s, l) { h = ((h % 360) + 360) % 360 / 360; var q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q; function f(t) { if (t < 0) t += 1; if (t > 1) t -= 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < 1 / 2 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; } return [f(h + 1 / 3), f(h), f(h - 1 / 3)]; }
  function selCellIndex() {
    if (M.sel === null) return -1; var c = TT.inv(M.L, M.B, M.sel); if (!TT.enDominio(M.L, M.B, M.sel)) return -1;
    return cellOfCoord(Number(c.x), C.B, C.G) + C.G * (cellOfCoord(Number(c.y), C.B, C.G) + C.G * cellOfCoord(Number(c.z), C.B, C.G));
  }

  /* ===== Toroide: generadores (índice → (u,v) por T-RNAVE) o dominio (u=x, v=y+B·z) ===== */
  var TOR = { gen: [], dom: null, coll: [], src: '', nota: '' };
  function isPts() { return U.torKind === 'gen' || U.torKind === 'lab' || U.torKind === 'uis' || U.torKind === 'prim'; }
  function AD() { return window.TTAC_ADAPTADOR || null; }
  function buildTorus() {
    var bp = basePrimes(), Ng = Math.min(U.Ng, 4000), Ct = Math.max(2, U.Ct), Ht = Math.ceil(Ng / Ct), gen = [], i;
    TOR.coll = []; TOR.src = Lg('primos base locales (criba ≤ 10^6)', 'local base primes (sieve ≤ 10^6)'); TOR.nota = '';
    if (U.torKind === 'gen') { for (i = 0; i < Ng; i++) gen.push({ q: bp[i], u: i % Ct, v: Math.floor(i / Ct) % Ht }); }
    else {                                   /* modalidades por residuo r = n mod (Ct·Ht), BigInt exacto; las colisiones se listan, no se ocultan */
      var Mt = BigInt(Ct) * BigInt(Ht), lista = [], ad = AD();
      if (U.torKind === 'lab') {
        var a0 = M.L < 2n ? 2 : Number(M.L), b0 = Number(M.L + M.K); TOR.src = Lg('primos del Laboratorio (window.__labCompute) en [L, L+B³)', 'Lab primes (window.__labCompute) in [L, L+B³)');
        if (!ad || !ad.capacidades().lab) TOR.nota = Lg('motor del Laboratorio no disponible', 'Lab engine not available');
        else if (M.L + M.K > 5000000n) TOR.nota = Lg('L+B³ > 5·10^6: el motor del Laboratorio no cubre este dominio; no se inventan primos.', 'L+B³ > 5·10^6: the Lab engine does not cover this domain; no primes are invented.');
        else { var pl = ad.primosLab(a0, b0); if (pl.ok) lista = pl.primos; else TOR.nota = pl.motivo; }
      } else if (U.torKind === 'uis') {
        TOR.src = Lg('primos certificados (verificador UIS vía adaptador)', 'certified primes (UIS verifier via adapter)');
        if (!ad || !ad.capacidades().uis) TOR.nota = Lg('verificador UIS no disponible: no se muestra ningún primo sin verificar', 'UIS verifier unavailable: no unverified prime is shown');
        else { lista = ad.registro().map(function (x) { return x.N; }); if (!lista.length) TOR.nota = Lg('ningún certificado aceptado todavía', 'no certificate accepted yet'); }
      } else if (U.torKind === 'prim') {
        var P = TT.primorial(M.j); TOR.src = Lg('residuos coprimos con P_j = ', 'residues coprime to P_j = ') + P;
        if (P > 100000n) TOR.nota = Lg('P_j demasiado grande para enumerar', 'P_j too large to enumerate'); else { for (var rr = 1n; rr < P; rr++) if (TT.gcd(rr, P) === 1n) { lista.push(rr); if (lista.length >= 4000) { TOR.nota = Lg('se muestran los primeros 4000 residuos', 'first 4000 residues shown'); break; } } }
      }
      if (lista.length > 4000) { lista = lista.slice(0, 4000); TOR.nota += ' ' + Lg('(se muestran los primeros 4000)', '(first 4000 shown)'); }
      var cmap = {};
      lista.forEach(function (n) { var r = n % Mt, key = r.toString(); (cmap[key] = cmap[key] || []).push(n); gen.push({ q: n <= 9007199254740991n ? Number(n) : NaN, big: n, u: Number(r % BigInt(Ct)), v: Number(r / BigInt(Ct)) }); });
      Object.keys(cmap).forEach(function (k) { if (cmap[k].length > 1) TOR.coll.push({ r: k, n: cmap[k] }); });
    }
    TOR.gen = gen; TOR.Ct = Ct; TOR.Ht = Ht;
    /* dominio: Cg×Hg celdas con partición exacta; densidad de la métrica solo si hubo recorrido del dominio */
    var B = C.B, Cg = Math.min(B, 48), Hg = Math.min(B * B, 36), dm = new Float32Array(Cg * Hg), cnt = new Float32Array(Cg * Hg);
    if (M.sieve && B * B <= 200000) {
      var K = M.sieve.K, spf = M.sieve.spf, Ln = M.sieve.L, p = Number(M.p), cu = new Uint16Array(B), cv = new Uint16Array(B * B), rp = Ln % p, xx = 0, vv = 0, n, f, cell;
      for (i = 0; i < B; i++) cu[i] = cellOfCoord(i, B, Cg); for (i = 0; i < B * B; i++) cv[i] = cellOfCoord(i, B * B, Hg);
      for (i = 0; i < K; i++) { n = Ln + i; cell = cu[xx] + Cg * cv[vv]; cnt[cell]++;
        f = U.mode === 'mult' ? rp === 0 : U.mode === 'fam' ? (spf[i] === p && n >= p * p) : U.mode === 'pr' ? (spf[i] === 0 && n >= 2) : false; if (f) dm[cell]++;
        if (++rp === p) rp = 0; if (++xx === B) { xx = 0; vv++; } }
      for (i = 0; i < dm.length; i++) dm[i] = cnt[i] ? dm[i] / cnt[i] : 0; TOR.dom = { Cg: Cg, Hg: Hg, d: dm, has: true };
    } else TOR.dom = { Cg: Cg, Hg: Hg, d: dm, has: false };
  }
  function torusPoint(u, v, Cn, Hn, spin) {    /* toroide con eje vertical: (u,v) → (θ,φ) */
    var th = 2 * Math.PI * (u + 0.5) / Cn + spin, ph = 2 * Math.PI * (v + 0.5) / Hn, R = 2.1, r = 0.55, w = R + r * Math.cos(ph);
    return [w * Math.cos(th), r * Math.sin(ph), w * Math.sin(th)];
  }

  /* ===== Información exacta (BigInt) ===== */
  function infoPanel() {
    var B = M.B, L = M.L, p = M.p, o = [];
    o.push(['T-TAC-01', Lg('Dominio', 'Domain'), '[' + fmtB(L) + ', ' + fmtB(L + M.K - 1n) + ']  ·  B³ = ' + fmtB(M.K)]);
    o.push(['T-TAC-03', Lg('Frontera / interior', 'Boundary / interior'), 'S(B) = 6B²−12B+8 = ' + fmtB(TT.fronteraCerrada(B)) + '  ·  I(B) = (B−2)³ = ' + fmtB(TT.interior(B))]);
    if (B % 2n === 1n) { var r = (B - 1n) / 2n; o.push(['T-TAC-04', Lg('Capas concéntricas', 'Concentric layers'), 'r = ' + fmtB(r) + ' · S_k = 24k²+2 · S_r = ' + fmtB(TT.capa(r))]); }
    o.push(['T-TAC-06', Lg('Simetría central', 'Central symmetry'), 'n + n′ = 2L + B³ − 1 = ' + fmtB(2n * L + M.K - 1n) + (TT.centro(L, B) !== null ? '  ·  n_c = ' + fmtB(TT.centro(L, B)) : '  ·  ' + Lg('B par: centro entre 8 posiciones', 'B even: centre between 8 positions'))]);
    var or = TT.orientacion(L, B, p); o.push(['T-TAC-08', Lg('Orientación modular', 'Modular orientation'), 'B ≡ ' + or.b + ' (mod ' + p + ') → ' + or.tipo + '  ·  x + ' + or.b + 'y + ' + or.b2 + 'z ≡ ' + or.rhs + ' (mod ' + p + ')']);
    o.push(['T-TAC-07', Lg('Incidencias de p', 'Incidences of p'), Lg('múltiplos de ', 'multiples of ') + p + Lg(' en el cubo = ', ' in the cube = ') + fmtB(TT.multiplos(p, L, L + M.K - 1n)) + '  (⌊U/p⌋ − ⌊(L−1)/p⌋)']);
    if (classify(p).st === 'primo' && p > 3000n) o.push(['T-TAC-11/12', Lg('Periodicidad / ocupación T-PART', 'T-PART periodicity / occupancy'), Lg('p > 3000: valores explícitos no calculados en el hilo principal (W_p tiene miles de cifras); use el experimento E-11 (Worker).', 'p > 3000: explicit values not computed on the main thread (W_p has thousands of digits); use experiment E-11 (Worker).')]);
    else if (classify(p).st === 'primo') { o.push(['T-TAC-11', Lg('Periodicidad factorial', 'Factorial periodicity'), 'W_p = ' + fmtB(TT.W(p)) + ' · P_p = pW_p = ' + fmtB(TT.periodo(p)) + ' · O_p = φ(W_p) = ' + fmtB(TT.ocupacionPeriodo(p))]);
      o.push(['T-TAC-12', Lg('Ocupación T-PART (Möbius)', 'T-PART occupancy (Möbius)'), 'O_p(L,U) = ' + fmtB(TT.ocupacionFamilia(p, L, L + M.K - 1n))]); }
    var pj = TT.primorial(M.j); o.push(['T-TAC-13/14', Lg('Nivel primorial', 'Primorial level'), 'j = ' + M.j + ' · P_j = ' + fmtB(pj) + ' · φ(P_j) = ' + fmtB(TT.phiPrimorial(M.j)) + ' · ρ = ' + (Number(TT.phiPrimorial(M.j) * 1000000n / pj) / 10000).toFixed(4) + ' %']);
    var Mc = BigInt(TOR.Ct) * BigInt(TOR.Ht), q = p, ob = TT.orbitas(Mc, q); o.push(['T-TAC-10', Lg('Toroide generador (paso = primo seleccionado p)', 'Generator torus (step = selected prime p)'), 'M = ' + fmtB(Mc) + ' · q = ' + q + ' → ' + fmtB(ob.D) + ' ' + Lg('órbita(s) de longitud ', 'orbit(s) of length ') + fmtB(ob.T)]);
    o.push(['T-TAC-10c', Lg('Fuente del toroide', 'Torus source'), (TOR.src || '') + ' · ' + TOR.gen.length + Lg(' puntos', ' points') + (TOR.coll.length ? ' · ' + Lg('colisiones de residuo: ', 'residue collisions: ') + TOR.coll.length + ' [' + TOR.coll.slice(0, 5).map(function (c) { return 'r=' + c.r + ': ' + c.n.slice(0, 4).join(', ') + (c.n.length > 4 ? '…' : ''); }).join(' | ') + (TOR.coll.length > 5 ? ' …' : '') + ']' : '') + (TOR.nota ? ' · ⚠ ' + TOR.nota : '')]);
    var C0 = B, H0 = B * B; o.push(['T-TAC-09', Lg('Toroide de dominio', 'Domain torus'), 'C = B = ' + fmtB(C0) + ' · H = B² = ' + fmtB(H0) + ' · u = x, v = y + B·z']);
    $('tt-info').innerHTML = o.map(function (r) { return '<div class="tt-row"><span class="tt-id">' + r[0] + '</span><b>' + esc(r[1]) + '</b><span>' + esc(r[2]) + '</span></div>'; }).join('');
  }
  function selInfo() {
    var el = $('tt-sel'); if (M.sel === null) { el.innerHTML = '<span class="tt-dim">' + Lg('Ningún entero seleccionado. Haz clic en una celda del cubo o usa «Ir a n».', 'No integer selected. Click a cube cell or use “Go to n”.') + '</span>'; return; }
    var n = M.sel, L = M.L, B = M.B, h = [], inD = TT.enDominio(L, B, n), cl = M.selCl || classify(n);
    h.push('<b>n = ' + fmtB(n) + '</b> <span class="tt-dim">(' + n.toString().length + ' ' + Lg('cifras', 'digits') + ')</span>');
    if (inD) { var c = TT.inv(L, B, n), s = TT.simetrico(L, B, n), cs = TT.inv(L, B, s), t = TT.aToroide(L, B, n);
      h.push('T-TAC-01: (x,y,z) = (' + c.x + ', ' + c.y + ', ' + c.z + ')  ←  n = L + x + B·y + B²·z');
      h.push('T-TAC-06: n′ = ' + fmtB(s) + '  (' + cs.x + ', ' + cs.y + ', ' + cs.z + ')');
      h.push('T-TAC-09: (u,v) = (' + t.u + ', ' + t.v + ')');
      var memb = []; if (TT.esFrontera(L, B, n)) memb.push(Lg('frontera', 'boundary')); else memb.push(Lg('interior', 'interior'));
      memb.push('z=' + c.z, 'y=' + c.y, 'x=' + c.x); if (c.x === c.y) memb.push('x=y'); if (c.x === c.z) memb.push('x=z'); if (c.y === c.z) memb.push('y=z'); if (B % 2n === 1n) memb.push(Lg('capa ', 'layer ') + TT.capaDe(L, B, n));
      h.push(Lg('Secciones y capas: ', 'Sections and layers: ') + memb.join(' · '));
    } else h.push('<span class="tt-warn">' + Lg('Fuera del dominio visible actual: la identidad se conserva, pero n no pertenece a [L, L+B³−1].', 'Outside the current visible domain: the identity is kept, but n is not in [L, L+B³−1].') + '</span>');
    if (M.selRegion) { var R = M.selRegion, card = BigInt(R.x1 - R.x0) * BigInt(R.y1 - R.y0) * BigInt(R.z1 - R.z0), mm = multiplosCaja(R, Number(M.p), Number(M.L % M.p), Number(M.B % M.p), Number(M.B * M.B % M.p), 4000000);
      h.push('<span class="tt-warn">' + Lg('Celda agregada: región x∈[', 'Aggregated cell: region x∈[') + R.x0 + ',' + (R.x1 - 1) + '] y∈[' + R.y0 + ',' + (R.y1 - 1) + '] z∈[' + R.z0 + ',' + (R.z1 - 1) + '] · |R| = ' + fmtB(card) + Lg(' enteros · múltiplos de p en R = ', ' integers · multiples of p in R = ') + (mm === null ? Lg('no calculado (región demasiado grande para el hilo principal)', 'not computed (region too large for the main thread)') : mm) + '</span>');
      h.push(Lg('El entero mostrado es el primero de la región (n₀ = esquina mínima); no representa a toda la celda. Use «Ir a n» para elegir otro entero concreto.', 'The integer shown is the first of the region (n₀ = minimum corner); it does not represent the whole cell. Use “Go to n” to pick another concrete integer.')); }
    h.push(Lg('Clasificación: ', 'Classification: ') + (cl.st === 'nd' ? '<span class="tt-warn">' : '<span>') + esc(cl.txt) + '</span>');
    if (cl.fac.length) { var gi = cl.fac.map(function (f) { var idx = TOR.gen.findIndex(function (g) { return g.q === f[0]; }); return f[0] + (idx >= 0 ? ' (' + Lg('toroide ', 'torus ') + '(' + TOR.gen[idx].u + ',' + TOR.gen[idx].v + '))' : ' (' + Lg('fuera de los generadores mostrados', 'not among shown generators') + ')'); }); h.push(Lg('Factores primos conocidos en el toroide: ', 'Known prime factors on the torus: ') + gi.join(', ')); }
    el.innerHTML = h.map(function (s) { return '<div>' + s + '</div>'; }).join('');
  }


  /* ===== Renderizador WebGL2 instanciado (alternativa medible a Canvas 2D). Misma proyección; las celdas siguen ordenadas por profundidad. ===== */
  var GL = { on: false, ok: null, gl: null, cv: null, prog: null, vao: null, ibuf: null, qbuf: null, cap: 0, data: null, loc: {}, u: {} };
  function glInit() {
    if (GL.ok !== null) return GL.ok;
    try {
      var c = $('tt-gl'), g = c && c.getContext('webgl2', { premultipliedAlpha: true, antialias: false, alpha: true }); if (!g) { GL.ok = false; return false; }
      function sh(t, s) { var o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(o)); return o; }
      var vs = '#version 300 es\nin vec2 aCorner; in vec3 aPos; in vec3 aDir; in vec4 aCol; uniform vec3 uR0, uR1, uR2; uniform vec2 uWH, uPan; uniform float uSep, uScale, uHalf, uDist; out vec4 vCol;\nvoid main(){ vec3 p = aPos + aDir * uSep * 0.5; vec3 v = vec3(dot(uR0,p), dot(uR1,p), dot(uR2,p)); float f = uScale * uDist / (uDist + v.z + 0.0001); vec2 s = vec2(uWH.x*0.5 + uPan.x + v.x*f, uWH.y*0.5 + uPan.y - v.y*f) + aCorner * uHalf * f; gl_Position = vec4(s.x/uWH.x*2.0-1.0, 1.0-s.y/uWH.y*2.0, 0.0, 1.0); vCol = aCol; }';
      var fs = '#version 300 es\nprecision mediump float; in vec4 vCol; out vec4 o; void main(){ o = vec4(vCol.rgb * vCol.a, vCol.a); }';
      var pr = g.createProgram(); g.attachShader(pr, sh(g.VERTEX_SHADER, vs)); g.attachShader(pr, sh(g.FRAGMENT_SHADER, fs)); g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(pr));
      GL.gl = g; GL.cv = c; GL.prog = pr; GL.vao = g.createVertexArray(); g.bindVertexArray(GL.vao);
      GL.qbuf = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, GL.qbuf); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), g.STATIC_DRAW);
      var a = g.getAttribLocation(pr, 'aCorner'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
      GL.ibuf = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, GL.ibuf);
      [['aPos', 3, 0], ['aDir', 3, 12], ['aCol', 4, 24]].forEach(function (t) { var l = g.getAttribLocation(pr, t[0]); g.enableVertexAttribArray(l); g.vertexAttribPointer(l, t[1], g.FLOAT, false, 40, t[2]); g.vertexAttribDivisor(l, 1); });
      ['uR0', 'uR1', 'uR2', 'uWH', 'uPan', 'uSep', 'uScale', 'uHalf', 'uDist'].forEach(function (n) { GL.u[n] = g.getUniformLocation(pr, n); });
      g.bindVertexArray(null); GL.ok = true;
    } catch (e) { GL.ok = false; GL.err = String(e.message || e); }
    return GL.ok;
  }
  function glUpload() { /* los datos por celda no cambian con la cámara; solo se reordenan al dibujar */ }
  function glRelease() { if (!GL.gl) return; var g = GL.gl; try { g.deleteBuffer(GL.ibuf); g.deleteBuffer(GL.qbuf); g.deleteVertexArray(GL.vao); g.deleteProgram(GL.prog); } catch (e) {} GL.ok = null; GL.gl = null; GL.data = null; GL.cap = 0; }
  function glDraw(arr, n, mC, sep, sz) {
    var g = GL.gl, dpr = Math.min(2, window.devicePixelRatio || 1), bw = Math.round(W * dpr), bh = Math.round(H * dpr);
    if (GL.cv.width !== bw || GL.cv.height !== bh) { GL.cv.width = bw; GL.cv.height = bh; }
    g.viewport(0, 0, bw, bh); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    if (GL.cap < n) { GL.cap = Math.max(n, C.N); GL.data = new Float32Array(GL.cap * 10); }
    var d = GL.data, o = 0, k, i, rg = C.rgba;
    for (i = 0; i < n; i++) { k = arr[i]; d[o++] = C.cx[k]; d[o++] = C.cy[k]; d[o++] = C.cz[k]; d[o++] = C.dx[k]; d[o++] = C.dy[k]; d[o++] = C.dz[k]; d[o++] = rg[4 * k]; d[o++] = rg[4 * k + 1]; d[o++] = rg[4 * k + 2]; d[o++] = rg[4 * k + 3]; }
    g.useProgram(GL.prog); g.bindVertexArray(GL.vao); g.bindBuffer(g.ARRAY_BUFFER, GL.ibuf); g.bufferData(g.ARRAY_BUFFER, d.subarray(0, n * 10), g.DYNAMIC_DRAW);
    g.uniform3f(GL.u.uR0, mC[0], mC[1], mC[2]); g.uniform3f(GL.u.uR1, mC[3], mC[4], mC[5]); g.uniform3f(GL.u.uR2, mC[6], mC[7], mC[8]);
    g.uniform2f(GL.u.uWH, W, H); g.uniform2f(GL.u.uPan, V.px, V.py); g.uniform1f(GL.u.uSep, sep); g.uniform1f(GL.u.uScale, Math.min(W, H) * 0.34 * V.zoom); g.uniform1f(GL.u.uHalf, sz * 0.5 * (M.indiv ? 0.8 : 0.92)); g.uniform1f(GL.u.uDist, DIST);
    g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, 4, n); g.bindVertexArray(null);
  }
  function setRenderer(kind) {
    var want = kind === 'gl' && glInit();
    if (kind === 'gl' && !want) { $('tt-rend').value = 'canvas'; $('tt-rendmsg').textContent = Lg('WebGL2 no disponible: se mantiene Canvas 2D.', 'WebGL2 unavailable: keeping Canvas 2D.') + (GL.err ? ' ' + GL.err : ''); }
    else $('tt-rendmsg').textContent = want ? 'WebGL2 ' + Lg('instanciado', 'instanced') : 'Canvas 2D';
    GL.on = !!want; $('tt-gl').style.display = want ? 'block' : 'none'; $('tt-cv').style.background = want ? 'transparent' : '#050d1a'; V.dirty = true; request();
  }

  /* ===== Motor de renderizado (solo geometría gráfica; cámara y animación no recalculan matemática) ===== */
  var cv, ctx, W = 0, H = 0, proj = null;
  function resize() { if (!cv) return; var r = cv.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1); W = Math.max(200, Math.round(r.width)); H = Math.round(r.height); cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); V.dirty = true; request(); }
  function rotMat(ay) {
    var d = Math.PI / 180, a = V.rx * d, b = (V.ry + ay) * d, c = V.rz * d, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
    /* R = Rz · Rx · Ry */
    var m00 = cc * cb - sc * sa * sb, m01 = -sc * ca, m02 = cc * sb + sc * sa * cb, m10 = sc * cb + cc * sa * sb, m11 = cc * ca, m12 = sc * sb - cc * sa * cb, m20 = -ca * sb, m21 = sa, m22 = ca * cb;
    return [m00, m01, m02, m10, m11, m12, m20, m21, m22];
  }
  var DIST = 5.2;
  function P3(m, x, y, z) { var X = m[0] * x + m[1] * y + m[2] * z, Y = m[3] * x + m[4] * y + m[5] * z, Z = m[6] * x + m[7] * y + m[8] * z, f = Math.min(W, H) * 0.34 * V.zoom * DIST / (DIST + Z + 0.0001); return [W / 2 + V.px + X * f, H / 2 + V.py - Y * f, Z, f]; }
  function draw() {
    if (!ctx || !C) return; V.draws++;
    ctx.clearRect(0, 0, W, H); if (GL.on && !U.cube) { GL.gl.clearColor(0, 0, 0, 0); GL.gl.clear(GL.gl.COLOR_BUFFER_BIT); } var mC = rotMat(V.auto), mT = rotMat(V.sync ? V.auto : V.tauto), k, i, n = C.nvis, q;
    var sep = U.sep * 1.2, sz = C.sz;
    proj = { ids: [], x: [], y: [], r: [] };
    /* —— toroide (detrás o delante según profundidad: se dibuja primero sus puntos con z>0) —— */
    var torPts = [];
    if (U.torus) {
      if (isPts()) { var sel = selFactors(); TOR.gen.forEach(function (g, gi) { var pt = torusPoint(g.u, g.v, TOR.Ct, TOR.Ht, 0), s = P3(mT, pt[0], pt[1], pt[2]); torPts.push({ s: s, c: g.q === Number(M.p) ? '#ffd24a' : sel[g.q] ? '#ff6bd5' : 'rgba(110,200,255,0.75)', r: (g.q === Number(M.p) || sel[g.q]) ? 5 : 2.2, g: g }); }); }
      else { var D = TOR.dom; for (var vv = 0; vv < D.Hg; vv++) for (var uu = 0; uu < D.Cg; uu++) { var pt2 = torusPoint(uu, vv, D.Cg, D.Hg, 0), s2 = P3(mT, pt2[0], pt2[1], pt2[2]), dv = D.d[uu + D.Cg * vv]; torPts.push({ s: s2, c: D.has && dv > 0 ? 'hsla(' + (U.mode === 'pr' ? 140 : 20) + ',90%,60%,' + Math.min(1, 0.25 + dv * (U.mode === 'mult' ? Number(M.p) : 1) * 0.5) + ')' : 'hsla(' + (210 + 90 * uu / D.Cg) + ',60%,55%,0.55)', r: Math.max(2, s2[3] * 0.045) }); } }
      torPts.sort(function (a, b) { return b.s[2] - a.s[2]; });
      if (U.cube && !GL.on) torPts.forEach(function (t) { if (t.s[2] > 0) { ctx.fillStyle = t.c; ctx.beginPath(); ctx.arc(t.s[0], t.s[1], t.r, 0, 6.2832); ctx.fill(); } });
    }
    /* —— ejes —— */
    if (U.axes) { var ax = [[1.3, 0, 0, '#ff5d5d', 'x'], [0, 1.3, 0, '#5dff8a', 'y'], [0, 0, 1.3, '#5da8ff', 'z']], o0 = P3(mC, -1.1, -1.1, -1.1); ax.forEach(function (a) { var e = P3(mC, -1.1 + a[0] * 0.9, -1.1 + a[1] * 0.9, -1.1 + a[2] * 0.9); ctx.strokeStyle = a[3]; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(o0[0], o0[1]); ctx.lineTo(e[0], e[1]); ctx.stroke(); ctx.fillStyle = a[3]; ctx.font = '11px ui-monospace,monospace'; ctx.fillText(a[4], e[0] + 3, e[1] - 3); }); }
    /* —— cubo (celdas ordenadas por profundidad) —— */
    var pos = new Float32Array(n * 3);
    if (U.cube) {
      var dep = C.depth, ord = C.order, vis = C.vis;
      for (i = 0; i < n; i++) { k = vis[i]; var x = C.cx[k] + C.dx[k] * sep * 0.5, y = C.cy[k] + C.dy[k] * sep * 0.5, z = C.cz[k] + C.dz[k] * sep * 0.5; dep[k] = mC[6] * x + mC[7] * y + mC[8] * z; }
      var arr = Array.prototype.slice.call(vis, 0, n); arr.sort(function (a, b) { return dep[b] - dep[a]; });
      var selK = selCellIndex(), cSel = null;
      for (i = 0; i < n; i++) { k = arr[i]; var X = C.cx[k] + C.dx[k] * sep * 0.5, Y = C.cy[k] + C.dy[k] * sep * 0.5, Zc = C.cz[k] + C.dz[k] * sep * 0.5, s = P3(mC, X, Y, Zc), px = sz * 0.5 * s[3] * (M.indiv ? 0.8 : 0.92);
        if (!GL.on) { ctx.fillStyle = C.col[k]; ctx.fillRect(s[0] - px, s[1] - px, px * 2, px * 2); }
        proj.ids.push(k); proj.x.push(s[0]); proj.y.push(s[1]); proj.r.push(Math.max(px, 2));
        if (k === selK) cSel = s; }
      if (GL.on) glDraw(arr, n, mC, sep * 0.5 * 2 / 1, sz);
      if (selK >= 0 && cSel) { var rr = Math.max(7, sz * 0.5 * cSel[3] + 4); ctx.lineWidth = 3; ctx.strokeStyle = '#000'; ctx.strokeRect(cSel[0] - rr, cSel[1] - rr, rr * 2, rr * 2); ctx.lineWidth = 1.6; ctx.strokeStyle = '#fff'; ctx.strokeRect(cSel[0] - rr, cSel[1] - rr, rr * 2, rr * 2); }
      else if (M.sel !== null) { ctx.fillStyle = '#ffd24a'; ctx.font = 'bold 12px ui-monospace,monospace'; ctx.fillText(Lg('n seleccionado fuera del dominio visible (identidad conservada)', 'selected n outside the visible domain (identity kept)'), 10, 18); }
      /* centro geométrico */
      if (U.center && M.B % 2n === 1n && C.G % 2 === 1) { var cc2 = P3(mC, C.dx[(C.N - 1) / 2] * sep * 0.5, C.dy[(C.N - 1) / 2] * sep * 0.5, C.dz[(C.N - 1) / 2] * sep * 0.5); ctx.strokeStyle = '#ffd24a'; ctx.beginPath(); ctx.moveTo(cc2[0] - 7, cc2[1]); ctx.lineTo(cc2[0], cc2[1] - 7); ctx.lineTo(cc2[0] + 7, cc2[1]); ctx.lineTo(cc2[0], cc2[1] + 7); ctx.closePath(); ctx.stroke(); }
      /* conexiones con significado aritmético: (a) entero seleccionado → sus factores primos en el toroide; (b) primo seleccionado → celdas incidentes (máx. 250) */
      if (U.conns && U.torus) {
        if (M.sel !== null && selK >= 0 && cSel && isPts()) { var fs = selFactors(); torPts.forEach(function (t) { if (t.g && fs[t.g.q]) { ctx.strokeStyle = 'rgba(255,107,213,0.9)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(cSel[0], cSel[1]); ctx.lineTo(t.s[0], t.s[1]); ctx.stroke(); } }); }
        else if (isPts() && !M.multOK) { ctx.fillStyle = '#ffd24a'; ctx.font = '11px ui-monospace,monospace'; ctx.fillText(Lg('conexiones del primo p: incidencia exacta aún no disponible', 'prime-p connections: exact incidence not yet available'), 10, 34); }
        else if (isPts() && M.multOK) { var tp = torPts.filter(function (t) { return t.g && t.g.q === Number(M.p); })[0]; if (tp) { var drawn = 0; ctx.strokeStyle = 'rgba(255,210,74,0.16)'; ctx.lineWidth = 0.7; for (i = 0; i < n && drawn < 250; i++) { k = arr[i]; if (C.fMult[k] > 0) { var s3 = P3(mC, C.cx[k] + C.dx[k] * sep * 0.5, C.cy[k] + C.dy[k] * sep * 0.5, C.cz[k] + C.dz[k] * sep * 0.5); ctx.beginPath(); ctx.moveTo(tp.s[0], tp.s[1]); ctx.lineTo(s3[0], s3[1]); ctx.stroke(); drawn++; } } } }
      }
      if (U.torus) torPts.forEach(function (t) { if (GL.on || t.s[2] <= 0) { ctx.fillStyle = t.c; ctx.beginPath(); ctx.arc(t.s[0], t.s[1], t.r, 0, 6.2832); ctx.fill(); } });
    } else if (U.torus) torPts.forEach(function (t) { ctx.fillStyle = t.c; ctx.beginPath(); ctx.arc(t.s[0], t.s[1], t.r, 0, 6.2832); ctx.fill(); });
    /* toroide: puntos seleccionables */
    if (U.torus && isPts()) torPts.forEach(function (t) { if (!isFinite(t.g.q) || t.g.q > 10000000) return; proj.ids.push(-1 - t.g.q); proj.x.push(t.s[0]); proj.y.push(t.s[1]); proj.r.push(6); });
  }
  /* Selección: la clasificación se calcula UNA vez al cambiar n (no por fotograma). */
  function setSel(n, region) { M.sel = n; M.selRegion = region || null; M.selCl = n === null ? null : classify(n); M.selFac = {}; if (M.selCl) M.selCl.fac.forEach(function (f) { M.selFac[f[0]] = 1; }); }
  function selFactors() { return M.selFac || {}; }
  /* multiplos de p en una caja de enteros: aritmética exacta por fila (progresión aritmética), sin tamiz */
  function multiplosCaja(bx, p, Lp, Bp, B2p, capRows) {
    var rows = (bx.y1 - bx.y0) * (bx.z1 - bx.z0); if (rows > capRows) return null; var tot = 0, y, z, r, t;
    for (z = bx.z0; z < bx.z1; z++) for (y = bx.y0; y < bx.y1; y++) { r = (Lp + Bp * y % p + B2p * z % p) % p; t = (p - r) % p; tot += Math.floor((bx.x1 - 1 - t) / p) - Math.floor((bx.x0 - 1 - t) / p); }
    return tot;
  }
  function request() { if (!V.raf) V.raf = requestAnimationFrame(tick); }
  function tick(ts) {
    V.raf = 0; if (!$('view-tor') || $('view-tor').classList.contains('hidden')) return;
    var dt = V.last ? Math.min(0.1, (ts - V.last) / 1000) : 0; V.last = ts; V.frames++;
    if (V.playing && !V.user) { V.auto += V.dir * V.speed * dt; V.tauto += V.dir * V.speed * dt * V.tratio; V.dirty = true; }
    if (V.dirty) { V.dirty = false; draw(); $('tt-angle').textContent = Math.round(((V.auto % 360) + 360) % 360) + '°'; }
    if (V.playing && !V.user) request(); else V.last = 0;
    $('tt-raf').textContent = (V.playing ? Lg('animando', 'animating') : Lg('en pausa (sin renderizado continuo)', 'paused (no continuous rendering)'));
  }

  /* ===== Interacción (ratón, táctil, pinza) ===== */
  var ptrs = {}, dragInfo = null, pinch0 = 0, zoom0 = 1;
  function wireCanvas() {
    cv.addEventListener('pointerdown', function (e) { try { cv.setPointerCapture(e.pointerId); } catch (x) {} ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; var ids = Object.keys(ptrs); V.user = true;
      if (ids.length === 2) { var a = ptrs[ids[0]], b = ptrs[ids[1]]; pinch0 = Math.hypot(a.x - b.x, a.y - b.y); zoom0 = V.zoom; dragInfo = null; } else dragInfo = { x: e.clientX, y: e.clientY, moved: false, pan: e.shiftKey || e.button === 2 }; });
    cv.addEventListener('pointermove', function (e) { if (!ptrs[e.pointerId]) return; var pr = ptrs[e.pointerId], ids = Object.keys(ptrs);
      if (ids.length === 2) { ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; var a = ptrs[ids[0]], b = ptrs[ids[1]]; V.zoom = Math.max(0.2, Math.min(8, zoom0 * Math.hypot(a.x - b.x, a.y - b.y) / (pinch0 || 1))); $('tt-zoom').value = V.zoom; V.dirty = true; request(); return; }
      var dx = e.clientX - pr.x, dy = e.clientY - pr.y; ptrs[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (dragInfo) { if (Math.abs(e.clientX - dragInfo.x) + Math.abs(e.clientY - dragInfo.y) > 4) dragInfo.moved = true; if (dragInfo.moved) { if (dragInfo.pan) { V.px += dx; V.py += dy; } else { V.ry += dx * 0.5; V.rx += dy * 0.5; syncSliders(); } V.dirty = true; request(); } } });
    function up(e) { var had = dragInfo; delete ptrs[e.pointerId]; if (!Object.keys(ptrs).length) { V.user = false; if (V.playing) request(); if (had && !had.moved) pick(e); dragInfo = null; } }
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', function (e) { e.preventDefault(); V.zoom = Math.max(0.2, Math.min(8, V.zoom * (e.deltaY < 0 ? 1.1 : 1 / 1.1))); $('tt-zoom').value = V.zoom; V.dirty = true; request(); }, { passive: false });
    cv.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  }
  function pick(e) {
    if (!proj) return; var r = cv.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, best = -1, bd = 1e9, i;
    for (i = proj.ids.length - 1; i >= 0; i--) { var d = Math.hypot(proj.x[i] - mx, proj.y[i] - my); if (d <= proj.r[i] + 4 && (proj.ids[i] < 0 ? d - 100 : d) < bd) { bd = proj.ids[i] < 0 ? d - 100 : d; best = i; } }
    if (best < 0) return; var id = proj.ids[best];
    if (id < 0) { var q = -1 - id; $('tt-p').value = q; recompute(); return; }        /* clic en un primo del toroide → p seleccionado */
    var G = C.G, B = C.B, x = C.ix[id], y = C.iy[id], z = C.iz[id], x0 = part(x, B, G), y0 = part(y, B, G), z0 = part(z, B, G);
    setSel(TT.dir(M.L, M.B, BigInt(x0), BigInt(y0), BigInt(z0)), M.indiv ? null : { x0: x0, x1: part(x + 1, B, G), y0: y0, y1: part(y + 1, B, G), z0: z0, z1: part(z + 1, B, G) }); colorize(); selInfo(); V.dirty = true; request();
  }
  function goTo() {
    var raw = $('tt-go').value.trim(), msg = '';
    if (!(/^[0-9]+$/.test(raw) || /^[0-9]{1,3}([ .,_][0-9]{3})+$/.test(raw))) msg = Lg('Entrada no válida: solo un entero no negativo (separadores de miles bien formados).', 'Invalid input: only a non-negative integer (well-formed thousands separators).');
    if (msg) { $('tt-go').style.outline = '2px solid #ef4444'; $('tt-err').textContent = msg; return; }
    $('tt-go').style.outline = ''; $('tt-err').textContent = ''; setSel(BigInt(raw.replace(/[ .,_]/g, ''))); colorize(); selInfo(); V.dirty = true; request();
  }
  function syncSliders() { $('tt-rx').value = Math.round(V.rx); $('tt-ry').value = Math.round(V.ry); $('tt-rz').value = Math.round(V.rz); }

  /* ===== Teoremas: enunciado, hipótesis, demostración, comprobación con los parámetros vigentes ===== */
  function brute(K) { return K <= 200000n; }
  var THEOREMS = [
    ['T-TAC-01', 'Direccionamiento volumétrico', 'Volumetric addressing', 'n = L + x + B·y + B²·z ;  x = (n−L) mod B ;  y = ⌊(n−L)/B⌋ mod B ;  z = ⌊(n−L)/B²⌋', 'B ≥ 2 entero, 0 ≤ x,y,z < B', 'División euclidiana sucesiva; unicidad de cociente y resto ⇒ biyección entre [L, L+B³−1] y {0..B−1}³.', function () {
      var ok = true, c = 0n, K = M.K, L = M.L, B = M.B, step = K > 100000n ? K / 100000n : 1n; for (var i = 0n; i < K; i += step) { var n = L + i, q = TT.inv(L, B, n); if (TT.dir(L, B, q.x, q.y, q.z) !== n) ok = false; c++; } return [ok, c + ' ' + Lg('enteros reversibles', 'integers reversible')]; }],
    ['T-TAC-02', 'Descomposición cuadrática', 'Quadratic decomposition', 'B³ = Σ_{k=0}^{B−1} B² ; secciones horizontal, vertical X, vertical Y, diagonales x=y, x=z, y=z: B² posiciones cada una', 'B ≥ 1', 'Fijar un eje en k parte el cubo en B planos disjuntos de B² puntos; cada diagonal discreta fija una relación entre dos coordenadas y deja libres otras dos de B valores.', function () {
      if (M.B > 40n) return [true, Lg('B > 40: cardinalidad por la forma cerrada B²·B = B³ = ', 'B > 40: cardinality by closed form B²·B = B³ = ') + fmtB(M.B * M.B * M.B)]; var ok = true, B = M.B; ['xy', 'xz', 'yz', 'x', 'y', 'z'].forEach(function (t) { var c = 0n; for (var i = 0n; i < M.K; i++) if (TT.enSeccion(M.L, B, M.L + i, t, 0n)) c++; if (c !== B * B) ok = false; }); return [ok, Lg('6 secciones con B² = ', '6 sections with B² = ') + fmtB(B * B) + Lg(' posiciones (enumeración)', ' positions (enumeration)')]; }],
    ['T-TAC-03', 'Frontera cúbica', 'Cubic boundary', 'S(B) = B³ − (B−2)³ = 6B² − 12B + 8 ;  I(B) = (B−2)³', 'B ≥ 2', 'Expansión de (B−2)³ = B³ − 6B² + 12B − 8.', function () { var S = TT.fronteraCerrada(M.B), ok = S === TT.frontera(M.B), t = ''; if (brute(M.K)) { var c = 0n; for (var i = 0n; i < M.K; i++) if (TT.esFrontera(M.L, M.B, M.L + i)) c++; ok = ok && c === S; t = Lg(' = enumeración', ' = enumeration'); } return [ok, 'S(B) = ' + fmtB(S) + t]; }],
    ['T-TAC-04', 'Capas concéntricas', 'Concentric layers', 'S_k = (2k+1)³ − (2k−1)³ = 24k² + 2 ;  (2r+1)³ = 1 + Σ_{k=1}^{r}(24k²+2)', 'B = 2r+1 impar', 'Diferencia de cubos; suma telescópica.', function () { if (M.B % 2n === 0n) return [true, Lg('B par: no aplica (no hay centro único)', 'B even: n/a (no unique centre)')]; var r = (M.B - 1n) / 2n, s = 1n; for (var k = 1n; k <= r; k++) s += TT.capa(k); return [s === M.K, '1 + Σ = ' + fmtB(s) + ' = B³']; }],
    ['T-TAC-05', 'Crecimiento cúbico recursivo', 'Recursive cubic growth', 'B₀ = p, B_{k+1} = B_k³ ⇒ B_k = p^(3^k)', 'p entero ≥ 2', 'Inducción: (p^(3^k))³ = p^(3^(k+1)).', function () { var p = M.p, ok = true; for (var k = 0; k <= 4; k++) if (TT.crecimiento(p, k) !== TT.crecimientoCerrado(p, k)) ok = false; return [ok, 'B₃ = ' + fmtB(TT.crecimiento(p, 3)).slice(0, 60) + (TT.crecimiento(p, 3).toString().length > 50 ? '…' : '')]; }],
    ['T-TAC-06', 'Simetría central', 'Central symmetry', 'n′ = 2L + B³ − 1 − n ;  n + n′ = 2L + B³ − 1', '', 'Sustituir (x,y,z) ↦ (B−1−x, B−1−y, B−1−z) en la identidad de T-TAC-01.', function () { var ok = true, c = 0, K = M.K, step = K > 50000n ? K / 50000n : 1n; for (var i = 0n; i < K; i += step) { var n = M.L + i, s = TT.simetrico(M.L, M.B, n), a = TT.inv(M.L, M.B, n), b = TT.inv(M.L, M.B, s); if (n + s !== 2n * M.L + K - 1n || b.x !== M.B - 1n - a.x || b.y !== M.B - 1n - a.y || b.z !== M.B - 1n - a.z) ok = false; c++; } return [ok, c + ' ' + Lg('pares verificados', 'pairs verified')]; }],
    ['T-TAC-07', 'Incidencia prima volumétrica', 'Volumetric prime incidence', 'p | n  ⇔  x + B·y + B²·z ≡ −L (mod p) ;  r_p = (−L − B·y − B²·z) mod p ;  x = r_p + k·p < B', 'p primo', 'Reducir n = L + x + By + B²z módulo p.', function () { var ok = true, p = M.p, B = M.B, c = 0, lim = B < 14n ? B : 14n; for (var z = 0n; z < lim; z++) for (var y = 0n; y < lim; y++) { var got = TT.incidenciaFila(M.L, B, p, y, z), ref = []; for (var x = 0n; x < B; x++) if ((M.L + x + B * y + B * B * z) % p === 0n) ref.push(x); if (got.join() !== ref.join()) ok = false; c++; } return [ok, c + ' ' + Lg('filas (y,z) contrastadas con enumeración', 'rows (y,z) checked against enumeration')]; }],
    ['T-TAC-08', 'Orientación modular', 'Modular orientation', 'B≡0: x ≡ −L (planos paralelos) ; B≡1: x+y+z ≡ −L (diagonales) ; B≡−1: x−y+z ≡ −L (diagonales alternos) ; general: x + b·y + b²·z ≡ −L, b = B mod p', 'p primo', 'Sustituir B ≡ b y B² ≡ b² (mod p).', function () { var o = TT.orientacion(M.L, M.B, M.p), ok = true, p = M.p; for (var z = 0n; z < 4n; z++) for (var y = 0n; y < 4n; y++) for (var x = 0n; x < 6n; x++) if (((M.L + x + M.B * y + M.B * M.B * z) % p === 0n) !== ((x + o.b * y + o.b2 * z + M.L) % p === 0n)) ok = false; return [ok, 'b = ' + o.b + ' → ' + o.tipo]; }],
    ['T-TAC-09', 'Acoplamiento toroide-cubo', 'Torus–cube coupling', 'C = B, H = B² ;  u = x, v = y + B·z ;  x = u, y = v mod B, z = ⌊v/B⌋', '', 'La transformación (x,y,z) ↦ (x, y+Bz) es biyectiva por unicidad de la división euclidiana.', function () { var ok = true, c = 0, K = M.K, step = K > 50000n ? K / 50000n : 1n; for (var i = 0n; i < K; i += step) { var n = M.L + i, t = TT.aToroide(M.L, M.B, n), q = TT.deToroideCoord(M.B, t.u, t.v), a = TT.inv(M.L, M.B, n); if (q.x !== a.x || q.y !== a.y || q.z !== a.z || TT.deToroide(M.L, M.B, t.u, t.v) !== n) ok = false; c++; } return [ok, c + ' ' + Lg('enteros ida y vuelta', 'integers round trip')]; }],
    ['T-TAC-10', 'Cierre orbital', 'Orbital closure', 'D = gcd(M,q) órbitas de longitud T = M/gcd(M,q) ;  T·q ≡ 0 (mod M)', 'M, q enteros', 'La órbita de s es s + ⟨q⟩ ≤ Z_M; |⟨q⟩| = M/gcd(M,q).', function () { var Mc = BigInt(TOR.Ct) * BigInt(TOR.Ht), q = BigInt(TOR.Ct), o = TT.orbitas(Mc, q), ok = o.cierra; if (Mc < 100000n) { var n = Number(Mc), seen = new Uint8Array(n), orbs = 0; for (var s = 0; s < n; s++) if (!seen[s]) { var x = s; while (!seen[x]) { seen[x] = 1; x = Number((BigInt(x) + q) % Mc); } orbs++; } ok = ok && BigInt(orbs) === o.D; } return [ok, 'M = ' + Mc + ', q = ' + q + ' → D = ' + o.D + ', T = ' + o.T]; }],
    ['T-TAC-11', 'Periodicidad factorial', 'Factorial periodicity', 'W_q = ∏_{p<q} p ;  F_q = {qk : k ≥ q, gcd(k, W_q) = 1} ;  P_q = q·W_q ;  O_q = φ(W_q)', 'q primo', 'k coprimo con W_q ⇔ q es el menor factor primo; la condición es periódica módulo W_q en k, luego módulo qW_q en n.', function () { var q = M.p; if (classify(q).st !== 'primo') return [false, Lg('p no es primo', 'p is not prime')]; var P = TT.periodo(q), O = TT.ocupacionPeriodo(q), ok = true, t = ''; if (P < 2000000n) { var Pn = Number(P), qn = Number(q), c = 0; for (var n = qn * qn; n < qn * qn + Pn; n++) { var m = n, f = 0; for (var d = 2; d < qn; d++) if (m % d === 0) { f = 1; break; } if (!f && n % qn === 0) c++; } ok = BigInt(c) === O; t = Lg(' (enumerado ', ' (enumerated ') + c + ')'; } return [ok, 'P_q = ' + fmtB(P) + ', O_q = ' + fmtB(O) + t]; }],
    ['T-TAC-12', 'Ocupación modular exacta', 'Exact modular occupancy', 'A_q(L,U) = ⌊U/q⌋ − ⌊(L−1)/q⌋ ;  a = máx(q,⌈L/q⌉), b = ⌊U/q⌋ ;  O_q = Σ_{d|W_q} μ(d)(⌊b/d⌋ − ⌊(a−1)/d⌋)', 'q primo', 'Inclusión–exclusión (Möbius) sobre los primos menores que q.', function () { var q = M.p, L = M.L, U = M.L + M.K - 1n, A = TT.multiplos(q, L, U), t = ''; var O = classify(q).st === 'primo' ? TT.ocupacionFamilia(q, L, U) : null, ok = true; if (M.sieve) { var c = 0, cm = 0, s = M.sieve, qn = Number(q); for (var i = 0; i < s.K; i++) { if ((s.L + i) % qn === 0) cm++; if (s.spf[i] === qn && s.L + i >= qn * qn) c++; } ok = BigInt(cm) === A && (O === null || BigInt(c) === O); t = Lg(' · criba independiente: ', ' · independent sieve: ') + cm + ' / ' + c; } return [ok, 'A_q = ' + fmtB(A) + (O !== null ? ', O_q = ' + fmtB(O) : '') + t]; }],
    ['T-TAC-13', 'Proyección primorial', 'Primorial projection', '(n mod P_{j+1}) mod P_j = n mod P_j', 'P_j | P_{j+1}', 'Si a | m entonces (n mod m) mod a = n mod a.', function () { var ok = true; for (var j = 1; j <= 11; j++) if (!TT.proyecta(M.L + 12345n, j) || !TT.proyecta(M.L + M.K - 1n, j)) ok = false; return [ok, Lg('niveles 1..11 sobre L+12345 y U', 'levels 1..11 at L+12345 and U')]; }],
    ['T-TAC-14', 'Ocupación residual', 'Residual occupancy', 'φ(P) = ∏(p−1) ;  ρ(P) = ∏(p−1)/p', 'P primorial', 'Multiplicatividad de φ en producto de primos distintos.', function () { var j = M.j, ph = TT.phiPrimorial(j), P = TT.primorial(j), ok = true; if (P < 200000n) { var c = 0, bp = basePrimes().slice(0, j); for (var n = 0; n < Number(P); n++) { var g = true; for (var a = 0; a < bp.length; a++) if (n % bp[a] === 0) g = false; if (g) c++; } ok = BigInt(c) === ph; } return [ok, 'φ(P_' + j + ') = ' + fmtB(ph) + ', P_' + j + ' = ' + fmtB(P)]; }],
    ['T-TAC-15', 'Intersección modular', 'Modular intersection', 'p | n ∧ q | n ⇔ pq | n ;  ⋂ {n : p | n} = {n : ∏p | n}', 'p ≠ q primos', 'Lema de Euclides / teorema fundamental de la aritmética.', function () { var S = [2n, 3n, M.p === 2n || M.p === 3n ? 5n : M.p], cnt = TT.contarInterseccion(M.L, M.B, S), ok = true; if (brute(M.K)) { var c = 0n; for (var i = 0n; i < M.K; i++) if (TT.intersecta(M.L + i, S)) c++; ok = c === cnt; } return [ok, '{' + S.join(',') + '}: ' + fmtB(cnt) + ' ' + Lg('posiciones', 'positions')]; }],
    ['T-TAC-16', 'Incidencia sobre secciones', 'Incidence on sections', 'n = A + α·i + β·j ;  p ∤ α ⇒ i ≡ −α⁻¹(A + β·j) (mod p) ;  diagonal x=y con B ≡ −1: z ≡ −L (mod p)', 'p primo', 'Despejar i con el inverso modular α⁻¹ (existe si p ∤ α).', function () { var p = M.p, ok = true, c = 0; for (var j = 0n; j < 20n; j++) { var r = TT.seccion(M.L, M.B + 1n, M.B * M.B, p, j); for (var i = 0n; i < 2n * p && i < 400n; i++) { var real = (M.L + (M.B + 1n) * i + M.B * M.B * j) % p === 0n; if (r.caso === 'i') { if (real !== (i % p === r.i0)) ok = false; } else if (real !== r.cumple) ok = false; c++; } } return [ok, c + ' ' + Lg('comprobaciones sobre la diagonal x=y', 'checks on diagonal x=y')]; }]
  ];
  function renderTheorems() {
    var h = '<div class="tt-row"><button type="button" class="btn secondary mini" id="tt-verall">' + Lg('Verificar todos con los parámetros actuales', 'Verify all with current parameters') + '</button></div>';
    THEOREMS.forEach(function (t, i) { h += '<details class="tt-th"><summary><span class="tt-id">' + t[0] + '</span> <b>' + esc(Lg(t[1], t[2])) + '</b> <span class="tt-res" id="tt-r' + i + '"></span></summary><div class="tt-formula">' + esc(t[3]) + '</div>' + (t[4] ? '<div><b>' + Lg('Hipótesis', 'Hypotheses') + ':</b> ' + esc(t[4]) + '</div>' : '') + '<div><b>' + Lg('Demostración', 'Proof') + ':</b> ' + esc(t[5]) + '</div><button type="button" class="btn secondary mini" data-v="' + i + '">' + Lg('Verificar', 'Verify') + '</button></details>'; });
    $('tt-theorems').innerHTML = h;
    function run(i) { var el = $('tt-r' + i), t0 = performance.now(); try { var r = THEOREMS[i][6](); el.innerHTML = (r[0] ? '✔ ' : '✘ ') + esc(r[1]) + ' · ' + Math.round(performance.now() - t0) + ' ms'; el.className = 'tt-res ' + (r[0] ? 'ok' : 'bad'); } catch (e) { el.textContent = '✘ ' + e.message; el.className = 'tt-res bad'; } }
    $('tt-theorems').querySelectorAll('button[data-v]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); run(Number(b.getAttribute('data-v'))); }; });
    $('tt-verall').onclick = function () { THEOREMS.forEach(function (_, i) { run(i); }); };
  }

  /* ===== Experimentos E-01 … E-12 (reproducibles, parámetros editables, exportación JSON) ===== */
  /* Biblioteca de experimentos: se ejecuta en un Worker (hilo separado) o, si no hay Worker, en el hilo principal. Autocontenida. */
  function expLib(TT, BIG) {
    var BASE2 = null;
    function basePrimes() { if (BASE2) return BASE2; var N = 1000000, c = new Uint8Array(N + 1), out = [], i, j; for (i = 2; i <= N; i++) { if (!c[i]) { out.push(i); for (j = i * i; j <= N; j += i) c[j] = 1; } } return (BASE2 = out); }
  function timed(f) { var t = performance.now(), r = f(); return [r, Math.round((performance.now() - t) * 100) / 100]; }
  function sieveSpf(L, K) { var spf = new Uint32Array(K), bp = basePrimes(), q, s; for (var a = 0; a < bp.length; a++) { q = bp[a]; if (q * q > L + K - 1) break; for (s = Math.max(q * q, Math.ceil(L / q) * q); s < L + K; s += q) if (!spf[s - L]) spf[s - L] = q; } return spf; }
  var EXPS = [
    { id: 'E-01', es: 'Orientación modular al cambiar el lado', en: 'Modular orientation when the side changes', par: { p: '3', B0: '2', B1: '14', L: '0' }, run: function (P) { var p = BigInt(P.p), rows = []; for (var B = BigInt(P.B0); B <= BigInt(P.B1); B++) { var o = TT.orientacion(BigInt(P.L), B, p); rows.push({ B: String(B), 'B mod p': String(o.b), orientacion: o.tipo, ecuacion: 'x + ' + o.b + 'y + ' + o.b2 + 'z ≡ ' + o.rhs + ' (mod ' + p + ')', incidencias: String(TT.multiplos(p, BigInt(P.L), BigInt(P.L) + B ** 3n - 1n)) }); } return { rows: rows, metodo: 'T-TAC-08 (reducción de coeficientes) y T-TAC-12 (A_q cerrada)' }; } },
    { id: 'E-02', es: 'Incidencias de cada primo del toroide', en: 'Incidences of each torus prime', par: { B: '20', L: '1', N: '10' }, run: function (P) { var B = BigInt(P.B), L = BigInt(P.L), U = L + B ** 3n - 1n, rows = [], bp = basePrimes(); for (var i = 0; i < Number(P.N); i++) { var q = BigInt(bp[i]); rows.push({ q: String(q), multiplos_A_q: String(TT.multiplos(q, L, U)), familia_T_PART_O_q: String(TT.ocupacionFamilia(q, L, U)), periodo_P_q: String(TT.periodo(q)) }); } var chk = ''; if (B ** 3n <= 4000000n && U < 1000000000000n) { var K = Number(B ** 3n), spf = sieveSpf(Number(L), K), bad = 0; rows.forEach(function (r) { var c = 0; for (var k = 0; k < K; k++) if (spf[k] === Number(r.q) && Number(L) + k >= r.q * r.q) c++; if (String(c) !== r.familia_T_PART_O_q) bad++; }); chk = 'verificado contra criba independiente: ' + (bad ? bad + ' discrepancias' : '0 discrepancias'); } return { rows: rows, metodo: 'T-TAC-12 (Möbius)', verificacion: chk }; } },
    { id: 'E-03', es: 'Intersecciones de múltiples divisores', en: 'Intersections of several divisors', par: { B: '20', L: '1', S: '2,3,5,7' }, run: function (P) { var S = P.S.split(',').map(function (x) { return BigInt(x.trim()); }), B = BigInt(P.B), L = BigInt(P.L), rows = []; for (var m = 1; m < (1 << S.length); m++) { var sub = S.filter(function (_, i) { return m & (1 << i); }); rows.push({ conjunto: sub.join('·'), producto: String(sub.reduce(function (a, b) { return a * b; }, 1n)), posiciones: String(TT.contarInterseccion(L, B, sub)) }); } return { rows: rows, metodo: 'T-TAC-15 (∏p | n)' }; } },
    { id: 'E-04', es: 'Ocupación de las seis caras', en: 'Occupancy of the six faces', par: { B: '30', L: '0', p: '7' }, run: function (P) { var B = Number(P.B), L = BigInt(P.L), p = Number(P.p), Lp = Number(L % BigInt(p)), Bp = B % p, B2p = (B * B) % p, rows = [], tot = 0;
      function cnt(f) { var c = 0, a, b; for (a = 0; a < B; a++) for (b = 0; b < B; b++) { var x, y, z; if (f[0] === 'x') { x = f[1]; y = a; z = b; } else if (f[0] === 'y') { y = f[1]; x = a; z = b; } else { z = f[1]; x = a; y = b; } if ((Lp + x + Bp * y + B2p * z) % p === 0) c++; } return c; }
      [['x', 0], ['x', B - 1], ['y', 0], ['y', B - 1], ['z', 0], ['z', B - 1]].forEach(function (f) { var c = cnt(f); tot += c; rows.push({ cara: f[0] + '=' + f[1], posiciones: B * B, multiplos_de_p: c, fraccion: (c / (B * B)).toFixed(5) }); });
      var dup = 0, inter = 0; for (var x = 0; x < B; x++) for (var y = 0; y < B; y++) for (var z = 0; z < B; z++) { var e = (x === 0 || x === B - 1 ? 1 : 0) + (y === 0 || y === B - 1 ? 1 : 0) + (z === 0 || z === B - 1 ? 1 : 0); if (e && (Lp + x + Bp * y + B2p * z) % p === 0) { inter++; } }
      return { rows: rows, suma_caras: tot, frontera_sin_duplicar: inter, duplicados_en_aristas_y_vertices: tot - inter, metodo: 'T-TAC-07 por progresión modular; frontera enumerada una sola vez (T-TAC-03)' }; } },
    { id: 'E-05', es: 'Cuadrados interiores y secciones diagonales', en: 'Interior squares vs diagonal sections', par: { B: '30', L: '0', p: '7', k: '10' }, run: function (P) { var B = Number(P.B), L = BigInt(P.L), p = Number(P.p), k = Number(P.k), Lp = Number(L % BigInt(p)), Bp = B % p, B2p = (B * B) % p, rows = [];
      function plane(t) { var c = 0, a, b, x, y, z; for (a = 0; a < B; a++) for (b = 0; b < B; b++) { if (t === 'z') { x = a; y = b; z = k; } else if (t === 'y') { x = a; y = k; z = b; } else if (t === 'x') { x = k; y = a; z = b; } else if (t === 'xy') { x = a; y = a; z = b; } else if (t === 'xz') { x = a; y = b; z = a; } else { x = a; y = b; z = b; } if ((Lp + x + Bp * y + B2p * z) % p === 0) c++; } return c; }
      ['z', 'y', 'x', 'xy', 'xz', 'yz'].forEach(function (t) { var c = plane(t); rows.push({ seccion: t.length === 1 ? t + '=' + k : t.split('').join('=') , posiciones: B * B, multiplos: c, fraccion: (c / (B * B)).toFixed(5) }); }); return { rows: rows, metodo: 'T-TAC-02 y T-TAC-16 (cada sección tiene B² posiciones)' }; } },
    { id: 'E-06', es: 'Primalidad de posiciones simétricas', en: 'Primality of symmetric positions', par: { B: '40', L: '1' }, run: function (P) { var B = BigInt(P.B), L = BigInt(P.L), K = B ** 3n; if (K > BIG.SIEVEMAX || L + K - 1n > BIG.NUMMAX) return { error: 'Dominio fuera del rango verificable (K ≤ 4·10^6, L+K ≤ 10^12): no se infiere primalidad.' }; var Kn = Number(K), Ln = Number(L), spf = sieveSpf(Ln, Kn), pp = 0, pn = 0, pr = 0; for (var i = 0; i < Kn; i++) { var a = spf[i] === 0 && Ln + i >= 2, b = spf[Kn - 1 - i] === 0 && Ln + Kn - 1 - i >= 2; if (a) pr++; if (a && b) pp++; if (a && !b) pn++; }
      return { suma_simetrica: String(2n * L + K - 1n), primos_en_dominio: pr, posiciones_n_primo_con_simetrico_primo: pp, n_primo_con_simetrico_compuesto: pn, nota: 'pares (n, n′) con n + n′ = 2L + B³ − 1 (T-TAC-06); no es una afirmación de primalidad geométrica', metodo: 'criba exacta + simetría T-TAC-06' }; } },
    { id: 'E-07', es: 'Capas cúbicas concéntricas', en: 'Concentric cubic layers', par: { B: '15', L: '1', p: '3' }, run: function (P) { var B = BigInt(P.B), L = BigInt(P.L); if (B % 2n === 0n) return { error: 'B debe ser impar.' }; var r = (B - 1n) / 2n, rows = [], K = B ** 3n, can = K <= BIG.SIEVEMAX && L + K - 1n <= BIG.NUMMAX, spf = can ? sieveSpf(Number(L), Number(K)) : null, per = {}, mul = {}, p = BigInt(P.p);
      for (var i = 0n; i < K; i++) { var k = Number(TT.capaDe(L, B, L + i)); if (spf && spf[Number(i)] === 0 && Number(L + i) >= 2) per[k] = (per[k] || 0) + 1; if ((L + i) % p === 0n) mul[k] = (mul[k] || 0) + 1; }
      for (var k2 = 0n; k2 <= r; k2++) rows.push({ k: String(k2), S_k: String(TT.capa(k2)), multiplos_de_p: mul[Number(k2)] || 0, primos: can ? (per[Number(k2)] || 0) : 'no disponible' }); return { rows: rows, metodo: 'T-TAC-04: S_k = 24k²+2; capa = máx(|x−r|,|y−r|,|z−r|)' }; } },
    { id: 'E-08', es: 'Órbitas y cierres toroidales', en: 'Toroidal orbits and closures', par: { C: '12', H: '10', q: '4' }, run: function (P) { var Mc = BigInt(P.C) * BigInt(P.H), q = BigInt(P.q), o = TT.orbitas(Mc, q), ex = []; if (Mc <= 1000000n) { var x = 0n; for (var i = 0; i < 40 && (i === 0 || x !== 0n); i++) { ex.push(String(x)); x = (x + q) % Mc; } } return { M: String(Mc), q: String(q), orbitas_D: String(o.D), longitud_T: String(o.T), cierre_Tq_mod_M: String((o.T * q) % Mc), primera_orbita: ex, nota: 'cierre aritmético; el sucesor de la última columna es la primera columna de la fila siguiente (no una rotación horizontal independiente)', metodo: 'T-TAC-10' }; } },
    { id: 'E-09', es: 'Niveles primoriales acumulativos', en: 'Cumulative primorial levels', par: { J: '10' }, run: function (P) { var rows = [], bp = basePrimes(); for (var j = 1; j <= Number(P.J); j++) { var Pj = TT.primorial(j), ph = TT.phiPrimorial(j), d = ph * 1000000n / Pj; rows.push({ j: j, primo: bp[j - 1], P_j: String(Pj), phi: String(ph), excluidos: String(Pj - ph), rho_pct: (Number(d) / 10000).toFixed(4), proyeccion_ok: TT.proyecta(123456789012345678901234567890n, j) }); } return { rows: rows, metodo: 'T-TAC-13 y T-TAC-14 (los residuos conservados son candidatos coprimos, no necesariamente primos)' }; } },
    { id: 'E-10', es: 'Crecimiento cúbico recursivo', en: 'Recursive cubic growth', par: { p: '3', K: '6' }, run: function (P) { var rows = [], p = BigInt(P.p); for (var k = 0; k <= Number(P.K); k++) { var b = TT.crecimiento(p, k), s = b.toString(); rows.push({ k: k, 'B_k=p^(3^k)': s.length > 40 ? s.slice(0, 20) + '…' + s.slice(-12) : s, cifras: s.length, 'B_k^3 = B_{k+1}': TT.crecimiento(p, k + 1) === b ** 3n }); } return { rows: rows, metodo: 'T-TAC-05 con BigInt; sin materializar puntos' }; } },
    { id: 'E-11', es: 'Ocupación directa, analítica y acumulativa', en: 'Direct, analytic and cumulative occupancy', par: { q: '7', L: '1000', U: '3000000' }, run: function (P) { var q = BigInt(P.q), L = BigInt(P.L), U = BigInt(P.U), r = {};
      var a = timed(function () { return TT.ocupacionFamilia(q, L, U); }); r.analitica_Mobius = { valor: String(a[0]), ms: a[1] };
      if (U <= 20000000n && U <= BIG.NUMMAX) { var Ln = Number(L), Un = Number(U), qn = Number(q), d = timed(function () { var spf = sieveSpf(Ln, Un - Ln + 1), c = 0; for (var i = 0; i < spf.length; i++) if (spf[i] === qn && Ln + i >= qn * qn) c++; return c; }); r.directa_criba = { valor: String(d[0]), ms: d[1] };
        var ac = timed(function () { var BLK = 4096, spf = sieveSpf(Ln, Un - Ln + 1), pre = [0], c = 0; for (var i = 0; i < spf.length; i++) { if (spf[i] === qn && Ln + i >= qn * qn) c++; if ((i + 1) % BLK === 0) pre.push(c); } return pre[pre.length - 1] + (c - pre[pre.length - 1]); }); r.acumulativa_puntos_de_control = { valor: String(ac[0]), ms: ac[1] }; r.concuerdan = String(a[0]) === String(d[0]) && String(d[0]) === String(ac[0]); } else r.nota = 'U fuera del rango verificable por criba aquí; solo la forma analítica.';
      return { resultado: r, metodo: 'T-TAC-12 vs recorrido directo vs prefijos acumulativos' }; } },
    { id: 'E-12', es: 'Tiempo, memoria y operaciones', en: 'Time, memory and operations', par: { B: '60', L: '2', p: '7' }, run: function (P) { var B = BigInt(P.B), L = BigInt(P.L), p = BigInt(P.p), K = B ** 3n, U = L + K - 1n, r = {}; var a = timed(function () { return TT.ocupacionFamilia(p, L, U); }); r.analitico = { valor: String(a[0]), ms: a[1], operaciones: 'O(2^π(p))', memoria_bytes: 0 };
      if (K <= BIG.SIEVEMAX && U <= BIG.NUMMAX) { var d = timed(function () { var spf = sieveSpf(Number(L), Number(K)), c = 0, pn = Number(p); for (var i = 0; i < spf.length; i++) if (spf[i] === pn && Number(L) + i >= pn * pn) c++; return c; }); r.directo = { valor: String(d[0]), ms: d[1], operaciones: Number(K), memoria_bytes: Number(K) * 4 }; r.coinciden = String(a[0]) === String(d[0]); } else r.directo = 'fuera del rango verificable aquí';
      r.celdas_graficas = (B <= 26n ? Number(B) ** 3 : 24 ** 3); r.memoria_celdas_aprox_bytes = r.celdas_graficas * 60; r.nota = 'La comparación con el motor del Laboratorio (laboratorio_actual) la añade la interfaz en el hilo principal cuando L ≥ 2 y L+B³ ≤ 5·10^6.'; return { resultado: r, metodo: 'medición con performance.now()' }; } }
  ];
    return { EXPS: EXPS, basePrimes: basePrimes, sieveSpf: sieveSpf };
  }
  var LIB = expLib(TT, BIG), EXPS = LIB.EXPS, sieveSpf = LIB.sieveSpf;
  var lastExp = null;
  function renderExperiments() {
    var h = ''; EXPS.forEach(function (e, i) { h += '<details class="tt-th"><summary><span class="tt-id">' + e.id + '</span> <b>' + esc(Lg(e.es, e.en)) + '</b></summary><div class="tt-row">' + Object.keys(e.par).map(function (k) { return '<label>' + k + ' <input data-e="' + i + '" data-k="' + k + '" value="' + esc(e.par[k]) + '" style="width:' + Math.max(60, e.par[k].length * 10) + 'px"></label>'; }).join('') + '<button type="button" class="btn secondary mini" data-run="' + i + '">' + Lg('Ejecutar', 'Run') + '</button><button type="button" class="btn secondary mini" data-stop="' + i + '">' + Lg('Detener', 'Stop') + '</button><button type="button" class="btn secondary mini" data-exp="' + i + '">' + Lg('Exportar JSON', 'Export JSON') + '</button></div><div id="tt-e' + i + '"></div></details>'; });
    $('tt-exps').innerHTML = h;
    $('tt-exps').querySelectorAll('button[data-run]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); runExp(Number(b.getAttribute('data-run'))); }; });
    $('tt-exps').querySelectorAll('button[data-stop]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); stopExp(Number(b.getAttribute('data-stop'))); }; });
    $('tt-exps').querySelectorAll('button[data-exp]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); var i = Number(b.getAttribute('data-exp')); if (!lastExp || lastExp.i !== i) runExp(i); exportJSON(); }; });
  }
  var PLIM = { p: [2, 1e7], q: [1, 1e7], B: [2, 1e6], B0: [2, 1e6], B1: [2, 1e6], N: [1, 1e5], k: [0, 1e9], C: [1, 1e6], H: [1, 1e6], J: [1, 46], K: [0, 60] };
  function validarParams(id, P) {                    /* entradas exactas: solo enteros no negativos (y la lista S); rangos explícitos; nunca Number() sobre texto sin validar */
    var k, v, lo, hi;
    for (k in P) { v = P[k];
      if (k === 'S') { if (!/^[0-9]+(\s*,\s*[0-9]+)*$/.test(v)) return 'S: lista de enteros separados por comas'; var l = v.split(',').map(function (x) { return BigInt(x.trim()); }); if (l.length > 16) return 'S: máximo 16 elementos'; if (l.some(function (x) { return x < 2n || x > 1000000n; })) return 'S: cada elemento entre 2 y 10^6'; if (new Set(l.map(String)).size !== l.length) return 'S: elementos distintos'; continue; }
      if (!/^[0-9]+$/.test(v)) return k + ': debe ser un entero no negativo'; if (v.length > 30) return k + ': máximo 30 cifras';
      if (PLIM[k]) { lo = PLIM[k][0]; hi = PLIM[k][1]; if (BigInt(v) < BigInt(lo) || BigInt(v) > BigInt(hi)) return k + ': fuera de rango [' + lo + ', ' + hi + ']'; } }
    if (P.B0 !== undefined && BigInt(P.B1) < BigInt(P.B0)) return 'B1 ≥ B0';
    if (P.B1 !== undefined && BigInt(P.B1) - BigInt(P.B0) > 2000n) return 'B1 − B0 ≤ 2000';
    if (P.U !== undefined) { if (BigInt(P.U) < BigInt(P.L)) return 'U ≥ L'; if (BigInt(P.U) - BigInt(P.L) > 50000000n) return 'U − L ≤ 5·10^7'; }
    return '';
  }
  function runExp(i) {
    var e = EXPS[i], P = {}, el = $('tt-e' + i); $('tt-exps').querySelectorAll('input[data-e="' + i + '"]').forEach(function (inp) { P[inp.getAttribute('data-k')] = inp.value.trim(); });
    var ve = validarParams(e.id, P); if (ve) { pend++; el.innerHTML = '<div class="tt-warn">' + esc(Lg('Parámetros no válidos — ', 'Invalid parameters — ') + ve) + '</div>'; lastExp = null; return; }
    el.innerHTML = '<span class="tt-dim">' + Lg('Calculando en segundo plano…', 'Computing in the background…') + '</span>'; var my = ++pend, t0 = performance.now();
    ttRunJob({ t: 'exp', i: i, P: P }, function (d) {
      if (my !== pend) return;                                  /* resultado obsoleto o experimento detenido: descartado */
      var res = d.err ? { error: d.err } : d.r, ms = Math.round(performance.now() - t0);
      if (!d.err && e.id === 'E-12') labCompare(res, P);
      lastExp = { i: i, id: e.id, params: P, result: res, ms: ms };
      var h = res.error ? '<div class="tt-warn">' + esc(res.error) + '</div>' : '';
      if (res.rows) { var ks = Object.keys(res.rows[0] || {}); h += '<div style="overflow:auto"><table class="tt-tab"><thead><tr>' + ks.map(function (k) { return '<th>' + esc(k) + '</th>'; }).join('') + '</tr></thead><tbody>' + res.rows.map(function (r) { return '<tr>' + ks.map(function (k) { return '<td>' + esc(r[k]) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>'; }
      var rest = {}; Object.keys(res).forEach(function (k) { if (k !== 'rows' && k !== 'error') rest[k] = res[k]; }); if (Object.keys(rest).length) h += '<pre class="tt-pre">' + esc(JSON.stringify(rest, null, 1)) + '</pre>';
      el.innerHTML = h + '<div class="tt-dim">' + ms + ' ms · ' + VERSION + '</div>';
    });
  }
  function stopExp(i) {                                        /* detener: descarta el resultado y reinicia el Worker; la vista matemática se relanza si estaba calculando */
    pend++; var calc = C && /segundo plano|background/.test($('tt-status').textContent); cancelJobs(); if (calc) recompute();
    var el = $('tt-e' + i); if (el) el.innerHTML = '<span class="tt-warn">' + Lg('Experimento detenido. Puedes modificar los parámetros y ejecutar de nuevo.', 'Experiment stopped. You can edit the parameters and run again.') + '</span>';
  }
  /* E-12: comparación con el motor del Laboratorio existente (misma función de cálculo; hilo principal; solo dominios pequeños) */
  function labCompare(res, P) {
    var r = res.resultado; if (!r) return; var L = Number(P.L), K = Math.pow(Number(P.B), 3), p = Number(P.p);
    if (typeof window.__labCompute !== 'function') { r.laboratorio_actual = 'no disponible en esta página'; return; }
    if (L < 2 || L + K > 5000000) { r.laboratorio_actual = 'omitido: el motor del Laboratorio criba [0, L+K); aquí se limita a L ≥ 2 y L+K ≤ 5·10^6'; return; }
    var t0 = performance.now(), R = window.__labCompute(L, L + K, 1), ms = Math.round((performance.now() - t0) * 100) / 100;
    r.laboratorio_actual = { valor_familia_p: String(R.direct[p] || 0), ms: ms, memoria_bytes_spf: 4 * (L + K), coincide_con_analitico: String(R.direct[p] || 0) === String(r.analitico.valor) };
  }
  function exportJSON() {
    if (!lastExp) return;
    var data = { motor: VERSION, experimento: lastExp.id, matematico: { parametros_exactos: lastExp.params, resultados: lastExp.result, entero_seleccionado: M.sel === null ? null : String(M.sel), L: String(M.L), B: String(M.B), p: String(M.p), nivel_primorial: M.j, dimension_toroidal: { columnas: U.Ct, generadores: U.Ng } }, visual: { rx: V.rx, ry: V.ry, rz: V.rz, zoom: V.zoom, angulo: V.auto, modo: U.mode, vista: U.view, seccion: U.sec, capa: U.layer, separacion: U.sep }, ms: lastExp.ms };
    var blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }), a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = lastExp.id + '_ttac.json'; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }

  /* ===== Construcción de la pestaña ===== */
  var built = false, subtab = 'geo';
  function sl(id, lab, min, max, step, val) { return '<label class="tt-f">' + lab + ' <input type="range" id="' + id + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + val + '"><output id="' + id + '-o"></output></label>'; }
  function ck(id, lab, on) { return '<label class="tt-c"><input type="checkbox" id="' + id + '"' + (on ? ' checked' : '') + '>' + lab + '</label>'; }
  function build() {
    var bar = $('user-hbar') || document.querySelector('.hbar'), lab = $('tab-lab'), about = $('view-about'), host = $('view-lab') || about; if (!bar || !lab || !host || $('view-tor')) return false;
    var btn = document.createElement('button'); btn.id = 'tab-tor'; btn.textContent = Lg('Teoría Toroidal', 'Toroidal Theory'); btn.setAttribute('onclick', "showTab('tor')"); bar.insertBefore(btn, lab.nextSibling);
    var sec = document.createElement('section'); sec.id = 'view-tor'; sec.className = 'hidden';
    sec.innerHTML = '<div class="panel"><h2>' + Lg('Teoría Toroidal Aritmética Coacoplada (T-TAC)', 'Coupled Arithmetic Toroidal Theory (T-TAC)') + '</h2>' +
      '<p class="note">' + Lg('Toroide, cubo y superficies cuadráticas comunicados por identidades aritméticas exactas (BigInt). La geometría consume la información matemática; no tiene autoridad sobre primalidad ni clasificación.', 'Torus, cube and quadratic surfaces linked by exact arithmetic identities (BigInt). The geometry consumes mathematical information; it has no authority over primality or classification.') + '</p>' +
      '<div class="tt-sub"><button type="button" data-st="geo" class="active">' + Lg('Geometría', 'Geometry') + '</button><button type="button" data-st="teo">' + Lg('Teoremas', 'Theorems') + '</button><button type="button" data-st="exp">' + Lg('Experimentos', 'Experiments') + '</button></div>' +
      '<div id="tt-geo">' +
      '<div class="tt-grid">' +
      '<label class="tt-f">L <input id="tt-L" value="1"></label><label class="tt-f">B <input id="tt-B" value="7"></label><label class="tt-f">' + Lg('Primo p', 'Prime p') + ' <input id="tt-p" value="7"></label>' +
      '<label class="tt-f">' + Lg('Columnas toroide', 'Torus columns') + ' <input id="tt-Ct" type="number" min="2" max="500" value="40"></label><label class="tt-f">' + Lg('Primos generadores', 'Generator primes') + ' <input id="tt-Ng" type="number" min="12" max="4000" value="300"></label>' +
      '<label class="tt-f">' + Lg('Nivel primorial j', 'Primorial level j') + ' <input id="tt-j" type="range" min="1" max="12" value="3"><output id="tt-j-o"></output></label></div>' +
      '<div class="tt-grid"><label class="tt-f">' + Lg('Modalidad', 'Mode') + ' <select id="tt-mode"><option value="st">' + Lg('estructura', 'structure') + '</option><option value="mult" selected>' + Lg('múltiplos de p', 'multiples of p') + '</option><option value="fam">' + Lg('familia T-PART de p', 'T-PART family of p') + '</option><option value="pr">' + Lg('primos conocidos', 'known primes') + '</option><option value="co">' + Lg('candidatos coprimos con P_j', 'candidates coprime to P_j') + '</option></select></label>' +
      '<label class="tt-f">' + Lg('Vista', 'View') + ' <select id="tt-view"><option value="all">' + Lg('todo', 'all') + '</option><option value="frontera">' + Lg('solo frontera', 'boundary only') + '</option><option value="interior">' + Lg('solo interior', 'interior only') + '</option></select></label>' +
      '<label class="tt-f">' + Lg('Sección', 'Section') + ' <select id="tt-sec"><option value="none">' + Lg('ninguna', 'none') + '</option><option value="z">z = k</option><option value="y">y = k</option><option value="x">x = k</option><option value="xy">x = y</option><option value="xz">x = z</option><option value="yz">y = z</option></select></label>' +
      '<label class="tt-f">k <input id="tt-k" type="number" min="0" value="0" style="width:80px"></label>' +
      '<label class="tt-f">' + Lg('Capa (−1 = todas)', 'Layer (−1 = all)') + ' <input id="tt-lay" type="number" min="-1" value="-1" style="width:80px"></label>' +
      '<label class="tt-f">' + Lg('Separación', 'Separation') + ' <select id="tt-sepm"><option value="caras">' + Lg('seis caras', 'six faces') + '</option><option value="capasZ">' + Lg('capas z', 'z layers') + '</option><option value="capasY">' + Lg('capas y', 'y layers') + '</option><option value="capasX">' + Lg('capas x', 'x layers') + '</option><option value="conc">' + Lg('capas concéntricas', 'concentric layers') + '</option></select></label>' + sl('tt-sep', '', 0, 1, 0.01, 0) +
      '<label class="tt-f">' + Lg('Toroide', 'Torus') + ' <select id="tt-tk"><option value="gen">' + Lg('generadores (primos)', 'generators (primes)') + '</option><option value="lab">' + Lg('primos del Laboratorio', 'Lab primes') + '</option><option value="uis">' + Lg('primos certificados UIS', 'certified UIS primes') + '</option><option value="prim">' + Lg('residuos primoriales', 'primorial residues') + '</option><option value="dom">' + Lg('dominio completo', 'full domain') + '</option></select></label>' + '<label class="tt-f">' + Lg('Certificados UIS', 'UIS certificates') + ' <input id="tt-cf" type="file" accept=".json,application/json" multiple></label><span id="tt-cfs" class="tt-dim"></span>' +
      sl('tt-alpha', Lg('Transparencia', 'Transparency'), 0.05, 1, 0.05, 0.55) + '</div>' +
      '<div class="tt-row">' + ck('tt-cube', Lg('cubo', 'cube'), true) + ck('tt-tor', Lg('toroide', 'torus'), true) + ck('tt-axes', Lg('ejes', 'axes'), true) + ck('tt-cen', Lg('centro', 'centre'), true) + ck('tt-con', Lg('conexiones', 'connections'), true) + ck('tt-inc', Lg('solo incidencias', 'incidences only'), false) + '</div>' +
      '<div class="tt-row tt-anim"><button type="button" class="btn secondary mini" id="tt-play">⏸</button><button type="button" class="btn secondary mini" id="tt-rev">⇄</button><button type="button" class="btn secondary mini" id="tt-step">+5°</button><button type="button" class="btn secondary mini" id="tt-reset">' + Lg('Restablecer vista', 'Reset view') + '</button>' +
      sl('tt-speed', Lg('Velocidad °/s', 'Speed °/s'), 0, 180, 1, 20) + sl('tt-ratio', Lg('Toroide/cubo', 'Torus/cube'), -3, 3, 0.1, 1.6) + ck('tt-sync', Lg('sincronizar', 'sync'), true) + '<span class="tt-dim"><span id="tt-angle">0°</span> · <span id="tt-raf"></span></span></div>' +
      '<div class="tt-grid">' + sl('tt-rx', 'X°', -180, 180, 1, -22) + sl('tt-ry', 'Y°', -180, 180, 1, 35) + sl('tt-rz', 'Z°', -180, 180, 1, 0) + '<label class="tt-f">Zoom <input type="range" id="tt-zoom" min="0.2" max="8" step="0.05" value="0.8"></label></div>' +
      '<div class="tt-row"><label class="tt-f">' + Lg('Ir a n', 'Go to n') + ' <input id="tt-go" placeholder="37, 1000003" style="width:200px"></label><button type="button" class="btn secondary mini" id="tt-gob">' + Lg('Ir', 'Go') + '</button><span id="tt-err" class="tt-warn"></span></div>' +
      '<div class="tt-row"><label class="tt-f">' + Lg('Renderizador', 'Renderer') + ' <select id="tt-rend"><option value="canvas">Canvas 2D</option><option value="gl">WebGL2 (' + Lg('instanciado', 'instanced') + ')</option></select></label><span class="tt-dim" id="tt-rendmsg">Canvas 2D</span></div>' +
      '<div style="position:relative;width:100%;height:540px"><canvas id="tt-gl" style="position:absolute;left:0;top:0;width:100%;height:100%;display:none;background:#050d1a;border-radius:8px"></canvas><canvas id="tt-cv" style="position:absolute;left:0;top:0;width:100%;height:100%;touch-action:none;background:#050d1a;border:1px solid rgba(34,211,238,.25);border-radius:8px;display:block"></canvas></div>' +
      '<div id="tt-status" class="tt-dim"></div><div id="tt-notes" class="tt-warn"></div>' +
      '<div class="tt-two"><div><h3>' + Lg('Entero seleccionado', 'Selected integer') + '</h3><div id="tt-sel"></div></div><div><h3>' + Lg('Identidades del experimento', 'Experiment identities') + '</h3><div id="tt-info"></div></div></div>' +
      '</div><div id="tt-teo" class="hidden"><div id="tt-theorems"></div></div><div id="tt-exp" class="hidden"><div id="tt-exps"></div></div></div>';
    host.parentNode.insertBefore(sec, host.nextSibling); built = true; return true;
  }
  var CSS = '#view-tor input:not([type=range]):not([type=checkbox]),#view-tor select{background:#0a1628;color:inherit;border:1px solid rgba(34,211,238,.3);border-radius:6px;padding:6px 8px}' + '#view-tor .tt-sub{display:flex;gap:6px;margin:8px 0}#view-tor .tt-sub button{padding:6px 12px;border:1px solid rgba(34,211,238,.35);background:transparent;color:inherit;border-radius:6px;cursor:pointer}#view-tor .tt-sub button.active{background:rgba(34,211,238,.2)}' +
    '#view-tor .tt-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:6px 12px;margin:6px 0}#view-tor .tt-f{display:flex;flex-direction:column;font-size:.8rem;gap:2px}#view-tor .tt-f input,#view-tor .tt-f select{max-width:100%}' +
    '#view-tor .tt-row{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:6px 0}#view-tor .tt-c{font-size:.82rem;display:flex;gap:4px;align-items:center}#view-tor .tt-dim{opacity:.7;font-size:.8rem}#view-tor .tt-warn{color:#ffb454;font-size:.82rem}' +
    '#view-tor .tt-two{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin-top:10px}#view-tor .tt-id{display:inline-block;min-width:76px;color:#22d3ee;font-family:ui-monospace,monospace;font-size:.78rem}#view-tor #tt-info .tt-row{display:block;margin:5px 0;font-size:.82rem}' +
    '#view-tor .tt-th{border:1px solid rgba(34,211,238,.2);border-radius:6px;padding:6px 10px;margin:6px 0}#view-tor .tt-formula{font-family:ui-monospace,monospace;background:rgba(0,0,0,.25);padding:6px;border-radius:4px;margin:6px 0;overflow:auto;font-size:.82rem}#view-tor .tt-res.ok{color:#4ade80}#view-tor .tt-res.bad{color:#f87171}' +
    '#view-tor .tt-tab{border-collapse:collapse;font-size:.78rem;margin:6px 0}#view-tor .tt-tab th,#view-tor .tt-tab td{border:1px solid rgba(255,255,255,.15);padding:2px 8px;text-align:right}#view-tor .tt-pre{font-size:.76rem;background:rgba(0,0,0,.25);padding:8px;border-radius:4px;overflow:auto;max-height:340px}';
  var wired = false, onResize = null;
  function wire() {
    cv = $('tt-cv'); ctx = cv.getContext('2d'); wireCanvas();
    var q = function (id) { return $(id); };
    function rd(id, f) { var el = q(id), o = q(id + '-o'); function h() { if (o) o.textContent = el.value; f(Number(el.value)); } el.addEventListener('input', h); if (o) o.textContent = el.value; }
    ['tt-L', 'tt-B', 'tt-p'].forEach(function (id) { q(id).addEventListener('change', function () { M.sel = null; recompute(); }); });
    q('tt-Ct').addEventListener('change', function () { U.Ct = Math.max(2, Number(q('tt-Ct').value) || 40); buildTorus(); infoPanel(); V.dirty = true; request(); });
    q('tt-Ng').addEventListener('change', function () { U.Ng = Math.max(12, Number(q('tt-Ng').value) || 300); buildTorus(); infoPanel(); selInfo(); V.dirty = true; request(); });
    rd('tt-j', function (v) { M.j = v; recompute(); });
    q('tt-rend').onchange = function () { setRenderer(q('tt-rend').value); };
    q('tt-mode').onchange = function () { U.mode = q('tt-mode').value; buildVis(); colorize(); buildTorus(); V.dirty = true; request(); };
    q('tt-view').onchange = function () { U.view = q('tt-view').value; buildVis(); V.dirty = true; request(); };
    q('tt-sec').onchange = function () { U.sec = q('tt-sec').value; buildVis(); V.dirty = true; request(); };
    q('tt-k').onchange = function () { U.secK = Math.max(0, Number(q('tt-k').value) || 0); buildVis(); V.dirty = true; request(); };
    q('tt-lay').onchange = function () { U.layer = Number(q('tt-lay').value); buildVis(); V.dirty = true; request(); };
    q('tt-sepm').onchange = function () { U.sepMode = q('tt-sepm').value; buildSep(); V.dirty = true; request(); };
    rd('tt-sep', function (v) { U.sep = v; V.dirty = true; request(); });
    q('tt-cf').onchange = async function () {          /* cada archivo pasa por el verificador existente (vía adaptador); solo se registra lo declarado PRIMO_CERTIFICADO */
      var ad = AD(), fs = Array.prototype.slice.call(q('tt-cf').files || []), st = q('tt-cfs'), okn = 0, bad = [], i, r, txt;
      if (!ad) { st.textContent = 'adaptador no disponible'; return; }
      for (i = 0; i < fs.length; i++) { st.textContent = Lg('verificando ', 'verifying ') + (i + 1) + '/' + fs.length + ' · ' + fs[i].name + '…'; try { txt = await fs[i].text(); r = await ad.certificar(txt, fs[i].name); } catch (e) { r = { ok: false, motivo: String(e && e.message || e) }; } if (r.ok) okn++; else bad.push(fs[i].name + ': ' + r.motivo); }
      st.textContent = okn + Lg(' aceptado(s)', ' accepted') + (bad.length ? ' · ' + bad.length + Lg(' rechazado(s): ', ' rejected: ') + bad.join(' | ') : '') + ' · ' + Lg('registro: ', 'registry: ') + ad.registro().length;
      q('tt-cf').value = ''; if (U.torKind === 'uis') { buildTorus(); infoPanel(); V.dirty = true; request(); }
    };
    q('tt-tk').onchange = function () { U.torKind = q('tt-tk').value; buildTorus(); infoPanel(); V.dirty = true; request(); };
    rd('tt-alpha', function (v) { U.alpha = v; colorize(); V.dirty = true; request(); });
    [['tt-cube', 'cube'], ['tt-tor', 'torus'], ['tt-axes', 'axes'], ['tt-cen', 'center'], ['tt-con', 'conns']].forEach(function (a) { q(a[0]).onchange = function () { U[a[1]] = q(a[0]).checked; V.dirty = true; request(); }; });
    q('tt-inc').onchange = function () { U.onlyInc = q('tt-inc').checked; buildVis(); V.dirty = true; request(); };
    q('tt-play').onclick = function () { V.playing = !V.playing; q('tt-play').textContent = V.playing ? '⏸' : '▶'; if (V.playing) { V.last = 0; request(); } V.dirty = true; request(); };
    q('tt-rev').onclick = function () { V.dir = -V.dir; };
    q('tt-step').onclick = function () { V.auto += 5 * V.dir; V.tauto += 5 * V.dir * V.tratio; V.dirty = true; request(); };
    q('tt-reset').onclick = function () { V.rx = -22; V.ry = 35; V.rz = 0; V.zoom = 0.8; V.px = 0; V.py = 0; V.auto = 0; V.tauto = 0; syncSliders(); q('tt-zoom').value = 0.8; V.dirty = true; request(); };
    rd('tt-speed', function (v) { V.speed = v; }); rd('tt-ratio', function (v) { V.tratio = v; }); q('tt-sync').onchange = function () { V.sync = q('tt-sync').checked; V.dirty = true; request(); };
    rd('tt-rx', function (v) { V.rx = v; V.dirty = true; request(); }); rd('tt-ry', function (v) { V.ry = v; V.dirty = true; request(); }); rd('tt-rz', function (v) { V.rz = v; V.dirty = true; request(); });
    q('tt-zoom').oninput = function () { V.zoom = Number(q('tt-zoom').value); V.dirty = true; request(); };
    q('tt-gob').onclick = goTo; q('tt-go').addEventListener('keydown', function (e) { if (e.key === 'Enter') goTo(); });
    document.querySelectorAll('#view-tor .tt-sub button').forEach(function (b) { b.onclick = function () { subtab = b.getAttribute('data-st'); document.querySelectorAll('#view-tor .tt-sub button').forEach(function (x) { x.classList.toggle('active', x === b); }); ['geo', 'teo', 'exp'].forEach(function (s) { $('tt-' + s).classList.toggle('hidden', s !== subtab); }); if (subtab === 'geo') { resize(); } }; });
    if (!onResize) { onResize = function () { resize(); }; window.addEventListener('resize', onResize); }
    renderTheorems(); renderExperiments(); wired = true;
  }
    function showTor() {
    if (!wired) { wire(); recompute(); }
    else {
      if (!onResize) { onResize = function () { resize(); }; window.addEventListener('resize', onResize); }
      if (pendingRecalc) { pendingRecalc = false; recompute(); }
      if (glWant) { glWant = false; setRenderer('gl'); }
    }
    resize(); V.dirty = true; V.last = 0; request();
  }
  /* Al abandonar la pestaña: un solo ciclo de animación, se cancelan cálculos, se liberan buffers gráficos y manejadores de eventos globales */
  function hideTor() {
    if (V.raf) { cancelAnimationFrame(V.raf); V.raf = 0; }
    if (onResize) { window.removeEventListener('resize', onResize); onResize = null; }
    if ($('tt-status') && /segundo plano|background/.test($('tt-status').textContent)) pendingRecalc = true;
    cancelJobs(); pend++;
    if (GL.on) { glWant = true; glRelease(); GL.on = false; $('tt-gl').style.display = 'none'; $('tt-cv').style.background = '#050d1a'; }
  }
  /* Cambio de idioma: se reconstruye la interfaz conservando todos los valores y el estado matemático/visual */
  function rebuildLang() {
    if (!built) return; var sec = $('view-tor'), visible = !sec.classList.contains('hidden'), st = {}, sub = subtab, rend = GL.on || glWant;
    document.querySelectorAll('#view-tor input, #view-tor select').forEach(function (e) { if (e.id) st[e.id] = e.type === 'checkbox' ? e.checked : e.value; });
    hideTor(); sec.remove(); $('tab-tor').remove(); built = false; wired = false; build(); wire();
    Object.keys(st).forEach(function (id) { var e = $(id); if (!e) return; if (e.type === 'checkbox') e.checked = st[id]; else e.value = st[id]; var o = $(id + '-o'); if (o) o.textContent = st[id]; });
    $('tt-play').textContent = V.playing ? '⏸' : '▶'; subtab = sub;
    document.querySelectorAll('#view-tor .tt-sub button').forEach(function (b) { b.classList.toggle('active', b.getAttribute('data-st') === sub); }); ['geo', 'teo', 'exp'].forEach(function (s) { $('tt-' + s).classList.toggle('hidden', s !== sub); });
    glWant = rend; if (visible) { sec.classList.remove('hidden'); $('view-tor').classList.remove('hidden'); $('tab-tor').classList.add('active'); recompute(); showTor(); } else { recompute(); }
  }
  function bench(n) { var t0 = performance.now(), i; for (i = 0; i < n; i++) draw(); if (GL.on) GL.gl.finish(); return (performance.now() - t0) / n; }
  function init() {
    if (!build()) return;
    var orig = window.showTab, st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    window.showTab = function (v) {
      var t = $('view-tor'), b = $('tab-tor');
      if (v === 'tor') { ['audit', 'chain', 'about', 'lab'].forEach(function (x) { var s = $('view-' + x), bb = $('tab-' + x); if (s) s.classList.add('hidden'); if (bb) bb.classList.remove('active'); }); t.classList.remove('hidden'); b.classList.add('active'); showTor(); }
      else { t.classList.add('hidden'); b.classList.remove('active'); hideTor(); if (typeof orig === 'function') orig(v); }
    };
    var lt = null; new MutationObserver(function () { clearTimeout(lt); lt = setTimeout(rebuildLang, 30); }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    window.__ttac = { bench: bench, GL: GL, setRenderer: setRenderer, rebuildLang: rebuildLang, M: M, V: V, U: U, recompute: recompute, draw: draw, classify: classify, get C() { return C; }, get proj() { return proj; }, goTo: goTo, request: request, tick: tick, THEOREMS: THEOREMS, EXPS: EXPS, TOR: TOR, multiplosCaja: multiplosCaja, validarParams: validarParams, setSel: setSel };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
