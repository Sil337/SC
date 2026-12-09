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
    var c = T.inv(L, B, n);
    switch (tipo) { case 'z': return c.z === k; case 'y': return c.y === k; case 'x': return c.x === k;
      case 'xy': return c.x === c.y; case 'xz': return c.x === c.z; case 'yz': return c.y === c.z; }
    throw new Error('sección desconocida');
  };

  /* T-TAC-03  Frontera cúbica (B ≥ 2):  I(B) = (B−2)³ ;  S(B) = B³ − (B−2)³ = 6B² − 12B + 8. */
  T.interior = function (B) { return B < 2n ? 0n : (B - 2n) ** 3n; };
  T.frontera = function (B) { return B ** 3n - T.interior(B); };
  T.fronteraCerrada = function (B) { return B < 2n ? B ** 3n : 6n * B * B - 12n * B + 8n; };
  T.esFrontera = function (L, B, n) { var c = T.inv(L, B, n), u = B - 1n; return c.x === 0n || c.x === u || c.y === 0n || c.y === u || c.z === 0n || c.z === u; };

  /* T-TAC-04  Capas concéntricas (B = 2r+1 impar):  S_k = (2k+1)³ − (2k−1)³ = 24k² + 2 (k ≥ 1), S_0 = 1 ;
     (2r+1)³ = 1 + Σ_{k=1}^{r} (24k²+2).  Capa de n = máx(|x−r|,|y−r|,|z−r|). */
  T.capa = function (k) { return k === 0n ? 1n : 24n * k * k + 2n; };
  T.capaDe = function (L, B, n) { var r = (B - 1n) / 2n, c = T.inv(L, B, n), a = function (v) { v -= r; return v < 0n ? -v : v; }, m = a(c.x); if (a(c.y) > m) m = a(c.y); if (a(c.z) > m) m = a(c.z); return m; };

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
  T.ocupacionFamilia = function (q, L, U) {
    /* Möbius exacto sin operaciones de bits (JS las trunca a 32 bits): DFS sobre divisores libres de cuadrados de W_q,
       podado cuando d > b (⌊b/d⌋ = ⌊(a−1)/d⌋ = 0). Solo hacen falta primos p < q con p ≤ b. */
    var a = cdiv(L, q); if (a < q) a = q; var b = fdiv(U, q); if (a > b) return 0n;
    var lim = q - 1n < b ? q - 1n : b;
    if (lim > 50000000n) throw new Error('ocupacionFamilia: cota de primos > 5e7 (límite de memoria del tamiz de primos pequeños)');
    var ps = primosHasta(lim), tot = 0n, am = a - 1n;
    (function dfs(i, d, s) {
      tot += s * (fdiv(b, d) - fdiv(am, d));
      for (var k = i; k < ps.length; k++) { var nd = d * ps[k]; if (nd > b) break; dfs(k + 1, nd, -s); }
    })(0, 1n, 1n);
    return tot;
  };

  /* T-TAC-13  Proyección primorial:  P_j = ∏_{i≤j} p_i ;  (n mod P_{j+1}) mod P_j = n mod P_j. */
  T.primorial = function (j) { return primosHasta(200n).slice(0, j).reduce(function (a, p) { return a * p; }, 1n); };
  T.proyecta = function (n, j) { return mod(mod(n, T.primorial(j + 1)), T.primorial(j)) === mod(n, T.primorial(j)); };

  /* T-TAC-14  Ocupación residual:  φ(P) = ∏ (p−1) ;  ρ(P) = ∏ (p−1)/p  (se devuelve la fracción exacta φ/P). */
  T.phiPrimorial = function (j) { return primosHasta(200n).slice(0, j).reduce(function (a, p) { return a * (p - 1n); }, 1n); };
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

  if (typeof module !== 'undefined' && module.exports) module.exports = T; else root.TTAC = T;
})(typeof self !== 'undefined' ? self : this);
