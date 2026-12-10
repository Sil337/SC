/* SPARTACO — Motor aritmético exacto T-TAC v1.1 (identidades T-TAC-01 … T-TAC-16)
   Todo en BigInt. Sin coordenadas gráficas, sin punto flotante, sin tablas de coordenadas.
   Convención: cubo de lado B, origen L:  n = L + x + B·y + B²·z ,  0 ≤ x,y,z < B. */
(function (root) {
  'use strict';
  var big = BigInt;
  function mod(a, m) { var r = a % m; return r < 0n ? r + m : r; }          // residuo no negativo
  function fdiv(a, b) { var q = a / b; return (a % b !== 0n && ((a < 0n) !== (b < 0n))) ? q - 1n : q; }   // ⌊a/b⌋
  function cdiv(a, b) { return -fdiv(-a, b); }                              // ⌈a/b⌉
  function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) { var t = a % b; a = b; b = t; } return a; }
  function egcd(a, b) { var x0 = 1n, y0 = 0n, x1 = 0n, y1 = 1n; while (b) { var q = a / b, t = a - q * b; a = b; b = t; t = x0 - q * x1; x0 = x1; x1 = t; t = y0 - q * y1; y0 = y1; y1 = t; } return [a, x0, y0]; }
  function inv(a, m) { var r = egcd(mod(a, m), m); if (r[0] !== 1n) return null; return mod(r[1], m); }   // a⁻¹ mod m, o null
  var T = {};

  /* T-TAC-01  Direccionamiento volumétrico:  n = L + x + B·y + B²·z  y su inversa por división euclidiana. */
  T.gcd = gcd;
  T.dir = function (L, B, x, y, z) { return L + x + B * y + B * B * z; };
  T.inv = function (L, B, n) { var k = n - L; return { x: mod(k, B), y: mod(fdiv(k, B), B), z: fdiv(k, B * B) }; };
  T.enDominio = function (L, B, n) { return n >= L && n <= L + B * B * B - 1n; };

  /* T-TAC-02  B³ = Σ_{k=0}^{B−1} B²  ;  cada sección (plano o diagonal discreta) contiene exactamente B² posiciones.
     Se da la pertenencia a una sección por eje (plano_eje = valor) y a las diagonales x=y, x=z, y=z. */
  T.cardSeccion = function (B) { return B * B; };
  T.enSeccion = function (L, B, n, tipo, k) {
    if (!T.enDominio(L, B, n)) return false;            /* n ∈ S ⇒ n ∈ D: una sección solo contiene elementos del cubo */
    var c = T.inv(L, B, n);
    switch (tipo) { case 'z': return c.z === k; case 'y': return c.y === k; case 'x': return c.x === k;
      case 'xy': return c.x === c.y; case 'xz': return c.x === c.z; case 'yz': return c.y === c.z; }
    throw new Error('sección desconocida');
  };

  /* T-TAC-03  Frontera cúbica (B ≥ 2):  I(B) = (B−2)³ ;  S(B) = B³ − (B−2)³ = 6B² − 12B + 8. */
  T.interior = function (B) { return B < 2n ? 0n : (B - 2n) ** 3n; };
  T.frontera = function (B) { return B ** 3n - T.interior(B); };
  T.fronteraCerrada = function (B) { return B < 2n ? B ** 3n : 6n * B * B - 12n * B + 8n; };
  T.esFrontera = function (L, B, n) { if (!T.enDominio(L, B, n)) return false; var c = T.inv(L, B, n), u = B - 1n; return c.x === 0n || c.x === u || c.y === 0n || c.y === u || c.z === 0n || c.z === u; };

  /* T-TAC-04  Capas concéntricas (B = 2r+1 impar):  S_k = (2k+1)³ − (2k−1)³ = 24k² + 2 (k ≥ 1), S_0 = 1 ;
     (2r+1)³ = 1 + Σ_{k=1}^{r} (24k²+2).  Capa de n = máx(|x−r|,|y−r|,|z−r|). */
  T.capa = function (k) { return k === 0n ? 1n : 24n * k * k + 2n; };
  T.capaDe = function (L, B, n) { if (!T.enDominio(L, B, n)) return null; var r = (B - 1n) / 2n, c = T.inv(L, B, n), a = function (v) { v -= r; return v < 0n ? -v : v; }, m = a(c.x); if (a(c.y) > m) m = a(c.y); if (a(c.z) > m) m = a(c.z); return m; };

  /* T-TAC-05  Crecimiento cúbico recursivo:  B₀ = p, B_{k+1} = B_k³  ⇒  B_k = p^(3^k). */
  T.crecimiento = function (p, k) { var b = p; for (var i = 0; i < k; i++) b = b ** 3n; return b; };
  T.crecimientoCerrado = function (p, k) { return p ** (3n ** big(k)); };

  /* T-TAC-06  Simetría central:  n′ = 2L + B³ − 1 − n ;  n + n′ = 2L + B³ − 1 ;  B impar: n_c = L + (B³−1)/2. */
  T.simetrico = function (L, B, n) { return 2n * L + B ** 3n - 1n - n; };
  T.centro = function (L, B) { return (B % 2n === 1n) ? L + (B ** 3n - 1n) / 2n : null; };

  /* T-TAC-07  Incidencia prima volumétrica:  p | n  ⇔  x + B·y + B²·z ≡ −L (mod p).
     Por fila (y,z):  r_p = (−L − B·y − B²·z) mod p ;  x = r_p + k·p < B. */
  T.residuoFila = function (L, B, p, y, z) { return mod(-L - B * y - B * B * z, p); };
  T.contarFila = function (L, B, p, y, z) { var r = T.residuoFila(L, B, p, y, z); return r >= B ? 0n : (B - 1n - r) / p + 1n; };
  T.incidenciaFila = function (L, B, p, y, z) { var r = T.residuoFila(L, B, p, y, z), out = []; for (var x = r; x < B; x += p) out.push(x); return out; };
  T.divide = function (L, B, p, x, y, z) { return mod(T.dir(L, B, x, y, z), p) === 0n; };

  /* T-TAC-08  Orientación modular según B mod p:  B≡0: x ≡ −L (planos paralelos); B≡1: x+y+z ≡ −L (diagonales);
     B≡−1: x−y+z ≡ −L (diagonales alternos); general: x + b·y + b²·z ≡ −L, b = B mod p (ponderada). */
  T.orientacion = function (L, B, p) {
    var b = mod(B, p), tipo = b === 0n ? 'planos paralelos' : b === 1n ? 'planos diagonales' : (b === p - 1n && p > 2n) ? 'planos diagonales alternos' : 'orientación modular ponderada';
    return { b: b, b2: mod(b * b, p), rhs: mod(-L, p), tipo: tipo };
  };

  /* T-TAC-09  Acoplamiento toroide–cubo:  C = B, H = B² ;  u = x, v = y + B·z ;  x = u, y = v mod B, z = ⌊v/B⌋. */
  T.aToroide = function (L, B, n) { var c = T.inv(L, B, n); return { u: c.x, v: c.y + B * c.z }; };
  T.deToroide = function (L, B, u, v) { return L + u + B * v; };         // n = L + u + B·v  (misma identidad)
  T.deToroideCoord = function (B, u, v) { return { x: u, y: mod(v, B), z: fdiv(v, B) }; };

  /* T-TAC-10  Cierre orbital (capacidad M, paso q):  D = gcd(M,q) órbitas disjuntas de longitud T = M/gcd(M,q) ; T·q ≡ 0 (mod M). */
  T.orbitas = function (M, q) { var d = gcd(M, q); return { D: d, T: M / d, cierra: mod((M / d) * q, M) === 0n }; };

  /* T-TAC-11  Periodicidad factorial:  W_q = ∏_{p<q} p ;  F_q = { q·k : k ≥ q, gcd(k, W_q) = 1 } ;  P_q = q·W_q ;  O_q = φ(W_q). */
  function primosHasta(n) { var s = [], c = new Uint8Array(Number(n) + 1), i, j, out = []; for (i = 2; i <= Number(n); i++) { if (!c[i]) { out.push(big(i)); for (j = i * i; j <= Number(n); j += i) c[j] = 1; } } return out; }
  T.primosHasta = primosHasta;
  T.primosMenores = function (q) { return primosHasta(q - 1n); };
  T.W = function (q) { return T.primosMenores(q).reduce(function (a, p) { return a * p; }, 1n); };
  T.periodo = function (q) { return q * T.W(q); };
  T.ocupacionPeriodo = function (q) { return T.primosMenores(q).reduce(function (a, p) { return a * (p - 1n); }, 1n); };

  /* T-TAC-12  Ocupación modular exacta.  A_q(L,U) = ⌊U/q⌋ − ⌊(L−1)/q⌋ (múltiplos de q en [L,U]).
     a = máx(q, ⌈L/q⌉), b = ⌊U/q⌋ ; si a ≤ b:  O_q = Σ_{d | W_q} μ(d)(⌊b/d⌋ − ⌊(a−1)/d⌋) ; si a > b: 0. */
  T.multiplos = function (q, L, U) { return fdiv(U, q) - fdiv(L - 1n, q); };
  /* ── T-RACI (Reutilización Aritmética Conservativa de Intervalos) · contrato de X_MOTORS/ttac/raci.hpp ──
     Núcleo: O = Σ_{d | W} μ(d)(⌊b/d⌋ − ⌊(a−1)/d⌋), recorrido DFS de los productos libres de cuadrados con poda determinista:
       · C(d)=0 ⇒ todo múltiplo de d tiene C=0 (los múltiplos de d' ⊂ múltiplos de d)  → rama eliminada;
       · primos en orden ASCENDENTE: d·p_i > b ⇒ d·p_j > b para todo j ≥ i  → `break` exacto (en orden descendente este `break` es incorrecto).
     Estadísticas: visited (nodos), zero (ramas con C=0), terms (términos sumados), podadas (productos > b descartados por cota). */
  var R = T.raci = {};
  R.contadores = { criba: 0 };                          /* instrumentación: nº de ejecuciones del tamiz segmentado (prueba de no reiteración) */
  R.primosHasta = function (lim, cancelado) {          /* proveedor de primos < ∞ por tamiz segmentado: sin cota artificial; el límite es la memoria física */
    R.contadores.criba++;
    if (BigInt(lim) > 9007199254740991n) throw new Error('el dominio supera la representación exacta de índices físicos (2^53−1); la identidad aritmética sigue en BigInt');
    lim = Number(lim); var out = [], base = [], i, j, seg = 1048576, lo, hi, c, p, st;
    var r = Math.floor(Math.sqrt(lim)); var cb = new Uint8Array(r + 2);
    for (i = 2; i <= r; i++) { if (!cb[i]) { base.push(i); for (j = i * i; j <= r; j += i) cb[j] = 1; } }
    for (lo = 2; lo <= lim; lo += seg) {
      if (cancelado && cancelado()) throw new Error('RACI: cancelado');
      hi = Math.min(lim, lo + seg - 1); c = new Uint8Array(hi - lo + 1);
      for (i = 0; i < base.length; i++) { p = base[i]; if (p * p > hi) break; st = Math.max(p * p, Math.ceil(lo / p) * p); for (j = st; j <= hi; j += p) c[j - lo] = 1; }
      for (i = 0; i <= hi - lo; i++) if (!c[i]) out.push(BigInt(lo + i));
    }
    return out;
  };
  /* T-REIM (X_MOTORS): reducción estructural por invariancia. Estado S = (A,B) con A = ⌊(a−1)/d⌋, B = ⌊b/d⌋ (Ψ(d));
     F(i,A,B) = F(i+1,A,B) − F(i+1,⌊A/p_i⌋,⌊B/p_i⌋) ; F(i,A,A) = 0 ; F(r+1,A,B) = B − A ; H(a,b,W) = F(1,a−1,b).
     Implementación por capas hacia delante: estados equivalentes (misma Ψ) se FUSIONAN sumando su coeficiente entero (d₁∼d₂ ⇒ d₁m∼d₂m);
     estado con A = B → anulado (C_d = 0 ⇒ C_dm = 0); coeficiente 0 → cancelación algebraica anticipada; p_i > B (base ascendente) → saturación:
     los factores restantes no pueden dividir y el estado contribuye c·(B−A) de inmediato. Sin recursión (profundidad = nº de capas). */
  function baseValida(ps) {
    for (var iv = 0; iv < ps.length; iv++) {
      var pv = ps[iv]; if (typeof pv !== 'bigint' || pv < 2n || (iv > 0 && pv <= ps[iv - 1])) return false;
      for (var jv = 0; jv < iv && ps[jv] * ps[jv] <= pv; jv++) if (pv % ps[jv] === 0n) return false;
    }
    return true;
  }
  R.reim = function (a, b, ps) {
    var st = { estados: 1n, fusiones: 0n, anulados: 0n, cancelados: 0n, saturados: 0n, capas: 0n, anchoMax: 1n };
    if (a < 1n) return { error: 'DOMINIO_INVALIDO', stats: st };
    if (!baseValida(ps)) return { error: 'BASE_INVALIDA', stats: st };
    if (a > b) return { valor: 0n, stats: st };
    if (b <= 9007199254740991n) {                      /* vía de enteros nativos exactos (todo estado y coeficiente < 2^53): mismos pasos, sin BigInt por estado */
      var nb = Number(b), na = Number(a - 1n), nps = ps.map(Number), tn = 0n, curN = new Map(), ii, pp, nxN, ent, cc, AA, BB, mapA, xa, key2;
      var safe = true, acc = 0;                           /* acumulador de contribución: se mantiene en Number mientras |acc| < 2^53 y se vuelca a BigInt antes de salir de rango */
      function ponN(m, A_, B_, c_) {
        if (A_ === B_) { st.anulados++; return; }
        var mm = m.get(B_); if (!mm) { mm = new Map(); m.set(B_, mm); }
        var x = mm.get(A_); if (x !== undefined) { mm.set(A_, x + c_); st.fusiones++; } else { mm.set(A_, c_); st.estados++; }
      }
      function vuelca() { tn += BigInt(acc); acc = 0; }
      function suma(c_, w_) { var t_ = c_ * w_; if (!Number.isSafeInteger(t_) || !Number.isSafeInteger(acc + t_)) { vuelca(); tn += BigInt(c_) * BigInt(w_); } else acc += t_; }
      ponN(curN, na, nb, 1);
      for (ii = 0; ii < nps.length && curN.size; ii++) {
        pp = nps[ii]; nxN = new Map(); st.capas++; var ancho = 0;
        for (var eb of curN) { BB = eb[0]; for (var ea of eb[1]) { AA = ea[0]; cc = ea[1];
          if (cc === 0) { st.cancelados++; continue; }
          if (pp > BB) { suma(cc, BB - AA); st.saturados++; continue; }
          ponN(nxN, AA, BB, cc); ponN(nxN, Math.floor(AA / pp), Math.floor(BB / pp), -cc);
          if (!Number.isSafeInteger(Math.abs(cc) * 2)) { safe = false; } } }
        curN = nxN; for (var q2 of curN.values()) ancho += q2.size; if (BigInt(ancho) > st.anchoMax) st.anchoMax = BigInt(ancho);
        if (!safe) break;
      }
      if (safe) { for (var eb2 of curN) { for (var ea2 of eb2[1]) suma(ea2[1], eb2[0] - ea2[0]); } vuelca(); return { valor: tn, stats: st }; }
      st = { estados: 1n, fusiones: 0n, anulados: 0n, cancelados: 0n, saturados: 0n, capas: 0n, anchoMax: 1n };   /* coeficientes fuera de rango nativo: se repite por la vía BigInt exacta */
    }
    var tot = 0n, cur = new Map(), i, p, nx, it, e, k, c, A, B, A2, B2;
    cur.set((a - 1n) + ',' + b, { A: a - 1n, B: b, c: 1n });
    function pon(m, A_, B_, c_) {
      if (A_ === B_) { st.anulados++; return; }
      var key = A_ + ',' + B_, x = m.get(key);
      if (x) { x.c += c_; st.fusiones++; } else { m.set(key, { A: A_, B: B_, c: c_ }); st.estados++; }
    }
    for (i = 0; i < ps.length && cur.size; i++) {
      p = ps[i]; nx = new Map(); st.capas++;
      for (e of cur.values()) {
        c = e.c; A = e.A; B = e.B;
        if (c === 0n) { st.cancelados++; continue; }
        if (p > B) { tot += c * (B - A); st.saturados++; continue; }
        pon(nx, A, B, c); A2 = A / p; B2 = B / p; pon(nx, A2, B2, -c);
      }
      cur = nx; if (BigInt(cur.size) > st.anchoMax) st.anchoMax = BigInt(cur.size);
    }
    for (e of cur.values()) tot += e.c * (e.B - e.A);
    return { valor: tot, stats: st };
  };
  /* T-REIM §4/§6: Ψ(d) = (⌊b/d⌋, ⌊(a−1)/d⌋) y clases de equivalencia de los divisores d ∈ [d0, d1]; devuelve estados distintos, divisores nulos (C_d = 0) y las clases con ≥ 2 divisores. */
  R.psi = function (a, b, d) { return [fdiv(b, d), fdiv(a - 1n, d)]; };
  R.clasesPsi = function (a, b, d0, d1) {
    var mapa = new Map(), d, k, nulos = 0n, multi = [];
    for (d = d0; d <= d1; d++) { k = fdiv(b, d) + ',' + fdiv(a - 1n, d); if (!mapa.has(k)) mapa.set(k, { B: fdiv(b, d), A: fdiv(a - 1n, d), d0: d, d1: d, n: 0n }); var e = mapa.get(k); e.d1 = d; e.n++; if (e.A === e.B) nulos++; }
    mapa.forEach(function (e) { if (e.n >= 2n) multi.push({ A: e.A, B: e.B, d0: e.d0, d1: e.d1, n: e.n, ocupacion: e.B - e.A }); });
    return { divisores: d1 - d0 + 1n, estados: BigInt(mapa.size), nulos: nulos, clases: multi };
  };
  R.nucleo = function (a, b, ps, st) {                  /* a,b enteros BigInt; ps ascendente; st = {visited,zero,terms,podadas} (se actualiza) */
    st = st || { visited: 0n, zero: 0n, terms: 0n, podadas: 0n };
    if (a < 1n) return { error: 'DOMINIO_INVALIDO', stats: st };
    for (var iv = 0; iv < ps.length; iv++) {                  /* base: enteros ≥ 2, estrictamente ascendentes, sin divisores entre los anteriores (la poda por producto y la identidad de Möbius lo exigen) */
      var pv = ps[iv]; if (typeof pv !== 'bigint' || pv < 2n || (iv > 0 && pv <= ps[iv - 1])) return { error: 'BASE_INVALIDA', stats: st };
      for (var jv = 0; jv < iv && ps[jv] * ps[jv] <= pv; jv++) if (pv % ps[jv] === 0n) return { error: 'BASE_INVALIDA', stats: st };
    }
    if (a > b) return { valor: 0n, stats: st };
    var tot = 0n, lo = a - 1n;
    (function walk(d, start, neg) {
      st.visited++; var c = fdiv(b, d) - fdiv(lo, d);
      if (c === 0n) { st.zero++; return; }
      st.terms++; tot += neg ? -c : c;
      for (var k = start; k < ps.length; k++) { var nx = d * ps[k]; if (nx > b) { st.podadas += BigInt(ps.length - k); break; } walk(nx, k + 1, !neg); }
    })(1n, 0, false);
    return { valor: tot, stats: st };
  };
  /* family: contrato del .hpp. opts.proveedor(q)→primos < q ascendentes (por defecto: tamiz segmentado hasta min(q−1,b));
     opts.certificado(q)→bool (autoridad de primalidad delegada: OM337/certificates; sin él no se exige).
     Resultado { valor, stats } | { error: 'DOMINIO_INVALIDO'|'PRIMO_INVALIDO'|'PROVEEDOR_AUSENTE' }  (sin excepciones). */
  /* entero exacto: BigInt, Number que cumpla Number.isSafeInteger, o cadena decimal exacta; cualquier otra forma → null (sin coerción) */
  function enteroExacto(x) {
    if (typeof x === 'bigint') return x;
    if (typeof x === 'number') return Number.isSafeInteger(x) ? BigInt(x) : null;
    if (typeof x === 'string' && /^[0-9]+$/.test(x)) return BigInt(x);
    return null;
  }
  R.enteroExacto = enteroExacto;
  R.family = function (L, U, q, opts) {
    opts = opts || {}; L = enteroExacto(L); U = enteroExacto(U); q = enteroExacto(q);
    if (L === null || U === null || q === null) return { error: 'ENTRADA_NO_ENTERA' };
    if (L < 2n || U < L || q < 2n) return { error: 'DOMINIO_INVALIDO' };
    if (opts.certificado) {                                              /* autoridad delegada: su indisponibilidad es un estado, no una excepción */
      var cert; try { cert = opts.certificado(q); } catch (e) { return { error: 'CERTIFICADOR_NO_DISPONIBLE', detalle: String(e && e.message || e) }; }
      if (cert !== true) return { error: 'PRIMO_INVALIDO' };
    }
    var a = cdiv(L, q); if (a < q) a = q; var b = fdiv(U - 1n, q);      /* intervalo semiabierto [L,U) como en raci.hpp */
    if (a > b) {                                                         /* intervalo sin múltiplos admisibles: q igualmente debe ser primo (divisores primos ≤ √q, raíz entera exacta) */
      var rq = 1n; while (rq * rq <= q) rq *= 2n; var lo2 = rq / 2n, hi2 = rq; while (lo2 < hi2) { var md = (lo2 + hi2 + 1n) / 2n; if (md * md <= q) lo2 = md; else hi2 = md - 1n; }
      var pr; try { pr = R.primosHasta(lo2, opts.cancelado); } catch (e) { return { error: 'PROVEEDOR_AUSENTE', detalle: String(e && e.message || e) }; }
      for (var z = 0; z < pr.length; z++) if (q % BigInt(pr[z]) === 0n) return { error: 'PRIMO_INVALIDO' };
      return { valor: 0n, stats: { visited: 0n, zero: 0n, terms: 0n, podadas: 0n } };
    }
    /* autoridad de la base: exactamente {primos < q} (con a ≤ b: b ≥ q, luego lim = q−1). Una sola criba por llamada: la base propia del motor; un proveedor externo se contrasta con ella. */
    var lim = q - 1n < b ? q - 1n : b, ref, ps = null, k;
    try { ref = R.primosHasta(lim, opts.cancelado); } catch (e) { return { error: 'PROVEEDOR_AUSENTE', detalle: String(e && e.message || e) }; }
    if (opts.proveedor) {
      var ext; try { ext = opts.proveedor(q); } catch (e) { return { error: 'PROVEEDOR_AUSENTE', detalle: String(e && e.message || e) }; }
      if (!Array.isArray(ext)) return { error: 'PROVEEDOR_AUSENTE' };
      if (ext.length !== ref.length) return { error: 'BASE_INCOMPLETA' };
      for (k = 0; k < ext.length; k++) { var v = enteroExacto(ext[k]); if (v === null || v !== BigInt(ref[k])) return { error: 'BASE_INCOMPLETA' }; }
    }
    ps = ref;
    for (k = 0; k < ps.length; k++) if (q % BigInt(ps[k]) === 0n) return { error: 'PRIMO_INVALIDO' };   /* q primo ⇔ ningún primo < q lo divide */
    return opts.metodo === 'mobius' ? R.nucleo(a, b, ps, null) : R.reim(a, b, ps);   /* T-REIM es el núcleo prioritario; Möbius con poda queda como referencia (opts.metodo = 'mobius') */
  };
  R.update = function (viejo, saliente, entrante) {       /* O_q(J) = O_q(I) − O_q(I\J) + O_q(J\I) */
    viejo = enteroExacto(viejo); saliente = enteroExacto(saliente); entrante = enteroExacto(entrante);
    if (viejo === null || saliente === null || entrante === null) return { error: 'ENTRADA_NO_ENTERA' };
    if (saliente < 0n || entrante < 0n || viejo < saliente) return { error: 'DOMINIO_INVALIDO' };
    return { valor: viejo - saliente + entrante };
  };
  R.intervaloInclusivo = function (L, U) { return L >= U ? [0n, -1n] : [L, U - 1n]; };   /* [L,U) → [a,b] */
  T.ocupacionFamilia = function (q, L, U) {            /* O_q sobre [L,U] inclusivo; misma identidad, un solo núcleo */
    if (U < L) return 0n;   /* intervalo inclusivo vacío */ var L2 = L < 2n ? 2n : L, r = R.family(L2, (U < L2 ? L2 : U) + 1n, q, {});     /* [L,U] inclusivo → [L,U+1) */ if (r.error) throw new Error('T-RACI: ' + r.error + (r.detalle ? ' (' + r.detalle + ')' : '')); return r.valor;
  };

  /* T-TAC-13  Proyección primorial:  P_j = ∏_{i≤j} p_i ;  (n mod P_{j+1}) mod P_j = n mod P_j. */
  T.primerosN = function (n) { n = Number(n); var lim = 128; for (;;) { var ps = R.primosHasta(lim); if (ps.length >= n) return ps.slice(0, n); lim *= 2; } };   /* los n primeros primos, sin cota fija */
  T.primorial = function (j) { return T.primerosN(j).reduce(function (a, p) { return a * p; }, 1n); };
  T.proyecta = function (n, j) { j = Number(j); return mod(mod(n, T.primorial(j + 1)), T.primorial(j)) === mod(n, T.primorial(j)); };

  /* T-TAC-14  Ocupación residual:  φ(P) = ∏ (p−1) ;  ρ(P) = ∏ (p−1)/p  (se devuelve la fracción exacta φ/P). */
  T.phiPrimorial = function (j) { return T.primerosN(j).reduce(function (a, p) { return a * (p - 1n); }, 1n); };
  T.densidadPrimorial = function (j) { return { num: T.phiPrimorial(j), den: T.primorial(j) }; };

  /* T-TAC-15  Intersección modular:  p | n ∧ q | n ⇔ pq | n  (p ≠ q primos) ;  conjunto S: ∏S | n. Conteo en el cubo. */
  T.intersecta = function (n, S) { var m = S.reduce(function (a, p) { return a * p; }, 1n); return mod(n, m) === 0n; };
  T.contarInterseccion = function (L, B, S) { var m = S.reduce(function (a, p) { return a * p; }, 1n); return T.multiplos(m, L, L + B ** 3n - 1n); };

  /* T-TAC-16  Incidencia sobre secciones  n = A + α·i + β·j :  α·i + β·j ≡ −A (mod p).
     p ∤ α:  i ≡ −α⁻¹(A + β·j) (mod p).  p | α, p ∤ β:  condición solo sobre j.  p | α y p | β:  sección completa dentro/fuera según A. */
  T.seccion = function (A, al, be, p, j) {
    var a = mod(al, p), b = mod(be, p);
    if (a !== 0n) return { caso: 'i', i0: mod(-inv(a, p) * (A + be * j), p) };
    if (b !== 0n) return { caso: 'j', j0: mod(-inv(b, p) * A, p), cumple: mod(be * j + A, p) === 0n };
    return { caso: 'completa', cumple: mod(A, p) === 0n };
  };
  /* Diagonal x=y:  n = L + (B+1)·x + B²·z ;  si B ≡ −1 (mod p):  z ≡ −L (mod p). */
  T.diagonalXY = function (L, B, p) { return { A: L, alfa: B + 1n, beta: B * B, reducida: mod(B + 1n, p) === 0n && mod(B * B, p) === 1n, z0: mod(-L, p) }; };

  /* ═══ T-TAC-21 · Extensión Toroidal Conservativa (TTAC.md §T-TAC-21) ═══ */
  var X21 = T.ext = {};
  X21.E = function (L, M, n) { if (M <= 0n || n < L) return null; return { k: fdiv(n - L, M), r: mod(n - L, M) }; };            /* 𝓔_M(n) = (⌊(n−L)/M⌋, (n−L) mod M) */
  X21.Einv = function (L, M, k, r) { return L + k * M + r; };                                                                   /* 𝓔_M⁻¹(k,r) = L + kM + r */
  X21.ciclo = function (L, M, k) { return [L + k * M, L + (k + 1n) * M]; };                                                      /* I_k = [L+kM, L+(k+1)M) */
  X21.conservaModular = function (M, P) { return mod(M, P) === 0n; };                                                            /* 21.1: P | M ⇒ n_{k+1}(r) ≡ n_k(r) (mod P) */
  X21.periodoCiclos = function (M, P) { return P / gcd(M, P); };                                                                 /* 21.2: T = P / gcd(M,P) */
  X21.redim = function (L, M, Mp, n) { var e = X21.E(L, M, n), s = e.k * M + e.r; return { k: fdiv(s, Mp), r: mod(s, Mp) }; };   /* 21.3 */
  X21.bloque = function (L, K, V, j) { return [L + fdiv(j * K, V), L + fdiv((j + 1n) * K, V)]; };                                /* J_j = [L+⌊jK/V⌋, L+⌊(j+1)K/V⌋) */
  X21.bloqueDe = function (L, K, V, n) { return fdiv((n - L + 1n) * V - 1n, K); };                                               /* 21.4: j(n) = ⌊((n−L+1)V−1)/K⌋ */
  X21.cuboExt = function (L, B, n) { var s = n - L, M = B * B * B, k = fdiv(s, M), r = mod(s, M); return { k: k, x: mod(r, B), y: mod(fdiv(r, B), B), z: fdiv(r, B * B), u: mod(r, B), v: fdiv(r, B) }; };   /* 21.5: u=x, v=y+Bz */
  X21.cuboExtInv = function (L, B, k, x, y, z) { return L + k * B * B * B + x + B * y + B * B * z; };
  X21.toroExtInv = function (L, B, k, u, v) { return L + k * B * B * B + u + B * v; };
  X21.bitsIndice = function (k) { return k < 1n ? 0 : k.toString(2).length; };                                                  /* 21.6: b(k) = ⌊log₂k⌋+1 */
  /* ═══ T-TAC-22 · Coacoplamiento Representacional Multiescala (TTAC.md §T-TAC-22) ═══ */
  var X22 = T.cm = {};
  X22.plano = function (L, C, n) { var s = n - L; return { j: fdiv(s, C), c: mod(s, C) }; };                                     /* 22.1: s = c + C·j */
  X22.comunes = function (V, delta) { var d = delta < 0n ? -delta : delta; return V > d ? V - d : 0n; };                         /* 22.2: J = máx(0, V − |Δ|) */
  X22.conservan = function (V, m, delta) { return mod(delta, m) === 0n ? V : 0n; };                                              /* 22.2: R_m = V·1[m | Δ] */
  X22.reduccion = function (L, Q, x) { return mod(L + x, Q); };                                                                  /* 22.3: Q | B ⇒ n ≡ L + x (mod Q) */
  X22.ocupacionPeriodos = function (q, h) { return h * T.ocupacionPeriodo(q); };                                                 /* 22.4: |I| = hP_q ⇒ O_q = hφ(W_q) */
  X22.periodoConjunto = function (Ps) { return Ps.reduce(function (a, b) { return a / gcd(a, b) * b; }, 1n); };                   /* 22.5: Q = mcm(P_i) */
  X22.periodoMinimoConjunto = function (Ps, M) { var Q = X22.periodoConjunto(Ps); return Q / gcd(Q, M); };                        /* 22.5: T = Q / gcd(Q,M) */
  X22.palomar = function (M, P) { return cdiv(M, P); };                                                                          /* 22.6: ⌈M/P⌉ posiciones por píxel (si M > P) */
  X22.bufferBytes = function (F, W, H) { return 4n * F * W * H; };                                                               /* 22.8: M_búfer = 4FWH */

  /* Contrato de entrada de TODAS las capacidades públicas: BigInt tal cual; Number solo si Number.isSafeInteger (se convierte a BigInt exacto);
     cadena decimal exacta → BigInt; arreglos elemento a elemento; Number no entero o no seguro → TypeError('ENTRADA_NO_ENTERA'); el resto (etiquetas, objetos, funciones) sin cambios.
     Nunca hay redondeo silencioso: la aritmética interna es siempre BigInt. */
  function normaliza(x) {
    var t = typeof x, i, y, out = null;
    if (t === 'bigint') return x;
    if (t === 'number') { if (!Number.isSafeInteger(x)) throw new TypeError('ENTRADA_NO_ENTERA: ' + String(x)); return BigInt(x); }
    if (t === 'string') return /^-?[0-9]+$/.test(x) ? BigInt(x) : x;
    if (Array.isArray(x)) { for (i = 0; i < x.length; i++) { y = normaliza(x[i]); if (y !== x[i]) { if (!out) out = x.slice(); out[i] = y; } } return out || x; }
    return x;
  }
  function envolver(fn) {
    return function () {
      var a = arguments, n = a.length, i, y, args = null;
      for (i = 0; i < n; i++) { if (typeof a[i] === 'bigint') continue; y = normaliza(a[i]); if (y !== a[i]) { if (!args) args = Array.prototype.slice.call(a); args[i] = y; } }
      return fn.apply(this, args || a);
    };
  }
  function contrato(obj, excepto) { Object.keys(obj).forEach(function (k) { if (typeof obj[k] === 'function' && excepto.indexOf(k) < 0) obj[k] = envolver(obj[k]); }); }
  /* Precondiciones matemáticas de cada capacidad pública (tras normalizar a BigInt). Incumplimiento → RangeError('DOMINIO_INVALIDO: …'). */
  function pos(x) { return typeof x === 'bigint' && x > 0n; }
  function nn(x) { return typeof x === 'bigint' && x >= 0n; }
  function canon(x, m) { return typeof x === 'bigint' && x >= 0n && x < m; }
  function listaPos(S) { return Array.isArray(S) && S.length > 0 && S.every(pos); }
  var PRE = {
    T: {
      dir: [function (a) { return pos(a[1]) && canon(a[2], a[1]) && canon(a[3], a[1]) && canon(a[4], a[1]); }, 'B ≥ 1 y 0 ≤ x,y,z < B'],
      inv: [function (a) { return pos(a[1]); }, 'B ≥ 1'], enDominio: [function (a) { return pos(a[1]); }, 'B ≥ 1'],
      cardSeccion: [function (a) { return pos(a[0]); }, 'B ≥ 1'], enSeccion: [function (a) { return pos(a[1]) && ['x', 'y', 'z', 'xy', 'xz', 'yz'].indexOf(a[3]) >= 0; }, 'B ≥ 1 y tipo ∈ {x,y,z,xy,xz,yz}'],
      interior: [function (a) { return pos(a[0]); }, 'B ≥ 1'], frontera: [function (a) { return pos(a[0]); }, 'B ≥ 1'], fronteraCerrada: [function (a) { return pos(a[0]); }, 'B ≥ 1'], esFrontera: [function (a) { return pos(a[1]); }, 'B ≥ 1'],
      capa: [function (a) { return nn(a[0]); }, 'k ≥ 0'], capaDe: [function (a) { return pos(a[1]) && a[1] % 2n === 1n; }, 'B impar ≥ 1 (B = 2r+1)'],
      crecimiento: [function (a) { return nn(a[0]) && nn(a[1]); }, 'p ≥ 0 y k ≥ 0'], crecimientoCerrado: [function (a) { return nn(a[0]) && nn(a[1]); }, 'p ≥ 0 y k ≥ 0'],
      simetrico: [function (a) { return pos(a[1]); }, 'B ≥ 1'], centro: [function (a) { return pos(a[1]); }, 'B ≥ 1'],
      residuoFila: [function (a) { return pos(a[1]) && a[2] >= 2n && canon(a[3], a[1]) && canon(a[4], a[1]); }, 'B ≥ 1, p ≥ 2, 0 ≤ y,z < B'], contarFila: [function (a) { return pos(a[1]) && a[2] >= 2n && canon(a[3], a[1]) && canon(a[4], a[1]); }, 'B ≥ 1, p ≥ 2, 0 ≤ y,z < B'],
      incidenciaFila: [function (a) { return pos(a[1]) && a[2] >= 2n && canon(a[3], a[1]) && canon(a[4], a[1]); }, 'B ≥ 1, p ≥ 2, 0 ≤ y,z < B'],
      divide: [function (a) { return pos(a[1]) && a[2] >= 2n && canon(a[3], a[1]) && canon(a[4], a[1]) && canon(a[5], a[1]); }, 'B ≥ 1, p ≥ 2, 0 ≤ x,y,z < B'], orientacion: [function (a) { return pos(a[1]) && a[2] >= 2n; }, 'B ≥ 1, p ≥ 2'],
      W: [function (a) { return a[0] >= 2n; }, 'q ≥ 2'], periodo: [function (a) { return a[0] >= 2n; }, 'q ≥ 2'], ocupacionPeriodo: [function (a) { return a[0] >= 2n; }, 'q ≥ 2'],
      multiplos: [function (a) { return pos(a[0]); }, 'm ≥ 1'], primorial: [function (a) { return nn(a[0]); }, 'j ≥ 0'], proyecta: [function (a) { return nn(a[1]); }, 'j ≥ 0'],
      phiPrimorial: [function (a) { return nn(a[0]); }, 'j ≥ 0'], densidadPrimorial: [function (a) { return nn(a[0]); }, 'j ≥ 0'], primerosN: [function (a) { return nn(a[0]); }, 'n ≥ 0'],
      intersecta: [function (a) { return listaPos(a[1]); }, 'S no vacío de enteros ≥ 1'], contarInterseccion: [function (a) { return pos(a[1]) && listaPos(a[2]); }, 'B ≥ 1, S no vacío de enteros ≥ 1'],
      diagonalXY: [function (a) { return pos(a[1]) && a[2] >= 2n; }, 'B ≥ 1, p ≥ 2'], gcd: [function (a) { return typeof a[0] === 'bigint' && typeof a[1] === 'bigint'; }, 'enteros']
    },
    X21: {
      E: [function (a) { return typeof a[1] === 'bigint'; }, 'enteros'], Einv: [function (a) { return pos(a[1]) && nn(a[2]) && canon(a[3], a[1]); }, 'M ≥ 1, k ≥ 0, 0 ≤ r < M'], ciclo: [function (a) { return pos(a[1]) && nn(a[2]); }, 'M ≥ 1, k ≥ 0'],
      conservaModular: [function (a) { return pos(a[0]) && pos(a[1]); }, 'M ≥ 1, P ≥ 1'], periodoCiclos: [function (a) { return pos(a[0]) && pos(a[1]); }, 'M ≥ 1, P ≥ 1'], redim: [function (a) { return pos(a[1]) && pos(a[2]); }, 'M ≥ 1, M′ ≥ 1'],
      bloque: [function (a) { return pos(a[1]) && pos(a[2]) && canon(a[3], a[2]); }, 'K ≥ 1, V ≥ 1, 0 ≤ j < V'], bloqueDe: [function (a) { return pos(a[1]) && pos(a[2]); }, 'K ≥ 1, V ≥ 1'], cuboExt: [function (a) { return pos(a[1]); }, 'B ≥ 1'],
      cuboExtInv: [function (a) { return pos(a[1]) && nn(a[2]) && canon(a[3], a[1]) && canon(a[4], a[1]) && canon(a[5], a[1]); }, 'B ≥ 1, k ≥ 0, 0 ≤ x,y,z < B'], toroExtInv: [function (a) { return pos(a[1]) && nn(a[2]) && canon(a[3], a[1]) && canon(a[4], a[1] * a[1]); }, 'B ≥ 1, k ≥ 0, 0 ≤ u < B, 0 ≤ v < B²'],
      bitsIndice: [function (a) { return nn(a[0]); }, 'k ≥ 0']
    },
    X22: {
      plano: [function (a) { return pos(a[1]); }, 'C ≥ 1'], comunes: [function (a) { return nn(a[0]); }, 'V ≥ 0'], conservan: [function (a) { return nn(a[0]) && pos(a[1]); }, 'V ≥ 0, m ≥ 1'], reduccion: [function (a) { return pos(a[1]); }, 'Q ≥ 1'],
      ocupacionPeriodos: [function (a) { return a[0] >= 2n && nn(a[1]); }, 'q ≥ 2, h ≥ 0'], periodoConjunto: [function (a) { return listaPos(a[0]); }, 'Ps no vacío de enteros ≥ 1'], periodoMinimoConjunto: [function (a) { return listaPos(a[0]) && pos(a[1]); }, 'Ps no vacío ≥ 1, M ≥ 1'],
      palomar: [function (a) { return nn(a[0]) && pos(a[1]); }, 'M ≥ 0, P ≥ 1'], bufferBytes: [function (a) { return nn(a[0]) && nn(a[1]) && nn(a[2]); }, 'F,W,H ≥ 0']
    }
  };
  function conPre(obj, tabla, nombre) {
    Object.keys(tabla).forEach(function (k) {
      var f = obj[k], c = tabla[k][0], msg = tabla[k][1]; if (typeof f !== 'function') return;
      obj[k] = function () { if (!c(arguments)) throw new RangeError('DOMINIO_INVALIDO: ' + nombre + '.' + k + ' requiere ' + msg); return f.apply(this, arguments); };
    });
  }
  conPre(T, PRE.T, 'T'); conPre(X21, PRE.X21, 'T.ext'); conPre(X22, PRE.X22, 'T.cm');   /* capa interna: la precondición ve argumentos ya normalizados por la capa externa (contrato) */
  contrato(T, ['primosHasta', 'primosMenores']);
  contrato(R, ['family', 'primosHasta', 'enteroExacto', 'update']);   /* family y update validan por su cuenta y devuelven estados estructurados */
  contrato(X21, []); contrato(X22, []);
  T.contrato = { normaliza: normaliza, envolver: envolver };

  [R, X21, X22, T.contrato, T].forEach(Object.freeze);   /* el motor no puede ser reemplazado ni ampliado por código externo */
  if (typeof module !== 'undefined' && module.exports) module.exports = T; else root.TTAC = T;
})(typeof self !== 'undefined' ? self : this);
