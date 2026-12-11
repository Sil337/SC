/* SPARTACO — VPSI-SPARTACO SECURITY-OMEGA · 2026
 * Autor del teorema: Ilver Villasmil
 * T-CCAC — revisión de referencia, independiente de los motores matemáticos.
 * 00. SEGURIDAD: recursos concedidos externamente; aritmética entera exacta;
 * ninguna autoridad de primalidad; sin límites artificiales del dominio.
 */
(function(root){'use strict';
const SEGURIDAD=Object.freeze({id:'T-CCAC',version:'2.0.0',rol:'OPTIMIZACION',autoridad_matematica:false,recursos:'CONCESION_EXTERNA',estado_enlace:'PENDIENTE'});
function Z(x){if(typeof x==='bigint')return x;if(typeof x==='number'&&Number.isSafeInteger(x))return BigInt(x);if(typeof x==='string'&&/^-?\d+$/.test(x))return BigInt(x);throw new TypeError('entero exacto requerido');}
function N(x){x=Z(x);if(x<0n)throw new RangeError('magnitud negativa');return x;}
const min=(a,b)=>a<b?a:b;
const ceil=(a,b)=>(a+b-1n)/b;
// 01. T-CCAC-04: partición perezosa; frontera exacta.
function* segmentos(A,B,cfn){let s=Z(A),b=Z(B),k=0n;if(b<s)throw new RangeError('dominio invertido');while(s<b){let c=N(cfn(k,s));if(!c)throw new RangeError('capacidad nula: suspensión');let u=min(b,s+c);yield [s,u];s=u;k++;}}
function cubre(A,B,lista){let s=Z(A),b=Z(B);for(const [l,u] of lista){if(l!==s||u<=l||u>b)return false;s=u;}return s===b;}
// 02. T-CCAC-05: plegado ordenado; F debe ser homomorfismo de concatenación.
function plegar(e,oplus,partes){let r=e;for(const c of partes)r=oplus(r,c);return r;}
// 03. T-CCAC-06: unidades enteras coherentes (bytes, ticks, energía cuantizada).
function capDinamica(p){let m=N(p.M),a=N(p.A)+N(p.S)+N(p.J),b=N(p.b);if(!b)throw new RangeError('b=0');return m<a?0n:(m-a)/b;}
function capEstatica(Me,be){let b=N(be);if(!b)throw new RangeError('be=0');return N(Me)/b;}
function retencionCabe(S,Me){return N(S)<=N(Me);}
// null = ausencia de cota declarada; no equivale a recursos físicos infinitos.
function limite(x){return x===null||x===Infinity?null:N(x);}
function procesualConstante(T,E,t,e){T=limite(T);E=limite(E);t=N(t);e=N(e);let a=T===null||t===0n?null:T/t,b=E===null||e===0n?null:E/e;return a===null?b:b===null?a:min(a,b);}
// 04. T-CCAC-07: capacidad acumulativa; estado no acotado explícito.
function acumulativa(ns){let r=0n;for(const n of ns)r+=N(n);return r;}
function acumulativaConstante(Cd,Cp){let d=N(Cd),p=limite(Cp);return d===0n?0n:p===null?null:d*p;}
// 05. T-CCAC-08/09/10: magnitudes exactas, cociente racional.
function bitsResultado(n,b){let x=N(n)*((1n<<N(b))-1n);return x===0n?0n:BigInt(x.toString(2).length);}
function cotaBitsResultado(n,b){n=N(n);b=N(b);return n===0n?0n:b+(n<=1n?0n:BigInt((n-1n).toString(2).length));}
function cotaGarantizada(c,T,t,E,e){return acumulativaConstante(c,procesualConstante(T,E,t,e));}
function extension(a,b){a=N(a);b=N(b);if(!b)throw new RangeError('denominador cero');let x=a,y=b;while(y){[x,y]=[y,x%y];}return Object.freeze({num:a/x,den:b/x});}
// 06. T-CCAC-11: óptimo exacto para etapas de tamaño constante, no para políticas variables.
function optimizarConstante(p){let d=N(p.Cd),best={n:0n,K:0n,cobertura:0n};for(let n=1n;n<=d;n++){let K=procesualConstante(p.Tmax,p.Emax,p.t(n),p.e(n)),c=acumulativaConstante(n,K);if(c===null)return {n,K,cobertura:null};if(c>best.cobertura)best={n,K,cobertura:c};}return best;}
// 07. T-CCAC-13/14/15: transición pura, frontera y estado suficiente.
// El consumidor garantiza F, combine y medir como funciones puras; commit durable externo.
function iniciar(A,B,e,identidad){A=Z(A);B=Z(B);if(B<A||typeof identidad!=='string'||!identidad)throw new RangeError('contrato inválido');return Object.freeze({A,B,s:A,k:0n,R:e,T:0n,E:0n,identidad});}
function paso(q,p){if(q.identidad!==p.identidad)throw new Error('identidad incompatible');if(q.s<q.A||q.s>q.B)throw new Error('frontera inválida');if(q.s===q.B)return {estado:'COMPLETO',q};let r=p.recursos(q),S=N(p.bytes(q)),Me=N(r.Me),d=capDinamica({...r,S});if(S>Me||!d)return {estado:'SUSPENDIDO',q};let n=min(d,q.B-q.s),c=p.costes(q,n),t=N(c.t),e=N(c.e),T=limite(r.Tmax),E=limite(r.Emax);if((T!==null&&q.T+t>T)||(E!==null&&q.E+e>E))return {estado:'SUSPENDIDO',q};let u=q.s+n,R=p.combine(q.R,p.F(q.s,u));let next=Object.freeze({...q,s:u,k:q.k+1n,R,T:q.T+t,E:q.E+e});if(N(p.bytes(next))>Me)return {estado:'SUSPENDIDO',q,motivo:'retencion posterior'};return {estado:u===q.B?'COMPLETO':'AVANCE',q:next};}
// 08. Admisión de rutas: cota conservadora de cantidad de primos, no estimación.
function admiteNumber(n){try{let x=Z(n);return x>=-9007199254740991n&&x<=9007199254740991n;}catch{return false;}}
function baseBytes(x){x=N(x);return x<2n?0n:8n*(1n+(x-1n)/2n);}
function baseCabe(x,m){return baseBytes(x)<=N(m);}
function plan(K,p){K=N(K);let d=retencionCabe(p.S,p.Me)?capDinamica(p):0n,n=min(K,d),cp=procesualConstante(p.Tmax,p.Emax,p.t,p.e);let requerido=K===0n?0n:n===0n?null:ceil(K,n);let ejecutable=requerido===null?0n:cp===null?requerido:min(cp,requerido);let cobertura=min(K,n*ejecutable);return {Cd:d,Ce:capEstatica(p.Me,p.be),Cp:cp,requerido,ejecutable,cobertura,pendiente:K-cobertura};}
const api=Object.freeze({SEGURIDAD,segmentos,cubre,plegar,capDinamica,capEstatica,retencionCabe,procesualConstante,acumulativa,acumulativaConstante,bitsResultado,cotaBitsResultado,cotaGarantizada,extension,optimizarConstante,iniciar,paso,admiteNumber,baseBytes,baseCabe,plan});if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TTAC_CCAC=api;
})(typeof self!=='undefined'?self:globalThis);
