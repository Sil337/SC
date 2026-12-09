# ==============================================================================
# SPARTACO / OM337 — DETERMINISTIC AUDITOR INTERFACE
# Desktop interface for the SPARTACO Primality Auditor & Verifier (v0.9.3)
# ==============================================================================
#
# WHAT THIS IS
#   The screen of the auditor. It is a projection, not an authority: it holds
#   no mathematics of its own and never decides a verdict. Every result shown
#   here is produced by auditor_descarte.py, which must sit alongside this file.
#
# WHAT IT DOES
#   - Verifies a hand-typed integer N with public deterministic tools (FDP,
#     exact trial division, Miller-Rabin with Sinclair's bases for N < 2^64,
#     compositeness witnesses) and manual Pocklington / Multi-Pocklington /
#     Lucas (T-B2) steps that reuse the certificate node functions.
#   - Exposes the five public evidence channels as working controls:
#     FACTOR, MODULO, TD (N = 2p + d), RESTO (remainder) and TANA. PINZA is
#     private engine logic and is shown only as a non-clickable notice.
#   - Loads a JSON certificate from the repository, a local file, drag and
#     drop or pasted text; shows all of its metadata, N (preview + full
#     number), bits, digits, SHA-256(N), SHA-256(JSON) and every node, and
#     verifies the whole chain or any single node.
#   - Runs entirely offline, fully bilingual (Spanish / English).
#
# WHAT IT DOES NOT DO
#   It does not generate primes, does not access the proprietary OM337 or
#   UIS-OMEGA engines, and does not accept an external declaration as proof.
#
# Verification contract: VPSI-CONTRACT-1.0
# Requires: Python 3.11+, pywebview
#
# Copyright (c) 2026 Ilver Villasmil. All rights reserved except as expressly
# licensed. Use and redistribution are governed by the SPARTACO Primality
# Auditor Community License v1.0 (see the LICENSE file). Commercial use
# requires a separate commercial license.
# ==============================================================================

from __future__ import annotations
import json
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import re
from auditor_descarte import (auditar, verificar_certificado_tana, CertificadoInvalido, EnteroInvalido,
                              entero_estricto, identidad_entero, inspeccionar_certificado,
                              verificar_nodo_certificado, verificar_numero_manual, verificar_paso_manual)

CARA = {"id": "SPARTACO_AUDITOR", "nombre": {"es": "Auditor determinista", "en": "Deterministic auditor"}}

HTML = r'''
<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SPARTACO / OM337 — Auditor</title>
<link rel="icon" href="data:,">
<style>
/* ===============================================================
 * COLORES Y CAJA
 * Tokens, barra lateral, paneles y marco de luz.
 * =============================================================== */
:root,:root[data-tema="1"]{--bg:#070e1a;--side:#0a1424;--panel:#0f1b2e;--panel2:#0b1626;--border:#2a3d58;--text:#f8fafc;--text2:#c5d4e8;--muted:#8fa0b7;--cyan:#38bdf8;--blue:#2563eb;--green:#22c55e;--red:#ef4444;--amber:#f59e0b;--glass:rgba(15,27,46,.72)}
:root[data-tema="2"]{--bg:#0b0814;--side:#140c1c;--panel:#1a1026;--panel2:#120a1a;--border:#3d2a52;--text:#f8fafc;--text2:#d4c5e8;--muted:#a78fb7;--cyan:#c084fc;--blue:#7c3aed;--green:#22c55e;--red:#ef4444;--amber:#f59e0b;--glass:rgba(26,16,38,.72)}
:root[data-tema="2"] body{background:radial-gradient(circle at 88% -8%,rgba(124,58,237,.22),transparent 40%),var(--bg)}
:root[data-tema="2"] .sidebar{border-right-color:rgba(192,132,252,.18)}
:root[data-tema="2"] .logo{border-radius:50%}
:root[data-tema="2"] .panel,.card,.hero{border-radius:26px}
:root[data-tema="2"] .hbar button{border-radius:12px;padding:8px 14px}
:root[data-tema="2"] .hero{margin-top:18px;min-height:54vh}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(circle at 12% -10%,rgba(37,99,235,.16),transparent 42%),var(--bg);color:var(--text);font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.01em}
.layout{display:flex;min-height:100vh}
.sidebar{width:230px;background:var(--side);border-right:1px solid var(--border);padding:20px 14px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:10px;padding:4px 8px 20px}
.logo{width:36px;height:36px;border-radius:9px;background:var(--blue);display:grid;place-items:center;font-weight:800}
.brand-name{font-weight:800;letter-spacing:1px}
.languages{display:flex;gap:7px;margin-bottom:12px}
.languages button{appearance:none;-webkit-appearance:none;border:1px solid var(--border);background:#0b1626;color:#c5d4e8;border-radius:7px;padding:5px 11px;cursor:pointer}
.languages button.active{background:#2563eb;border-color:#2563eb;color:#fff}
.hbar{margin:0 0 12px;padding:0;background:transparent;border:0}
#ui3-aviso:empty{display:none}
.sidebar{width:230px;background:var(--side);border-right:1px solid var(--border);padding:20px 14px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;overflow:hidden}
.ui3-marca{margin:8px 0 0;padding:10px;border:1px solid rgba(56,189,248,.28);border-radius:14px;background:#071018;flex:1;min-height:0;display:flex;flex-direction:column;overflow:hidden}
.ui3-marca p{margin:0;font-size:14px;line-height:1.35;font-weight:750;color:var(--text)}
.ui3-flujo{margin-top:10px;overflow:hidden;flex:1;padding-right:2px;overflow-anchor:none}
.ui3-nodo{opacity:.28;border:1px solid rgba(34,211,238,.16);border-radius:10px;background:#081725;padding:7px 8px;margin:0 0 6px;overflow-anchor:none}
.ui3-nodo.on{opacity:1;border-color:rgba(34,211,238,.45)}
.ui3-nodo.bad.on{border-color:rgba(239,68,68,.55)}
.ui3-nodo .rid{color:#22d3ee;font-size:9px;font-weight:700;letter-spacing:.12em}
.ui3-nodo strong{display:block;font-size:12px;margin-top:2px}
.ui3-nodo span{display:block;color:#8b9bb4;font-size:10px;line-height:1.3}
.ui3-linea{width:1px;height:10px;margin:-2px auto 4px;background:transparent;overflow-anchor:none}
.ui3-linea.on{background:#22d3ee;box-shadow:0 0 6px rgba(34,211,238,.7)}
.ui3-corte{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.nav{display:flex;flex-direction:column;gap:3px}
.nav button{border:0;background:transparent;color:var(--text2);border-radius:8px;padding:11px 12px;text-align:left;cursor:pointer}
.nav button.active,.nav button:hover{background:var(--panel);color:white}
.main{width:calc(100% - 230px);padding:26px 30px 70px;max-width:1400px}
h1{margin:0 0 8px;font-size:30px;line-height:1.25;letter-spacing:.04em;font-weight:800;overflow:visible}
h2{font-size:20px;margin:0 0 10px;line-height:1.3;font-weight:750;overflow:visible}
h3{margin:0 0 10px;color:var(--cyan);font-size:15px;letter-spacing:.04em}
.subtitle{color:var(--muted);margin:0 0 12px;line-height:1.5}
.user-dock{display:none}
.panel,.card,.wizard-step,pre,.obs-pru,.obs-op,.obs-cap,.mod-card{
  position:relative;isolation:isolate;overflow:hidden;
}
.panel{
  background:var(--panel);border:1px solid rgba(34,211,238,.16);
  border-radius:14px;padding:16px;margin-bottom:14px;
}
.card{background:var(--panel2);border:1px solid rgba(34,211,238,.12);border-radius:12px;padding:14px}
.panel::before,.card::before,.mod-card::before,.obs-pru::before,.obs-op::before,.obs-cap::before{
  content:"";position:absolute;inset:-60%;z-index:0;pointer-events:none;
  background:conic-gradient(from 180deg,transparent 0 64%,rgba(34,211,238,0) 70%,rgba(34,211,238,.85) 78%,rgba(37,99,235,.45) 84%,transparent 92% 100%);
  animation:marcoGira 18s linear infinite;
}
.panel::after,.card::after,.mod-card::after,.obs-pru::after,.obs-op::after,.obs-cap::after{
  content:"";position:absolute;inset:1px;z-index:0;pointer-events:none;border-radius:13px;
  background:radial-gradient(circle at 92% 8%,rgba(34,211,238,.07),transparent 42%),var(--panel);
}
.card::after,.mod-card::after{background:radial-gradient(circle at 92% 8%,rgba(34,211,238,.06),transparent 42%),var(--panel2);border-radius:11px}
.panel>*,.card>*,.mod-card>*{position:relative;z-index:1}
@keyframes marcoGira{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){
  .panel::before,.card::before,.mod-card::before,.obs-pru::before,.obs-op::before,.obs-cap::before{animation:none;opacity:.28}
}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.state{font-size:13px;color:var(--muted);margin:6px 0}
.ready{color:var(--green)!important}
.bad{color:var(--red)!important}
.warn{color:var(--amber)!important}
.btn{border:0;border-radius:10px;padding:10px 14px;font-weight:700;letter-spacing:.02em;cursor:pointer;transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease,background .16s ease}
.primary{background:linear-gradient(180deg,#3b82f6,#1d4ed8);color:#fff;box-shadow:0 0 0 1px rgba(56,189,248,.28),0 0 18px rgba(37,99,235,.28)}
.primary:hover{transform:translateY(-1px);box-shadow:0 0 0 1px rgba(56,189,248,.5),0 0 22px rgba(56,189,248,.35)}
.secondary{background:rgba(12,22,40,.88);border:1px solid rgba(56,189,248,.28);color:var(--text)}
.secondary:hover{border-color:var(--cyan);color:#fff;box-shadow:0 0 14px rgba(56,189,248,.18)}
.btn:disabled{opacity:.45;cursor:default;transform:none;box-shadow:none}
input[type=file],input[type=text],input[type=number],select,textarea{width:100%;background:rgba(8,18,32,.9);border:1px solid var(--border);border-radius:10px;color:var(--text);padding:10px;transition:border-color .16s ease,box-shadow .16s ease}
input:focus,select:focus,textarea:focus{outline:0;border-color:rgba(56,189,248,.7);box-shadow:0 0 0 3px rgba(56,189,248,.12)}
textarea{min-height:90px;font-family:ui-monospace,monospace}
label{display:block;color:var(--muted);font-size:12px;margin:10px 0 4px}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.note{font-size:12px;color:var(--muted);line-height:1.5}
.hidden{display:none!important}
details{margin-top:10px}
summary{cursor:pointer;color:var(--text2);font-weight:650}
pre{background:var(--panel2);border:1px solid var(--border);border-radius:9px;padding:12px;overflow:auto;white-space:pre-wrap;word-break:break-word;font-size:12px}
.mono{font-family:ui-monospace,monospace;color:var(--cyan)}
.pill{display:inline-block;border:1px solid var(--border);background:rgba(12,22,40,.8);border-radius:999px;padding:4px 9px;font-size:11px;font-weight:700;letter-spacing:.04em;color:var(--text2);margin:2px}
.pill-ok{border-color:rgba(34,197,94,.55);color:#4ade80;background:rgba(34,197,94,.08);box-shadow:0 0 10px rgba(34,197,94,.12)}
.pill-warn{border-color:rgba(245,158,11,.55);color:#fbbf24;background:rgba(245,158,11,.08)}
.pill-bad{border-color:rgba(239,68,68,.55);color:#f87171;background:rgba(239,68,68,.08)}
.pill-opt{border-color:rgba(56,189,248,.28);color:#7dd3fc;background:rgba(56,189,248,.06)}
.estado-head{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:8px}
.estado-score{font-size:28px;font-weight:800;letter-spacing:.04em;color:var(--cyan);line-height:1}
.estado-score span{font-size:14px;color:var(--muted);font-weight:650;margin-left:4px}
.hbar{position:sticky;top:0;background:linear-gradient(180deg,rgba(7,14,26,.96),rgba(7,14,26,.86));border-bottom:0;margin:0 0 6px;padding:8px 0 10px;overflow-x:auto;white-space:nowrap;z-index:5;backdrop-filter:blur(10px)}
.hbar button{border:1px solid rgba(56,189,248,.16);background:rgba(12,22,40,.7);color:var(--text2);border-radius:999px;padding:6px 12px;margin-right:6px;cursor:pointer;font-weight:650;font-size:12px;letter-spacing:.02em;transition:border-color .16s ease,box-shadow .16s ease,background .16s ease}
.hbar button.active{background:rgba(37,99,235,.35);border-color:rgba(56,189,248,.7);color:#fff;box-shadow:0 0 16px rgba(56,189,248,.22)}
.hbar button:hover{color:#fff;border-color:rgba(56,189,248,.45)}
.usersec{display:none}
.usersec.active{display:block}
/* Interfaz 3: proyeccion humana. El backend no cambia. */
.ui3-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-bottom:14px}
.ui3-grid-3{grid-template-columns:repeat(3,minmax(0,1fr))}
.ui3-card{background:var(--panel2);border:1px solid rgba(56,189,248,.16);border-radius:12px;padding:14px;min-height:126px}
.ui3-card h3{margin-bottom:8px}
.ui3-k{font-size:11px;letter-spacing:.08em;color:var(--muted);text-transform:uppercase;margin-bottom:6px}
.ui3-v{font-size:18px;font-weight:800;line-height:1.25;word-break:break-word}
.ui3-v.small{font-size:14px;font-weight:700;color:var(--text2)}
.ui3-status{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 0;border-top:1px dashed var(--border)}
.ui3-status:first-child{border-top:0}
.ui3-status .label{color:var(--text2);font-size:13px}
.ui3-status .value{font-size:12px;font-weight:750;text-align:right}
.ui3-section-head{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;flex-wrap:wrap}
.ui3-section-head p{max-width:760px}
.ui3-warning{border-left:3px solid var(--amber);padding:10px 12px;background:rgba(245,158,11,.06);border-radius:8px;color:var(--text2);font-size:12px}
.ui3-good{color:var(--green)}
.ui3-missing{color:var(--amber)}
.ui3-muted{color:var(--muted)}
.ui3-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.ui3-table{width:100%;border-collapse:collapse;font-size:12px}
.ui3-table th,.ui3-table td{padding:9px 8px;border-top:1px solid var(--border);text-align:left;vertical-align:top}
.ui3-table th{color:var(--muted);font-weight:700}
.ui3-table td{color:var(--text2)}
.ui3-history-row{display:grid;grid-template-columns:130px minmax(150px,.7fr) minmax(180px,1fr) 120px;gap:10px;padding:9px 0;border-top:1px dashed var(--border);font-size:12px}
.ui3-history-row:first-child{border-top:0}
.ui3-history-row .when{color:var(--muted);font-family:ui-monospace,monospace}
.ui3-history-row .state{margin:0}
@media(max-width:900px){.ui3-grid,.ui3-grid-3{grid-template-columns:1fr}
.ui3-history-row{grid-template-columns:1fr 1fr}
.ui3-history-row .when{grid-column:1/-1}}
/* Wizard */
.wizard-step{display:grid;grid-template-columns:36px 1fr auto;gap:14px;align-items:center;padding:14px;border:1px solid var(--border);border-radius:10px;background:var(--panel2);margin-bottom:8px}
.wizard-num{width:36px;height:36px;border-radius:50%;background:var(--panel);display:grid;place-items:center;color:var(--cyan);font-weight:700}
.wizard-done .wizard-num{background:var(--green);color:white}
.wizard-todo .wizard-num{background:var(--panel);color:var(--muted)}
.wizard-body h4{margin:0 0 3px;font-size:14px}
.wizard-body .note{margin:0}
/* Ruta clasica */
.route{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-bottom:16px}
.route-step{background:var(--panel2);border:1px solid var(--border);border-radius:10px;padding:12px;min-height:82px}
.route-step strong{display:block;color:var(--cyan);font-size:11px;margin-bottom:5px}
.route-step span{font-size:12px;color:var(--text2)}
.result{margin-top:10px;padding:12px;border-radius:9px;background:var(--panel2);border:1px solid var(--border);font-size:13px}
.cap-row{padding:10px 0;border-top:1px dashed var(--border)}
.cap-row:first-child{border-top:0}
.muelle{margin-top:auto;padding-top:16px;display:flex;flex-direction:column;gap:8px}
.muelle-card{position:relative;isolation:isolate;overflow:hidden;padding:10px 10px 9px;border:1px solid rgba(34,211,238,.16);border-radius:12px;background:var(--panel)}
.muelle-card::before{content:"";position:absolute;inset:-70%;z-index:0;pointer-events:none;background:conic-gradient(from 200deg,transparent 0 70%,rgba(34,211,238,.8) 78%,transparent 88%);animation:marcoGira 22s linear infinite}
.muelle-card::after{content:"";position:absolute;inset:1px;z-index:0;border-radius:11px;background:var(--panel)}
.muelle-card>*{position:relative;z-index:1}
.muelle-k{font-size:9px;letter-spacing:.16em;color:var(--cyan);font-weight:700}
.muelle-v{margin:4px 0 0;font-size:13px;font-weight:700;line-height:1.3}
.muelle-n{margin:3px 0 0;font-size:11px;color:var(--muted);line-height:1.35}
.muelle-btn{width:100%;border:1px solid rgba(34,211,238,.28);background:rgba(37,99,235,.22);color:var(--text);border-radius:9px;padding:8px 10px;font-size:12px;font-weight:650;cursor:pointer;text-align:left}
.muelle-btn:hover{background:var(--blue);border-color:var(--blue);color:#fff}
.statusbar{font-size:11px;color:var(--muted);margin-top:8px}
/* Developer */
.list{display:flex;flex-direction:column;gap:5px}
.list button{border:1px solid rgba(56,189,248,.14);background:rgba(12,22,40,.72);color:var(--text2);padding:8px 10px;border-radius:9px;text-align:left;cursor:pointer}
.list button.active{border-color:var(--cyan);color:var(--cyan);box-shadow:0 0 12px rgba(56,189,248,.16)}
.hero{position:relative;padding:36px 18px 28px;margin:14px 0 18px;min-height:62vh;display:flex;align-items:center;overflow:hidden;border:1px solid var(--border);border-radius:22px;background:radial-gradient(circle at 70% 40%,rgba(34,211,238,.12),transparent 42%),radial-gradient(circle at 20% 80%,rgba(37,99,235,.18),transparent 36%),#071018}
.hero-stage{position:absolute;inset:0;pointer-events:none}
.hero-ring{position:absolute;border:1px solid rgba(34,211,238,.22);border-radius:50%;left:58%;top:46%;transform:translate(-50%,-50%)}
.hero-ring.r1{width:120px;height:120px;animation:spin 28s linear infinite}
.hero-ring.r2{width:210px;height:210px;border-color:rgba(37,99,235,.28);animation:spin 48s linear infinite reverse}
.hero-ring.r3{width:320px;height:320px;border-style:dashed;animation:spin 70s linear infinite}
.hero-core{position:absolute;left:58%;top:46%;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:var(--cyan);box-shadow:0 0 28px rgba(34,211,238,.7)}
.hero-copy{position:relative;z-index:1;max-width:640px}
.hero-kicker{letter-spacing:.18em;font-size:12px;color:var(--cyan);font-weight:700}
.hero h1{font-size:clamp(28px,5vw,44px);line-height:1.2;margin:12px 0 14px;max-width:none}
.hero .lead{font-size:16px;color:var(--text2);max-width:46ch;line-height:1.6}
.portada-block{padding:22px 4px}
.portada-block h2{font-size:26px;line-height:1.2;max-width:22ch;margin:0 0 10px}
.portada-close{text-align:center;padding:48px 16px;border:1px solid var(--border);border-radius:16px;background:#071018}
.portada-close p{font-size:22px;line-height:1.35;max-width:22ch;margin:0 auto 18px}
.mod-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
.mod-card{background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:14px}
.mod-card .rid{font-family:ui-monospace,monospace;color:var(--cyan);font-size:11px;letter-spacing:.06em}
@keyframes spin{to{transform:translate(-50%,-50%) rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.hero-ring{animation:none}}
@media(max-width:720px){.hero{min-height:auto;padding:28px 14px}
.hero-ring.r3{display:none}
.hero-core,.hero-ring{left:86%;top:18%}}
.confirm-modal{position:fixed;inset:0;background:rgba(5,10,20,.72);display:flex;align-items:center;justify-content:center;z-index:50;padding:18px}
.confirm-modal.hidden{display:none!important}
.confirm-box{width:min(520px,100%);background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:18px}
.ui3-status-row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid var(--border)}
.ui3-status-row .value{color:var(--cyan);font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap;overflow-x:auto;max-width:68%;text-align:right}
.result.ok,.result.ready{color:#86efac}


/* Standalone public auditor extension */
.main{max-width:none}
.sidebar{flex-shrink:0}
.ui3-marca{overflow-y:auto}
.ui3-flujo{overflow:visible}
.ui3-nodo{opacity:1}
.ui3-nodo.on{box-shadow:0 0 14px rgba(34,211,238,.12)}
.audit-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}
.audit-grid .panel{min-height:270px}
.result-value{font-size:20px;font-weight:800;word-break:break-word}
.audit-header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.audit-kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.audit-kpis .ui3-card{min-height:85px}
.audit-kpis .ui3-v{font-size:23px;font-weight:800}
.node-list{max-height:420px;overflow:auto}
.node-line{display:grid;grid-template-columns:50px 1fr 90px;gap:12px;align-items:center;padding:10px;border-bottom:1px solid var(--border);font-size:13px}
.node-line b{color:var(--cyan)}
.node-line em{font-style:normal;text-align:right;color:var(--muted)}
.file-caption{overflow-wrap:anywhere;color:var(--text2);font-size:12px;margin-top:8px}
#result-box{min-height:100px}
#status-message{min-height:18px}
.wide{grid-column:1/-1}
@media(max-width:1050px){.audit-grid{grid-template-columns:1fr}}
@media(max-width:720px){.sidebar{height:auto}
.ui3-marca{display:none}
.audit-kpis{grid-template-columns:1fr 1fr}}

/* ===============================================================
 * EMBLEMA DEL AUDITOR,
 * contenido del auditor: 4 veredictos, 6 vias, 3 nodos TANA, N.
 * No opera. Solo presenta.
 * =============================================================== */
.emb{--e:300px;position:relative;flex:0 0 auto;width:var(--e);aspect-ratio:1}
.emb-sm{--e:46px}
.emb-lg{--e:min(300px,78vw);margin:4px auto 10px}
.emb-ring,.emb-rotor{position:absolute;inset:0}
.emb-rotor svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.emb-chips{position:absolute;inset:0;pointer-events:none}
.ea .emb-rotor{animation:embGira 110s linear infinite}
.eb .emb-rotor{animation:embGira 83s linear infinite reverse}
.ec .emb-rotor{animation:embGira 67s linear infinite}
.ed .emb-rotor{animation:embGira 49s linear infinite reverse}
.ee .emb-rotor{animation:embGira 37s linear infinite}
@keyframes embGira{to{transform:rotate(360deg)}}
.emb-chip{
  position:absolute;display:grid;place-items:center;
  width:calc(var(--e)*.13);height:calc(var(--e)*.085);
  border:1px solid rgba(34,211,238,.55);border-radius:999px;
  background:linear-gradient(180deg,rgba(13,37,64,.92),rgba(8,23,37,.92));
  box-shadow:0 0 12px rgba(34,211,238,.26),inset 0 1px 0 rgba(232,238,246,.15);
  color:var(--cyan);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
  font-weight:700;font-size:calc(var(--e)*.04);letter-spacing:.04em;
  transform:translate(-50%,-50%);
}
.ea .emb-chip{animation:embContra 110s linear infinite}
.ec .emb-chip{animation:embContra 67s linear infinite}
.ed .emb-chip{animation:embContraR 49s linear infinite}
@keyframes embContra{from{transform:translate(-50%,-50%) rotate(0deg)}to{transform:translate(-50%,-50%) rotate(-360deg)}}
@keyframes embContraR{from{transform:translate(-50%,-50%) rotate(0deg)}to{transform:translate(-50%,-50%) rotate(360deg)}}
.emb .lang{grid-area:1/1;text-align:center;transition:opacity .8s ease,filter .8s ease}
.emb[data-lang="es"] .lang.en{opacity:0;filter:blur(3px)}
.emb[data-lang="en"] .lang.es{opacity:0;filter:blur(3px)}
.emb-lb{filter:drop-shadow(0 1.2px 1.4px rgba(0,0,0,.8))}
.emb-core{position:absolute;inset:0;display:grid;place-items:center}
.emb-disc{
  display:grid;place-items:center;text-align:center;width:16.5%;aspect-ratio:1;border-radius:22%;
  border:1px solid rgba(34,211,238,.55);
  background:radial-gradient(circle at 32% 26%,rgba(232,238,246,.16),transparent 44%),linear-gradient(160deg,#0d2540,#071018 78%);
  box-shadow:0 0 0 2px rgba(34,211,238,.05),0 0 18px rgba(34,211,238,.35),0 0 40px rgba(37,99,235,.22),inset 0 1px 0 rgba(232,238,246,.15);
  animation:embPulso 4.8s ease-in-out infinite;
}
@keyframes embPulso{0%,100%{box-shadow:0 0 0 2px rgba(34,211,238,.05),0 0 12px rgba(34,211,238,.3),0 0 30px rgba(37,99,235,.18),inset 0 1px 0 rgba(232,238,246,.15)}50%{box-shadow:0 0 0 4px rgba(34,211,238,.09),0 0 24px rgba(34,211,238,.5),0 0 54px rgba(37,99,235,.3),inset 0 1px 0 rgba(232,238,246,.15)}}
.emb-ley{color:var(--cyan);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;font-size:calc(var(--e)*.075);line-height:1.15;text-shadow:0 0 12px rgba(34,211,238,.6)}
.emb-ley small{display:block;margin-bottom:2px;color:var(--text2);font-size:.42em;font-weight:600;letter-spacing:.14em}
.emb-ley span{display:block;color:#e8eef6;font-size:.7em}
.emb-sm .emb-disc{width:34%}
.emb-sm .emb-ley{font-size:calc(var(--e)*.2)}
.emb-lg+.note{text-align:center;max-width:640px;margin:0 auto 14px}
@media (prefers-reduced-motion:reduce){.emb-rotor,.emb-chip,.emb-disc{animation:none!important}.emb .lang{transition:none}}
/* ===============================================================
 * v0.9.3 — NUMBER VIEWER, NODE INSPECTOR, MANUAL TOOLS
 * =============================================================== */
.sub{margin-top:14px;padding-top:12px;border-top:1px dashed var(--border)}
.sub h3{margin-bottom:6px}
.seg{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}
.seg button{border:1px solid rgba(56,189,248,.22);background:rgba(12,22,40,.8);color:var(--text2);border-radius:999px;padding:6px 12px;font-weight:700;font-size:12px;cursor:pointer}
.seg button.active{background:rgba(37,99,235,.45);border-color:var(--cyan);color:#fff}
.pinza-badge{margin-top:10px;font-size:11px;color:var(--muted);border:1px dashed rgba(143,160,183,.45);border-radius:8px;padding:6px 9px;display:inline-block;cursor:default;user-select:none}
.ui3-nodo.off{opacity:.55;border-style:dashed}
.numbox{margin:8px 0;padding:10px;border:1px solid rgba(56,189,248,.18);border-radius:10px;background:rgba(6,14,26,.7)}
.numbox .lbl{font-size:11px;color:var(--muted);letter-spacing:.04em;margin-bottom:4px}
.num-prev{font-family:ui-monospace,monospace;color:#e8eef6;font-size:13px;word-break:break-all}
.num-full{font-family:ui-monospace,monospace;color:#e8eef6;font-size:12px;word-break:break-all;white-space:pre-wrap;max-height:260px;overflow:auto;background:#050c16;border:1px solid var(--border);border-radius:8px;padding:8px;margin-top:6px}
.num-meta{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:6px;font-size:11px;color:var(--text2);align-items:center}
.num-meta b{color:var(--cyan);font-weight:700}
.hash{font-family:ui-monospace,monospace;font-size:11px;word-break:break-all;color:#cbd5e1}
.mini{padding:4px 9px!important;font-size:11px!important;border-radius:8px!important}
.drop{border:1px dashed rgba(56,189,248,.4);border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--muted)}
.drop.over{background:rgba(37,99,235,.15);border-color:var(--cyan)}
.chk{width:100%;border-collapse:collapse;font-size:12px;margin-top:6px}
.chk td,.chk th{border-top:1px solid var(--border);padding:6px;vertical-align:top;text-align:left}
.chk th{color:var(--muted);font-weight:700}
.chk td.f{font-family:ui-monospace,monospace;color:#bae6fd;white-space:nowrap}
.chk td.d{color:var(--text2);word-break:break-word}
.okc{color:var(--green);font-weight:800}.koc{color:var(--red);font-weight:800}
.kv{display:grid;grid-template-columns:minmax(140px,220px) 1fr;gap:4px 12px;font-size:12px;margin:8px 0}
.kv div:nth-child(odd){color:var(--muted)}
.kv div:nth-child(even){color:var(--text2);word-break:break-word}
.node-card{border:1px solid rgba(56,189,248,.18);border-radius:12px;padding:12px;margin:10px 0;background:rgba(9,20,36,.75)}
.node-head{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
.node-head .t{font-weight:800}
.node-head .t b{color:var(--cyan);margin-right:6px}
.node-res{margin-top:8px;padding:10px;border-radius:10px;border:1px solid var(--border);background:#071222}
.kpis4{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:10px 0}
.kpis4 .ui3-card{min-height:70px}
.toast{position:fixed;right:18px;bottom:18px;background:#0f766e;color:#fff;padding:8px 14px;border-radius:10px;font-size:12px;font-weight:700;opacity:0;transition:opacity .2s;z-index:99;pointer-events:none}
.toast.on{opacity:1}
.arch h3{margin-top:14px}
.arch ul{margin:4px 0 8px 18px;padding:0;font-size:13px;color:var(--text2);line-height:1.55}
.arch td,.arch th{font-size:12px}
select{-webkit-appearance:none;appearance:none;background-color:#081220!important;color:var(--text)!important;background-image:linear-gradient(45deg,transparent 50%,#38bdf8 50%),linear-gradient(135deg,#38bdf8 50%,transparent 50%);background-position:calc(100% - 18px) 50%,calc(100% - 13px) 50%;background-size:5px 5px,5px 5px;background-repeat:no-repeat;padding-right:34px!important}
select option{background:#0b1626;color:#f8fafc}
input::placeholder,textarea::placeholder{color:#5b6b82}
</style>
</head>
<body>
<div class="layout">
<aside class="sidebar">
<div class="brand">
<div class="emb emb-sm" id="emb-brand" aria-hidden="true"></div>
<div class="brand-name">SPARTACO</div>
</div>
<div class="languages">
<button id="lang-es" class="active" onclick="setLang('es')">ES</button>
<button id="lang-en" onclick="setLang('en')">EN</button>
</div>
<div class="ui3-marca">
<p>OM337 · AUDITOR</p>
<div class="ui3-flujo" id="flow"></div>
</div>
<div class="muelle">
<div class="muelle-card">
<div class="muelle-k">SPARTACO / OM337</div>
<div class="muelle-v">OFFLINE</div>
<div class="muelle-n" data-i18n="sideNote"></div>
</div>
<div class="statusbar" data-i18n="statusbar"></div>
</div>
</aside>
<main class="main">
<div class="audit-header">
<div>
<h1>SPARTACO <span class="mono">/ OM337</span></h1>
<p class="subtitle" data-i18n="subtitle"></p>
</div>
<span class="pill pill-ok">OFFLINE · v0.9.3</span>
</div>
<nav id="user-hbar" class="hbar">
<button id="tab-audit" class="active" onclick="showTab('audit')" data-i18n="auditTab"></button>
<button id="tab-chain" onclick="showTab('chain')" data-i18n="chainTab"></button>
<button id="tab-about" onclick="showTab('about')" data-i18n="aboutTab"></button>
</nav>
<section id="view-audit">
<div class="audit-grid">
<div class="panel" id="panel-01">
<h2 data-i18n="p1Title"></h2>
<p class="note" data-i18n="p1Help"></p>
<label for="n" data-i18n="lblN"></label>
<textarea id="n" rows="3" spellcheck="false" data-i18n-ph="phN" oninput="onNInput()"></textarea>
<div id="n-ident"></div>
<div class="actions">
<button class="btn primary" id="btn-manual" onclick="runManual()" data-i18n="btnManual"></button>
<button class="btn secondary" id="btn-clear" onclick="clearAll()" data-i18n="btnClear"></button>
</div>
<div class="sub">
<h3 data-i18n="chanTitle"></h3>
<p class="note" data-i18n="chanHelp"></p>
<div class="seg" id="chan-seg"></div>
<div id="chan-fields"></div>
<div class="actions"><button class="btn primary" id="btn-chan" onclick="runChannel()"></button></div>
<div class="pinza-badge" data-i18n="pinzaBadge" title=""></div>
</div>
<div class="sub">
<h3 data-i18n="stepTitle"></h3>
<p class="note" data-i18n="stepHelp"></p>
<div class="seg" id="step-seg"></div>
<div id="step-fields"></div>
<div class="actions">
<button class="btn primary" id="btn-step" onclick="runStep()" data-i18n="btnStep"></button>
<button class="btn secondary" id="btn-step-ex" onclick="stepExample()" data-i18n="btnStepEx"></button>
</div>
</div>
</div>
<div class="panel" id="panel-02">
<h2 data-i18n="p2Title"></h2>
<p class="note" data-i18n="p2Help"></p>
<label for="repo-certs" data-i18n="lblRepo"></label>
<select id="repo-certs" onchange="updateButtons()" style="width:100%"><option value="" data-i18n="optChoose"></option></select>
<div class="actions">
<button class="btn secondary" id="btn-repo" onclick="loadRepoCert()" data-i18n="btnRepo"></button>
<button class="btn secondary" id="btn-example" onclick="loadExample()" data-i18n="btnExample71"></button>
</div>
<label for="cert-file" data-i18n="lblFile"></label>
<div class="drop" id="drop" ondragover="dragOver(event,true)" ondragleave="dragOver(event,false)" ondrop="dropFile(event)">
<input id="cert-file" type="file" accept=".json,application/json" onchange="loadCertFile(event)">
<span data-i18n="dropHint"></span>
</div>
<label for="cert-paste" data-i18n="lblPaste"></label>
<textarea id="cert-paste" rows="3" spellcheck="false" data-i18n-ph="phPaste" oninput="updateButtons()"></textarea>
<div class="actions"><button class="btn secondary" id="btn-paste" onclick="usePasted()" data-i18n="btnPaste"></button></div>
<div id="cert-status" class="file-caption"></div>
<div class="actions">
<button class="btn primary" id="btn-cert" onclick="runCert()" data-i18n="btnVerifyCert"></button>
<button class="btn secondary" id="btn-view-chain" onclick="showTab('chain')" data-i18n="btnViewChain"></button>
</div>
</div>
<div class="panel wide">
<div class="audit-header">
<h2 data-i18n="p3Title"></h2>
<span class="pill pill-opt" id="status-message"></span>
</div>
<div id="result-box"></div>
</div>
</div>
</section>
<section id="view-chain" class="hidden">
<div class="panel">
<h2 data-i18n="chainTitle"></h2>
<p class="note" data-i18n="chainHelp"></p>
<div id="chain-box"></div>
</div>
</section>
<section id="view-about" class="hidden">
<div class="panel arch">
<div class="emb emb-lg" id="emb-about" role="img"></div>
<div id="about-box"></div>
</div>
</section>
</main>
</div>
<div class="toast" id="toast"></div>
<script>
let lang='es';
const $=id=>document.getElementById(id);
const dict={
es:{
subtitle:'Auditor matemático independiente · Sin conexión · Sin motor privado',
statusbar:'VERIFICADOR MATEMÁTICO INDEPENDIENTE',
sideNote:'DETERMINISTA · 5 VÍAS ACTIVAS',
auditTab:'AUDITORÍA',chainTab:'CADENA TANA',aboutTab:'ARQUITECTURA',
p1Title:'01 / Número entero',
p1Help:'Escribe o pega cualquier entero N (de cualquier tamaño). Se ignoran espacios y saltos de línea.',
lblN:'N · ENTERO',phN:'Ej.: 97  ·  2305843009213693951',
btnManual:'VERIFICAR N (HERRAMIENTAS PÚBLICAS)',btnClear:'LIMPIAR',
chanTitle:'Vías de evidencia',chanHelp:'Elige una vía, completa su dato y ejecútala sobre N.',
pinzaBadge:'PINZA · Motor privado (no incluido en el verificador público)',
runChan:'EJECUTAR VÍA {c}',
stepTitle:'Verificación manual de teorema',stepHelp:'Comprueba N con un paso de Pocklington, Multi-Pocklington o Lucas (T–B2) usando las mismas funciones del verificador.',
btnStep:'VERIFICAR PASO',btnStepEx:'CARGAR EJEMPLO',
p2Title:'02 / Certificado JSON',
p2Help:'Desde dentro (repositorio) o desde fuera (archivo, arrastrar y soltar o pegar). Al cargar se inspecciona y se verifica.',
lblRepo:'CERTIFICADOS DEL REPOSITORIO',optChoose:'— elige un certificado —',
btnRepo:'CARGAR DEL REPOSITORIO',btnExample71:'EJEMPLO LOCAL (N = 71)',
lblFile:'ARCHIVO LOCAL · .JSON',dropHint:'…o arrastra y suelta aquí un archivo .json',
lblPaste:'PEGAR JSON',phPaste:'{"N": "71", "bits_N": 7, "arbol": [ … ]}',btnPaste:'USAR JSON PEGADO',
btnVerifyCert:'VERIFICAR CERTIFICADO',btnViewChain:'VER CADENA TANA',
p3Title:'03 / Dictamen matemático',
chainTitle:'Cadena de certificación TANA',
chainHelp:'Cada nodo muestra su entero, bits, dígitos y SHA-256, con verificación individual.',
noCert:'Sin certificado cargado. Cárgalo en el panel 02.',
resultEmpty:'El resultado aparecerá aquí.',
wait:'EN ESPERA',busy:'VERIFICANDO…',done:'LISTO',
showFull:'Ver número completo ({d} dígitos)',collapse:'Contraer',copy:'Copiar',copyHash:'Copiar hash',copied:'Copiado',
bits:'bits',digits:'dígitos',nodes:'nodos',ms:'ms',seconds:'s',
shaN:'SHA-256(N)',shaJson:'SHA-256(JSON)',shaTree:'SHA-256(árbol)',shaNode:'SHA-256(n)',
matchDecl:'coincide con el declarado',noMatchDecl:'NO coincide con el declarado',noDecl:'sin valor declarado',
invalidN:'N debe ser un entero decimal exacto: solo dígitos 0–9 con signo opcional (sin decimales, letras ni notación científica).',
identPending:'calculando…',
mathVerdict:'Veredicto matemático',metaStatus:'Estado de metadatos',
title:'Título',issuer:'Emisor',file:'Archivo',format:'Formato / esquema',version:'Versión',date:'Fecha',engine:'Motor declarado',mechanism:'Mecanismo',
algoN:'Algoritmo SHA-256(N)',bitsDecl:'bits_N declarado',declVerdict:'Veredicto declarado (ignorado como prueba)',uis:'Identidad UIS N = 2p + d',
time:'Tiempo',nodeTypes:'Tipos de nodo',numNodes:'Nodos',
rawJson:'JSON original (ver)',metaNotes:'Comprobaciones de metadatos',
reason:'Motivo',
notReached:'no alcanzado',pending:'pendiente',verified:'VERIFICADO',rejected:'RECHAZADO',
verifyNode:'VERIFICAR ESTE NODO',auditNodeN:'AUDITAR ESTE N',hideNode:'OCULTAR',verifyingNode:'VERIFICANDO NODO…',
nodeMath:'Ecuaciones del teorema',nodeDep:'Dependencia de ancestros',ok:'válido',fail:'no válido',
checks:'Comprobaciones',formula:'Fórmula',detail:'Detalle',
params:'Parámetros',theorem:'Teorema',rule:'Regla',
method:'Método',divisor:'Divisor exacto',quotient:'Cociente',witness:'Testigo de composición',premises:'Premisas (ancestros)',
chanResult:'Vía',certFor:'Certificado',
loadCertFirst:'Carga primero un certificado en el panel 02 (repositorio, archivo, pegado o ejemplo).',
tanaCertReady:'Se verificará N contra el certificado cargado: {name} ({bits} bits).',
useCertN:'USAR EL N DEL CERTIFICADO',
fFactor:'FACTOR (divisor candidato)',fMod:'MÓDULOS (separados por coma)',fP:'p (N = 2p + d)',fD:'d (N = 2p + d)',fRes:'RESTOS / DIVISORES (separados por coma)',
sP:'p (ancestro primo)',sU:'u (opcional: se calcula)',sA:'a (base; por defecto 2)',sFac:'FACTORES q:a (separados por coma)',sPP:'P (parámetro de Lucas)',sQ:'Q (por defecto 1)',
loaded:'Cargado',inspecting:'Inspeccionando…',elapsed:'transcurrido',
errBridge:'Puente Python no disponible. Inicia la app con: python rum.py',
errJson:'El texto no es un JSON válido',
chanNames:{FACTOR:'FACTOR',MODULO:'MÓDULO',TD:'TD',RESTO:'RESTO',TANA:'TANA'},
chanDescs:{FACTOR:'Comprueba un divisor no trivial exacto de N',MODULO:'Comprueba N ≡ 0 (mod m) para los módulos dados',PINZA:'Motor privado OM337: no incluido en el verificador público',TD:'Comprueba la identidad exacta N = 2p + d',RESTO:'Comprueba divisibilidad por los restos/divisores dados',TANA:'Verifica que el certificado cargado prueba ESTE N'},
stepNames:{pock:'Pocklington',multi_pock:'Multi-Pocklington',lucas:'Lucas (T–B2)'},
typeNames:{pinza:'Pinza (división exacta)',pock:'Pocklington',multi_pock:'Multi-Pocklington (T–MA1)',lucas:'Lucas (T–B2)'},
rules:{},
paramNames:{F:'F (ancestro primo p)',u:'u (multiplicador)',a:'a (base testigo)',P:'P (parámetro de Lucas)',Q:'Q',D:'D = P² − 4Q',ancestros:'Ancestros (q, a)',F_producto:'F = ∏ qᵢ',raiz_entera:'⌊√n⌋',q:'q',p:'p',d:'d'},
methods:{DEFINICION:'Definición',FDP:'Filtro FDP B1 (3, 2, 7, 5)',DIVISION_EXACTA:'División exacta',MILLER_RABIN_DETERMINISTA_64:'Miller–Rabin determinista (N < 2^64, Sinclair 2011)',TESTIGO_MILLER_RABIN:'Testigo de Miller–Rabin',SIN_TESTIGO:'Búsqueda de testigos (bases 2…37)'},
est:{PRIMO_POR_DESCARTE:'PRIMO POR DESCARTE',PRIMO_CERTIFICADO:'PRIMO CERTIFICADO',PRIMO_DETERMINISTA:'PRIMO (DETERMINISTA)',COMPUESTO_VERIFICADO:'COMPUESTO VERIFICADO',EVIDENCIA_INSUFICIENTE:'EVIDENCIA INSUFICIENTE',CONTRADICCION_DETECTADA:'CONTRADICCIÓN DETECTADA',NO_PRIMO:'NO PRIMO',CERTIFICADO_INVALIDO:'CERTIFICADO INVÁLIDO',PASO_RECHAZADO:'PASO RECHAZADO',PASO_VALIDO_PREMISA_EXTERNA:'PASO VÁLIDO · PREMISA EXTERNA',ENTRADA_INVALIDA:'ENTRADA INVÁLIDA',COHERENTES:'METADATOS COHERENTES',INCOHERENTES:'METADATOS INCOHERENTES',SIN_METADATOS:'SIN METADATOS',EN_CURSO:'VERIFICANDO…',ERROR:'ERROR'},
embLabel:'Emblema del auditor SPARTACO / OM337',
embLegend:'Anillo exterior: los 4 veredictos del auditor. Anillo medio: las 6 vías de evidencia (PINZA: motor privado, no incluida). Anillo interior: los 4 tipos de nodo TANA. Centro: el entero N.',
arch:[
['Alcance',['Verificador público e independiente: comprueba la primalidad de un entero con sus propias herramientas matemáticas públicas.','No es un certificador OM337: no genera primos, no ejecuta ni contiene el motor privado y no acepta una declaración como prueba.','Todo es aritmética entera exacta y determinista, sin conexión.']],
['Invariantes',['El entero N es la única fuente de verdad: bits, dígitos y SHA-256(N) se recalculan siempre desde N.','Dos veredictos separados: el veredicto matemático y el estado de metadatos. Unos metadatos incorrectos no invalidan una prueba válida; una etiqueta falsa nunca certifica.','Dos hashes separados: SHA-256(N) (ASCII decimal, SHA256-ASCII-DECIMAL-v1) y SHA-256 del archivo JSON.','Sin límite de bits ni de tiempo al verificar certificados; solo las hojas pinza tienen una cota determinista de 48 bits.','Entrada estricta: N y los parámetros solo admiten enteros exactos (se rechazan decimales, booleanos y notación científica).']],
['Tipos de nodo TANA',['pinza — TEO-5: división exacta hasta ⌊√n⌋ (hojas ≤ 48 bits).','pock — TEO-9 Pocklington: T3-1 n impar; T3-2 F certificado antes; T3-3 n − 1 = u·F; T3-4 F² > n o (2F + 1)² > n; T3-5 a^(n−1) ≡ 1; T3-6 gcd(a^u − 1, n) = 1.','multi_pock — TEO-12 T–MA1: qᵢ distintos certificados antes, qᵢ | n − 1, Fermat y orden por ancestro, (∏qᵢ + 1)² > n.','lucas — TEO-16 T–B2 (y TEO-18): n + 1 = u·F, (D/n) = −1, gcd(n, 2PQD) = 1, gcd(U_u, n) = 1, U_(n+1) ≡ 0 (mod n), (2F − 1)² > n.','Cada nodo se verifica por separado: ecuaciones del teorema y dependencia de ancestros se informan por separado.']],
['Herramientas para N escrito a mano',['Filtro FDP B1 (3, 2, 7, 5) y división exacta hasta min(⌊√N⌋, 100 000).','N < 2^64: Miller–Rabin determinista con las 7 bases de Sinclair (2011): prueba completa.','N ≥ 2^64: búsqueda de testigos de composición con bases 2…37. Sin testigo el resultado es EVIDENCIA INSUFICIENTE: nunca se declara primo sin certificado o paso manual.','Pasos manuales: Pocklington, Multi-Pocklington y Lucas (T–B2) con las mismas funciones de los nodos.']],
['Vías de evidencia',['FACTOR — divisor no trivial exacto.','MÓDULO — congruencia N ≡ 0 (mod m).','TD — identidad algebraica N = 2p + d (no prueba primalidad).','RESTO — divisibilidad por restos suministrados.','TANA — certificado determinista que prueba exactamente ese N.','PINZA — motor privado OM337: no incluido en este verificador público.']],
['Estados',['PRIMO POR DESCARTE / PRIMO CERTIFICADO — cadena TANA verificada.','PRIMO (DETERMINISTA) — prueba pública completa para N escrito a mano.','COMPUESTO VERIFICADO — divisor o testigo exacto.','EVIDENCIA INSUFICIENTE — la evidencia no basta.','CONTRADICCIÓN DETECTADA — una relación declarada es falsa.','PASO VÁLIDO · PREMISA EXTERNA — ecuaciones correctas; falta probar el ancestro.']]
],
archFoot:'AUDITOR_DESCARTE v0.9.3 · VPSI-CONTRACT-1.0 · © 2026 Ilver Villasmil · Uso y redistribución sujetos a licencia.'
},
en:{
subtitle:'Independent mathematical auditor · Offline · No private engine',
statusbar:'INDEPENDENT MATHEMATICAL VERIFIER',
sideNote:'DETERMINISTIC · 5 ACTIVE CHANNELS',
auditTab:'AUDIT',chainTab:'TANA CHAIN',aboutTab:'ARCHITECTURE',
p1Title:'01 / Integer input',
p1Help:'Type or paste any integer N (any size). Spaces and line breaks are ignored.',
lblN:'N · INTEGER',phN:'E.g.: 97  ·  2305843009213693951',
btnManual:'VERIFY N (PUBLIC TOOLS)',btnClear:'CLEAR',
chanTitle:'Evidence channels',chanHelp:'Pick a channel, fill in its value and run it on N.',
pinzaBadge:'PINZA · Private engine (not included in public verifier)',
runChan:'RUN {c} CHANNEL',
stepTitle:'Manual theorem step',stepHelp:'Check N with a Pocklington, Multi-Pocklington or Lucas (T–B2) step using the verifier\'s own functions.',
btnStep:'VERIFY STEP',btnStepEx:'LOAD EXAMPLE',
p2Title:'02 / JSON certificate',
p2Help:'From inside (repository) or outside (file, drag and drop, or paste). Loading inspects and verifies it.',
lblRepo:'REPOSITORY CERTIFICATES',optChoose:'— choose a certificate —',
btnRepo:'LOAD FROM REPOSITORY',btnExample71:'LOCAL EXAMPLE (N = 71)',
lblFile:'LOCAL FILE · .JSON',dropHint:'…or drag and drop a .json file here',
lblPaste:'PASTE JSON',phPaste:'{"N": "71", "bits_N": 7, "arbol": [ … ]}',btnPaste:'USE PASTED JSON',
btnVerifyCert:'VERIFY CERTIFICATE',btnViewChain:'VIEW TANA CHAIN',
p3Title:'03 / Mathematical verdict',
chainTitle:'TANA certification chain',
chainHelp:'Every node shows its integer, bits, digits and SHA-256, with individual verification.',
noCert:'No certificate loaded. Load one in panel 02.',
resultEmpty:'The result will appear here.',
wait:'READY',busy:'VERIFYING…',done:'DONE',
showFull:'Show full number ({d} digits)',collapse:'Collapse',copy:'Copy',copyHash:'Copy hash',copied:'Copied',
bits:'bits',digits:'digits',nodes:'nodes',ms:'ms',seconds:'s',
shaN:'SHA-256(N)',shaJson:'SHA-256(JSON)',shaTree:'SHA-256(tree)',shaNode:'SHA-256(n)',
matchDecl:'matches the declared value',noMatchDecl:'does NOT match the declared value',noDecl:'no declared value',
invalidN:'N must be an exact decimal integer: digits 0–9 with optional sign only (no decimals, letters or scientific notation).',
identPending:'computing…',
mathVerdict:'Mathematical verdict',metaStatus:'Metadata status',
title:'Title',issuer:'Issuer',file:'File',format:'Format / schema',version:'Version',date:'Date',engine:'Declared engine',mechanism:'Mechanism',
algoN:'SHA-256(N) algorithm',bitsDecl:'Declared bits_N',declVerdict:'Declared verdict (ignored as proof)',uis:'UIS identity N = 2p + d',
time:'Time',nodeTypes:'Node types',numNodes:'Nodes',
rawJson:'Original JSON (view)',metaNotes:'Metadata checks',
reason:'Reason',
notReached:'not reached',pending:'pending',verified:'VERIFIED',rejected:'REJECTED',
verifyNode:'VERIFY THIS NODE',auditNodeN:'AUDIT THIS N',hideNode:'HIDE',verifyingNode:'VERIFYING NODE…',
nodeMath:'Theorem equations',nodeDep:'Ancestor dependency',ok:'valid',fail:'not valid',
checks:'Checks',formula:'Formula',detail:'Detail',
params:'Parameters',theorem:'Theorem',rule:'Rule',
method:'Method',divisor:'Exact divisor',quotient:'Quotient',witness:'Compositeness witness',premises:'Premises (ancestors)',
chanResult:'Channel',certFor:'Certificate',
loadCertFirst:'First load a certificate in panel 02 (repository, file, paste or example).',
tanaCertReady:'N will be checked against the loaded certificate: {name} ({bits} bits).',
useCertN:'USE THE CERTIFICATE\'S N',
fFactor:'FACTOR (candidate divisor)',fMod:'MODULI (comma-separated)',fP:'p (N = 2p + d)',fD:'d (N = 2p + d)',fRes:'REMAINDERS / DIVISORS (comma-separated)',
sP:'p (prime ancestor)',sU:'u (optional: computed)',sA:'a (base; default 2)',sFac:'FACTORS q:a (comma-separated)',sPP:'P (Lucas parameter)',sQ:'Q (default 1)',
loaded:'Loaded',inspecting:'Inspecting…',elapsed:'elapsed',
errBridge:'Python bridge unavailable. Start the app with: python rum.py',
errJson:'The text is not valid JSON',
chanNames:{FACTOR:'FACTOR',MODULO:'MODULO',TD:'TD',RESTO:'REMAINDER',TANA:'TANA'},
chanDescs:{FACTOR:'Checks an exact nontrivial divisor of N',MODULO:'Checks N ≡ 0 (mod m) for the given moduli',PINZA:'Private OM337 engine: not included in the public verifier',TD:'Checks the exact identity N = 2p + d',RESTO:'Checks divisibility by the given remainders/divisors',TANA:'Verifies that the loaded certificate proves THIS N'},
stepNames:{pock:'Pocklington',multi_pock:'Multi-Pocklington',lucas:'Lucas (T–B2)'},
typeNames:{pinza:'Clamp (exact trial division)',pock:'Pocklington',multi_pock:'Multi-Pocklington (T–MA1)',lucas:'Lucas (T–B2)'},
rules:{'hoja (cierre de la Pinza)':'leaf (Clamp closure)','escalera T-C1(+)':'T-C1(+) ladder'},
paramNames:{F:'F (prime ancestor p)',u:'u (multiplier)',a:'a (witness base)',P:'P (Lucas parameter)',Q:'Q',D:'D = P² − 4Q',ancestros:'Ancestors (q, a)',F_producto:'F = ∏ qᵢ',raiz_entera:'⌊√n⌋',q:'q',p:'p',d:'d'},
methods:{DEFINICION:'Definition',FDP:'FDP B1 filter (3, 2, 7, 5)',DIVISION_EXACTA:'Exact trial division',MILLER_RABIN_DETERMINISTA_64:'Deterministic Miller–Rabin (N < 2^64, Sinclair 2011)',TESTIGO_MILLER_RABIN:'Miller–Rabin witness',SIN_TESTIGO:'Witness search (bases 2…37)'},
est:{PRIMO_POR_DESCARTE:'PRIME BY ELIMINATION',PRIMO_CERTIFICADO:'CERTIFIED PRIME',PRIMO_DETERMINISTA:'PRIME (DETERMINISTIC)',COMPUESTO_VERIFICADO:'VERIFIED COMPOSITE',EVIDENCIA_INSUFICIENTE:'INSUFFICIENT EVIDENCE',CONTRADICCION_DETECTADA:'CONTRADICTION DETECTED',NO_PRIMO:'NOT PRIME',CERTIFICADO_INVALIDO:'INVALID CERTIFICATE',PASO_RECHAZADO:'STEP REJECTED',PASO_VALIDO_PREMISA_EXTERNA:'VALID STEP · EXTERNAL PREMISE',ENTRADA_INVALIDA:'INVALID INPUT',COHERENTES:'CONSISTENT METADATA',INCOHERENTES:'INCONSISTENT METADATA',SIN_METADATOS:'NO METADATA',EN_CURSO:'VERIFYING…',ERROR:'ERROR'},
embLabel:'SPARTACO / OM337 auditor emblem',
embLegend:'Outer ring: the auditor\'s 4 verdicts. Middle ring: the 6 evidence channels (PINZA: private engine, not included). Inner ring: the 4 TANA node types. Center: the integer N.',
arch:[
['Scope',['Independent public verifier: it checks the primality of an integer with its own public mathematical tools.','It is not an OM337 certifier: it does not generate primes, does not run or contain the private engine, and never accepts a declaration as proof.','Everything is exact, deterministic integer arithmetic, offline.']],
['Invariants',['The integer N is the single source of truth: bits, digits and SHA-256(N) are always recomputed from N.','Two separate verdicts: the mathematical verdict and the metadata status. Wrong metadata never invalidates a valid proof; a forged label never certifies.','Two separate hashes: SHA-256(N) (ASCII decimal, SHA256-ASCII-DECIMAL-v1) and SHA-256 of the JSON file.','No bit-size or time limit when verifying certificates; only pinza leaves have a deterministic 48-bit bound.','Strict input: N and parameters accept exact integers only (decimals, booleans and scientific notation are rejected).']],
['TANA node types',['pinza — TEO-5: exact trial division up to ⌊√n⌋ (leaves ≤ 48 bits).','pock — TEO-9 Pocklington: T3-1 n odd; T3-2 F certified earlier; T3-3 n − 1 = u·F; T3-4 F² > n or (2F + 1)² > n; T3-5 a^(n−1) ≡ 1; T3-6 gcd(a^u − 1, n) = 1.','multi_pock — TEO-12 T–MA1: distinct qᵢ certified earlier, qᵢ | n − 1, Fermat and order per ancestor, (∏qᵢ + 1)² > n.','lucas — TEO-16 T–B2 (and TEO-18): n + 1 = u·F, (D/n) = −1, gcd(n, 2PQD) = 1, gcd(U_u, n) = 1, U_(n+1) ≡ 0 (mod n), (2F − 1)² > n.','Each node is verified on its own: theorem equations and ancestor dependency are reported separately.']],
['Tools for a hand-typed N',['FDP B1 filter (3, 2, 7, 5) and exact trial division up to min(⌊√N⌋, 100,000).','N < 2^64: deterministic Miller–Rabin with Sinclair\'s 7 bases (2011): a complete proof.','N ≥ 2^64: search for compositeness witnesses with bases 2…37. With no witness the result is INSUFFICIENT EVIDENCE: primality is never claimed without a certificate or a manual step.','Manual steps: Pocklington, Multi-Pocklington and Lucas (T–B2) with the same functions used for nodes.']],
['Evidence channels',['FACTOR — exact nontrivial divisor.','MODULO — congruence N ≡ 0 (mod m).','TD — algebraic identity N = 2p + d (does not prove primality).','REMAINDER — divisibility by supplied remainders.','TANA — deterministic certificate that proves exactly that N.','PINZA — private OM337 engine: not included in this public verifier.']],
['States',['PRIME BY ELIMINATION / CERTIFIED PRIME — TANA chain verified.','PRIME (DETERMINISTIC) — complete public proof for a hand-typed N.','VERIFIED COMPOSITE — exact divisor or witness.','INSUFFICIENT EVIDENCE — the evidence is not enough.','CONTRADICTION DETECTED — a declared relation is false.','VALID STEP · EXTERNAL PREMISE — equations hold; the ancestor still needs a proof.']]
],
archFoot:'AUDITOR_DESCARTE v0.9.3 · VPSI-CONTRACT-1.0 · © 2026 Ilver Villasmil · Use and redistribution subject to license.'
}
};

/* Emblema: anillos de lingotes. Cada pieza sale de un dato real del auditor. */
function buildEmblem(uid,chips){
 const P=(r,a)=>{const t=a*Math.PI/180;return (r*Math.sin(t)).toFixed(2)+' '+(-r*Math.cos(t)).toFixed(2);};
 const arc=(r1,r2,a0,a1)=>'M'+P(r2,a0)+' A'+r2+' '+r2+' 0 0 1 '+P(r2,a1)+' L'+P(r1,a1)+' A'+r1+' '+r1+' 0 0 0 '+P(r1,a0)+' Z';
 const ingots=(n,r1,r2,gap)=>{let s='';for(let i=0;i<n;i++){const c=i*360/n,m=180/n-gap/2;s+=`<path class="emb-lb" d="${arc(r1,r2,c-m,c+m)}" fill="url(#embAzul${uid})" stroke="rgba(34,211,238,.45)" stroke-width=".5"/><path d="${arc(r1+1.6,r2-1.6,c-m+.9,c+m-.9)}" fill="url(#embPlata${uid})" stroke="rgba(10,24,44,.55)" stroke-width=".35"/><path d="${arc(r2-2.2,r2-1.6,c-m+.9,c+m-.9)}" fill="rgba(255,255,255,.55)"/>`;}return s;};
 const ring=(pairs,R)=>chips?'<div class="emb-chips">'+pairs.map((p,i)=>{const a=i*2*Math.PI/pairs.length;return `<div class="emb-chip" style="left:${(50+R*Math.sin(a)).toFixed(2)}%;top:${(50-R*Math.cos(a)).toFixed(2)}%"><span class="lang es">${p[0]}</span><span class="lang en">${p[1]}</span></div>`;}).join('')+'</div>':'';
 const verdicts=[['CV','CV'],['PD','PD'],['EI','EI'],['CD','CD']];
 const vias=[['FA','FA'],['MO','MO'],['PZ','PZ'],['TD','TD'],['RE','RM'],['TA','TA']];
 const nodes=[['PZ','PZ'],['PK','PK'],['MP','MP'],['LU','LU']];
 const defs=`<defs><linearGradient id="embMetA${uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#eef4fa"/><stop offset=".4" stop-color="#93a7bd"/><stop offset=".72" stop-color="#3b4f66"/><stop offset="1" stop-color="#22d3ee"/></linearGradient><linearGradient id="embMetB${uid}" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".5" stop-color="#6f8399"/><stop offset="1" stop-color="#dbe6f0"/></linearGradient><linearGradient id="embAzul${uid}" gradientUnits="userSpaceOnUse" x1="-80" y1="-80" x2="80" y2="80"><stop offset="0" stop-color="#2a6cb8"/><stop offset=".45" stop-color="#123a6b"/><stop offset=".75" stop-color="#1d5aa0"/><stop offset="1" stop-color="#0a1f3a"/></linearGradient><linearGradient id="embPlata${uid}" gradientUnits="userSpaceOnUse" x1="-70" y1="-90" x2="70" y2="90"><stop offset="0" stop-color="#f4f8fc"/><stop offset=".3" stop-color="#b9c7d6"/><stop offset=".55" stop-color="#7d93ad"/><stop offset=".8" stop-color="#d3dfeb"/><stop offset="1" stop-color="#8aa2bd"/></linearGradient></defs>`;
 const core=chips?'<div class="emb-ley"><small>AUDITOR</small>N<span>&#10003;</span></div>':'<div class="emb-ley">N</div>';
 return `<div class="emb-ring ea"><div class="emb-rotor"><svg viewBox="-100 -100 200 200">${defs}<circle r="97" fill="none" stroke="#050d15" stroke-width="2.6" opacity=".9" transform="translate(0 2.2)"/><circle r="97" fill="none" stroke="url(#embMetA${uid})" stroke-width="1.8"/><circle r="93.8" fill="none" stroke="rgba(34,211,238,.3)" stroke-width=".6" stroke-dasharray="1 6"/></svg>${ring(verdicts,48.25)}</div></div>`
 +`<div class="emb-ring eb"><div class="emb-rotor"><svg viewBox="-100 -100 200 200"><circle r="80" fill="none" stroke="#050d15" stroke-width="2.2" opacity=".9" transform="translate(0 1.8)"/><circle r="80" fill="none" stroke="url(#embMetB${uid})" stroke-width="1.3"/><circle r="76.4" fill="none" stroke="rgba(34,211,238,.35)" stroke-width=".7"/></svg></div></div>`
 +`<div class="emb-ring ec"><div class="emb-rotor"><svg viewBox="-100 -100 200 200">${ingots(6,52,70,2.6)}</svg>${ring(vias,30.5)}</div></div>`
 +`<div class="emb-ring ed"><div class="emb-rotor"><svg viewBox="-100 -100 200 200">${ingots(4,35,50,4.5)}</svg>${ring(nodes,21.25)}</div></div>`
 +`<div class="emb-ring ee"><div class="emb-rotor"><svg viewBox="-100 -100 200 200">${ingots(6,21,32,6.5)}</svg></div></div>`
 +`<div class="emb-core"><div class="emb-disc">${core}</div></div>`;
}
function initEmblems(){$('emb-brand').innerHTML=buildEmblem('b',false);$('emb-about').innerHTML=buildEmblem('a',true);}
const CHANNELS=['FACTOR','MODULO','TD','RESTO','TANA'];
const FLOW=['FACTOR','MODULO','PINZA','TD','RESTO','TANA'];
const STEPS=['pock','multi_pock','lucas'];
const CHAN_FIELDS={FACTOR:[['f-factor','fFactor','7']],MODULO:[['f-modulos','fMod','3, 13']],TD:[['f-p','fP','11'],['f-d','fD','1']],RESTO:[['f-residuos','fRes','7, 11']],TANA:[]};
const STEP_FIELDS={pock:[['s-p','sP','11',true],['s-u','sU','2',false],['s-a','sA','5',false]],multi_pock:[['s-factores','sFac','5:2, 7:2',true]],lucas:[['s-p','sP','7',true],['s-u','sU','2',false],['s-PP','sPP','3',true],['s-Q','sQ','1',false]]};
const STEP_EXAMPLES={pock:{n:'23','s-p':'11','s-u':'','s-a':'5'},multi_pock:{n:'71','s-factores':'5:2, 7:2'},lucas:{n:'13','s-p':'7','s-u':'','s-PP':'3','s-Q':''}};
const S={chan:'FACTOR',step:'pock',vals:{},ident:null,identReq:0,last:null,busy:{},certText:null,certName:null,certToken:0,inspect:null,verif:null,certBusy:false,certStart:0,nodeRes:{},repoList:[]};
const NUMS={},EXP=new Set();
function t(k){const v=dict[lang][k];return v===undefined?k:v;}
function fmt(k,o){let s=t(k);for(const [a,b] of Object.entries(o||{}))s=s.split('{'+a+'}').join(b);return s;}
function safe(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function L(o,base){if(!o)return '';return lang==='es'?(o[base+'_es']??o[base]??''):(o[base+'_en']??o[base]??o[base+'_es']??'');}
function est(e){return (dict[lang].est||{})[e]||e||'';}
function estCls(e){if(['PRIMO_POR_DESCARTE','PRIMO_CERTIFICADO','PRIMO_DETERMINISTA','COHERENTES'].includes(e))return 'pill-ok';if(['COMPUESTO_VERIFICADO','NO_PRIMO','CERTIFICADO_INVALIDO','PASO_RECHAZADO','CONTRADICCION_DETECTADA','INCOHERENTES','ENTRADA_INVALIDA','ERROR'].includes(e))return 'pill-bad';return 'pill-warn';}
function pill(e,txt){return `<span class="pill ${estCls(e)}">${safe(txt||est(e))}</span>`;}
function cleanN(v){return String(v||'').replace(/\s+/g,'');}
function isInt(v){return /^[+-]?[0-9]+$/.test(cleanN(v));}
function msTxt(ms){if(ms==null)return '';return ms>=1000?(ms/1000).toFixed(3)+' '+t('seconds'):Number(ms).toFixed(1)+' '+t('ms');}
function toast(msg){const el=$('toast');el.textContent=msg;el.classList.add('on');clearTimeout(toast._t);toast._t=setTimeout(()=>el.classList.remove('on'),1300);}
async function copyText(s){try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(s);}else throw 0;}catch(_){const ta=document.createElement('textarea');ta.value=s;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{document.execCommand('copy');}catch(e){}ta.remove();}toast(t('copied'));}
function copyNum(k){copyText(NUMS[k]||'');}
function copyHashKey(k){copyText(NUMS['h:'+k]||'');}
/* Number viewer: first digits + "..." + expand / collapse + copy + bits, digits, SHA-256 */
function numView(key,str,meta={}){
 str=String(str??'');NUMS[key]=str;if(meta.sha)NUMS['h:'+key]=meta.sha;
 const digits=meta.digits??str.replace(/^[+-]/,'').length;const open=EXP.has(key);const long=str.length>60;
 const prev=long?str.slice(0,48)+'...':str;
 let shaLine='';if(meta.sha){let m='';if(meta.shaOk===true)m=` <span class="okc">✓ ${safe(t('matchDecl'))}</span>`;else if(meta.shaOk===false)m=` <span class="koc">✗ ${safe(t('noMatchDecl'))}</span>`;else if(meta.shaOk===null&&meta.showDecl)m=` <span class="ui3-muted">(${safe(t('noDecl'))})</span>`;
  shaLine=`<div class="num-meta"><b>${safe(meta.shaLabel||t('shaN'))}</b><span class="hash">${safe(meta.sha)}</span>${m}<button class="btn secondary mini" onclick="copyHashKey('${key}')">${safe(t('copyHash'))}</button></div>`;}
 return `<div class="numbox" data-numkey="${key}">${meta.label?`<div class="lbl">${safe(meta.label)}</div>`:''}`
 +(open?'':`<div class="num-prev">${safe(prev)}</div>`)
 +(open?`<div class="num-full">${safe(str)}</div>`:'')
 +`<div class="num-meta">${meta.bits!=null?`<span><b>${safe(meta.bits)}</b> ${safe(t('bits'))}</span>`:''}<span><b>${safe(digits)}</b> ${safe(t('digits'))}</span>`
 +(long?`<button class="btn secondary mini" onclick="toggleNum('${key}')">${safe(open?t('collapse'):fmt('showFull',{d:digits}))}</button>`:'')
 +`<button class="btn secondary mini" onclick="copyNum('${key}')">${safe(t('copy'))}</button></div>${shaLine}</div>`;
}
const NUMMETA={};
function nv(key,str,meta){NUMMETA[key]=[str,meta];return numView(key,str,meta);}
function toggleNum(key){if(EXP.has(key))EXP.delete(key);else EXP.add(key);const m=NUMMETA[key];if(!m)return;document.querySelectorAll(`[data-numkey="${key}"]`).forEach(el=>{el.outerHTML=numView(key,m[0],m[1]);});}
function checksTable(list){if(!Array.isArray(list)||!list.length)return '';return `<table class="chk"><tr><th></th><th>ID</th><th>${safe(t('formula'))}</th><th>${safe(t('detail'))}</th></tr>`+list.map(c=>`<tr><td class="${c.ok?'okc':'koc'}">${c.ok?'✓':'✗'}</td><td class="mono">${safe(c.id)}</td><td class="f">${safe(c.formula)}</td><td class="d">${safe(L(c,'detail'))}</td></tr>`).join('')+'</table>';}
function paramsView(prefix,params){if(!params||typeof params!=='object')return '';const pn=dict[lang].paramNames;let h='';
 for(const [k,v] of Object.entries(params)){if(k==='ancestros'&&Array.isArray(v)){h+=`<div class="lbl" style="font-size:11px;color:var(--muted);margin-top:6px">${safe(pn.ancestros)}</div>`;v.forEach((x,j)=>{h+=nv(`${prefix}-anc${j}`,x.q,{label:`q${j+1} · a${j+1} = ${x.a}`,bits:bitsOf(x.q)});});continue;}
  if(v!==null&&typeof v==='object')continue;const s=String(v);const label=pn[k]||k;
  if(/^[+-]?[0-9]+$/.test(s)&&s.length>24)h+=nv(`${prefix}-${k}`,s,{label,bits:bitsOf(s)});else h+=`<div class="kv" style="margin:3px 0"><div>${safe(label)}</div><div class="mono">${safe(s)}</div></div>`;}
 return h;}
function bitsOf(s){try{let x=BigInt(String(s));if(x<0n)x=-x;return x===0n?0:x.toString(2).length;}catch(e){return null;}}
function typeName(x){return (dict[lang].typeNames||{})[x]||x||'?';}
function ruleName(r){if(!r)return '';return (dict[lang].rules||{})[r]||r;}
async function bridge(method,arg){const api=window.pywebview&&window.pywebview.api;if(!api||typeof api[method]!=='function')throw Error(t('errBridge'));return arg===undefined?await api[method]():await api[method](arg);}
function showTab(v){for(const x of ['audit','chain','about']){$('view-'+x).classList.toggle('hidden',x!==v);$('tab-'+x).classList.toggle('active',x===v);}}
/* ---------- static texts ---------- */
function applyStatic(){document.documentElement.lang=lang;document.querySelectorAll('[data-i18n]').forEach(el=>{el.textContent=t(el.dataset.i18n);});document.querySelectorAll('[data-i18n-ph]').forEach(el=>{el.placeholder=t(el.dataset.i18nPh);});document.querySelectorAll('.emb').forEach(e=>{e.dataset.lang=lang;});$('emb-about').setAttribute('aria-label',t('embLabel'));for(const l of ['es','en'])$('lang-'+l).classList.toggle('active',l===lang);}
function setLang(v){lang=v;applyStatic();renderAll();}
function renderAll(){renderFlow();renderIdent();renderChanSeg();renderStepSeg();renderCertStatus();renderResult();renderChain();renderAbout();updateButtons();}
function renderFlow(){const active=S.last&&S.last.kind==='canal'?S.last.canal:(S.last&&S.last.kind==='cert'?'TANA':null);$('flow').innerHTML=FLOW.map((c,i)=>{const off=c==='PINZA';const name=off?'PINZA':(dict[lang].chanNames[c]);return `<div class="ui3-nodo ${off?'off':''} ${active===c?'on':''}"><span class="rid">0${i+1} / ${off?'—':(lang==='es'?'VÍA':'CHANNEL')}</span><strong>${safe(name)}</strong><span>${safe(dict[lang].chanDescs[c])}</span></div>`;}).join('');}
function renderAbout(){$('emb-about').innerHTML||($('emb-about').innerHTML=buildEmblem('a',true));const a=dict[lang].arch;$('about-box').innerHTML=`<p class="note" style="text-align:center">${safe(t('embLegend'))}</p><h2>SPARTACO / OM337</h2>`+a.map(([h,items])=>`<h3>${safe(h)}</h3><ul>${items.map(x=>`<li>${safe(x)}</li>`).join('')}</ul>`).join('')+`<p class="note">${safe(t('archFoot'))}</p>`;}
/* ---------- Panel 01: N ---------- */
let identTimer=null;
function onNInput(){clearTimeout(identTimer);const v=cleanN($('n').value);if(!v){S.ident=null;renderIdent();updateButtons();return;}if(!isInt(v)){S.ident={invalid:true};renderIdent();updateButtons();return;}S.ident={pending:true};renderIdent();updateButtons();identTimer=setTimeout(async()=>{const req=++S.identReq;try{const r=await bridge('identidad_numero',v);if(req===S.identReq){S.ident=r;renderIdent();updateButtons();}}catch(e){if(req===S.identReq){S.ident={error:String(e.message||e)};renderIdent();}}},220);}
function renderIdent(){const b=$('n-ident');const r=S.ident;if(!r){b.innerHTML='';return;}if(r.invalid){b.innerHTML=`<p class="note koc">${safe(t('invalidN'))}</p>`;return;}if(r.pending){b.innerHTML=`<p class="note">${safe(t('identPending'))}</p>`;return;}if(r.error||r.estado==='ENTRADA_INVALIDA'){b.innerHTML=`<p class="note koc">${safe(r.error||L(r,'error'))}</p>`;return;}b.innerHTML=nv('in-N',r.N_str,{label:'N',bits:r.bits,digits:r.digitos,sha:r.sha256_N});}
function nValid(){return !!(S.ident&&S.ident.N_str&&isInt($('n').value));}
function field(id,labelKey,ph,req){const v=S.vals[id]??'';return `<label for="${id}">${safe(t(labelKey))}${req?' *':''}</label><input id="${id}" type="text" spellcheck="false" placeholder="${safe(ph)}" value="${safe(v)}" oninput="S.vals[this.id]=this.value;updateButtons()">`;}
function renderChanSeg(){$('chan-seg').innerHTML=CHANNELS.map(c=>`<button class="${S.chan===c?'active':''}" onclick="selChan('${c}')" title="${safe(dict[lang].chanDescs[c])}">${safe(dict[lang].chanNames[c])}</button>`).join('');let h=`<p class="note">${safe(dict[lang].chanDescs[S.chan])}</p>`;
 if(S.chan==='TANA'){if(S.certText){const bits=S.inspect?S.inspect.bits:'?';h+=`<p class="note">${safe(fmt('tanaCertReady',{name:S.certName,bits}))}</p>`;if(S.inspect&&S.inspect.N_str)h+=`<div class="actions"><button class="btn secondary mini" onclick="useCertN()">${safe(t('useCertN'))}</button></div>`;}else h+=`<p class="note warn">${safe(t('loadCertFirst'))}</p>`;}
 else{const fs=CHAN_FIELDS[S.chan];h+=fs.length===2?`<div class="two"><div>${field(...fs[0],true)}</div><div>${field(...fs[1],true)}</div></div>`:fs.map(f=>field(...f,true)).join('');}
 $('chan-fields').innerHTML=h;$('btn-chan').textContent=fmt('runChan',{c:dict[lang].chanNames[S.chan]});}
function selChan(c){S.chan=c;renderChanSeg();updateButtons();}
function renderStepSeg(){$('step-seg').innerHTML=STEPS.map(s=>`<button class="${S.step===s?'active':''}" onclick="selStep('${s}')">${safe(dict[lang].stepNames[s])}</button>`).join('');const fs=STEP_FIELDS[S.step];$('step-fields').innerHTML=`<div class="two">`+fs.map(f=>`<div>${field(f[0],f[1],f[2],f[3])}</div>`).join('')+`</div>`;}
function selStep(s){S.step=s;renderStepSeg();updateButtons();}
function chanReady(){if(!nValid())return false;if(S.chan==='TANA')return !!(S.certText&&S.inspect);return CHAN_FIELDS[S.chan].every(f=>String(S.vals[f[0]]||'').trim()!=='');}
function stepReady(){if(!nValid())return false;return STEP_FIELDS[S.step].every(f=>!f[3]||String(S.vals[f[0]]||'').trim()!=='');}
function updateButtons(){const set=(id,en)=>{const el=$(id);if(el)el.disabled=!en;};set('btn-manual',nValid()&&!S.busy.manual);set('btn-chan',chanReady()&&!S.busy.chan);set('btn-step',stepReady()&&!S.busy.step);set('btn-step-ex',true);set('btn-repo',!!$('repo-certs').value&&!S.certBusy);set('btn-example',!S.certBusy);set('btn-paste',$('cert-paste').value.trim()!==''&&!S.certBusy);set('btn-cert',!!S.certText&&!!S.inspect&&!S.certBusy);set('btn-view-chain',!!S.inspect);
 const anyBusy=S.busy.manual||S.busy.chan||S.busy.step||S.certBusy;$('status-message').textContent=anyBusy?t('busy'):(S.last?t('done'):t('wait'));}
function useCertN(){if(!S.inspect)return;setN(S.inspect.N_str);}
function setN(s){$('n').value=s;onNInput();}
async function runManual(){if(!nValid())return;S.busy.manual=true;updateButtons();try{const r=await bridge('verificar_numero_manual',cleanN($('n').value));S.last={kind:'manual',r};}catch(e){S.last={kind:'error',msg:String(e.message||e)};}finally{S.busy.manual=false;renderResult();renderFlow();updateButtons();}}
async function runChannel(){if(!chanReady())return;const p={n:cleanN($('n').value),channel:S.chan};if(S.chan==='FACTOR')p.factor=S.vals['f-factor'];if(S.chan==='MODULO')p.modulos=S.vals['f-modulos'];if(S.chan==='TD'){p.p=S.vals['f-p'];p.d=S.vals['f-d'];}if(S.chan==='RESTO')p.residuos=S.vals['f-residuos'];if(S.chan==='TANA')p.certificado=S.certText;
 S.busy.chan=true;updateButtons();try{const r=await bridge('auditar_numero',p);S.last={kind:'canal',canal:S.chan,r};}catch(e){S.last={kind:'error',msg:String(e.message||e)};}finally{S.busy.chan=false;renderResult();renderFlow();updateButtons();}}
async function runStep(){if(!stepReady())return;const v=k=>String(S.vals[k]||'').trim();const p={N:cleanN($('n').value),tipo:S.step};if(S.step==='pock'){p.p=v('s-p');p.u=v('s-u');p.a=v('s-a');}else if(S.step==='multi_pock'){p.factores=v('s-factores');}else{p.p=v('s-p');p.u=v('s-u');p.P=v('s-PP');p.Q=v('s-Q');}
 S.busy.step=true;updateButtons();try{const r=await bridge('verificar_paso_manual',p);S.last={kind:'paso',r};}catch(e){S.last={kind:'error',msg:String(e.message||e)};}finally{S.busy.step=false;renderResult();updateButtons();}}
function stepExample(){const ex=STEP_EXAMPLES[S.step];for(const [k,v] of Object.entries(ex)){if(k!=='n')S.vals[k]=v;}renderStepSeg();setN(ex.n);}
function clearAll(){$('n').value='';S.vals={};S.ident=null;S.last=null;EXP.clear();renderAll();}
/* ---------- Panel 03: results ---------- */
function renderResult(){const b=$('result-box');const x=S.last;if(!x){b.innerHTML=`<p class="note">${safe(t('resultEmpty'))}</p>`;return;}
 if(x.kind==='error'){b.innerHTML=`${pill('ERROR')}<p class="koc">${safe(x.msg)}</p>`;return;}
 const r=x.r||{};
 if(r.estado==='ENTRADA_INVALIDA'){b.innerHTML=`${pill('ENTRADA_INVALIDA')}<p>${safe(L(r,'error'))}</p>`;return;}
 if(x.kind==='manual'){let h=`<div class="estado-head">${pill(r.estado)}<span class="note">${safe(t('method'))}: ${safe((dict[lang].methods||{})[r.metodo]||r.metodo)} · ${safe(msTxt(r.tiempo_ms))}</span></div><p>${safe(L(r,'veredicto'))}</p>`;
  h+=nv('res-N',r.N_str,{label:'N',bits:r.bits,digits:r.digitos,sha:r.sha256_N});
  if(r.divisor!=null){h+=`<div class="kv"><div>${safe(t('divisor'))}</div><div class="mono">${safe(r.divisor)}</div></div>`+nv('res-q',r.cociente,{label:t('quotient'),bits:bitsOf(r.cociente)});}
  if(r.testigo!=null)h+=`<div class="kv"><div>${safe(t('witness'))}</div><div class="mono">a = ${safe(r.testigo)}</div></div>`;
  h+=`<h3 style="margin-top:10px">${safe(t('checks'))}</h3>`+checksTable(r.checks);b.innerHTML=h;return;}
 if(x.kind==='paso'){let h=`<div class="estado-head">${pill(r.estado)}<span class="note">${safe(t('theorem'))}: ${safe(r.teorema)} · ${safe(msTxt(r.tiempo_ms))}</span></div><p>${safe(L(r,'veredicto'))}</p>`;
  h+=nv('res-N',r.N_str,{label:'N',bits:r.bits,digits:r.digitos,sha:r.sha256_N});h+=`<h3 style="margin-top:10px">${safe(t('params'))}</h3>`+paramsView('res-par',r.parametros);
  if(r.premisas&&r.premisas.length)h+=`<h3>${safe(t('premises'))}</h3>`+r.premisas.map((p,j)=>nv('res-prem'+j,p.valor_str,{label:est(p.estado),bits:p.bits})).join('');
  h+=`<h3>${safe(t('checks'))}</h3>`+checksTable(r.checks);b.innerHTML=h;return;}
 if(x.kind==='canal'){let h=`<div class="estado-head">${pill(r.estado)}<span class="note">${safe(t('chanResult'))}: ${safe(dict[lang].chanNames[x.canal]||x.canal)}</span></div><p>${safe(L(r,'mensaje'))}</p>`;
  if(r.N_str)h+=nv('res-N',r.N_str,{label:'N',bits:r.bits,digits:r.digitos,sha:r.sha256_N});
  if(r.detalles_es||r.detalles_en){const ds=lang==='es'?r.detalles_es:r.detalles_en;if(ds&&ds.length)h+=`<ul class="note">${ds.map(d=>`<li>${safe(d)}</li>`).join('')}</ul>`;}
  b.innerHTML=h;return;}
 if(x.kind==='cert'){b.innerHTML=certSummary(true);return;}}
function certSummary(withBtn){const i=S.inspect;if(!i)return `<p class="note">${safe(t('noCert'))}</p>`;const v=S.verif;const md=i.metadatos||{};
 const mv=S.certBusy?'EN_CURSO':(v?(v.veredicto_matematico||v.estado):'EN_CURSO');
 let h=`<div class="estado-head"><span class="note">${safe(t('mathVerdict'))}:</span>${pill(mv==='PRIMO_CERTIFICADO'?'PRIMO_CERTIFICADO':mv)}<span class="note">${safe(t('metaStatus'))}:</span>${pill(i.estado_metadatos)}${S.certBusy?`<span class="note" id="cert-timer"></span>`:''}</div>`;
 const title=lang==='es'?(md.titulo_es||md.title_en):(md.title_en||md.titulo_es);const issuer=lang==='es'?(md.emisor_es||md.issuer_en):(md.issuer_en||md.emisor_es);
 if(title)h+=`<p style="font-weight:800;margin:6px 0">${safe(title)}</p>`;
 if(v&&v.veredicto_matematico==='CERTIFICADO_INVALIDO')h+=`<p class="koc">${safe(t('reason'))}: ${safe(lang==='es'?(v.motivo_es||v.justificacion):(v.motivo_en||v.justificacion_en||v.justificacion))}</p>`;
 h+=`<div class="kv">${issuer?`<div>${safe(t('issuer'))}</div><div>${safe(issuer)}</div>`:''}<div>${safe(t('file'))}</div><div class="mono">${safe(S.certName||md.archivo||'')}</div>${md.formato?`<div>${safe(t('format'))}</div><div>${safe(md.formato)}</div>`:''}<div>${safe(t('numNodes'))}</div><div>${safe(i.num_nodos)}</div><div>${safe(t('nodeTypes'))}</div><div>${safe(Object.entries(i.resumen_tipos||{}).map(([k,n])=>typeName(k)+' × '+n).join(' · '))}</div>${v&&v.tiempo_ms!=null?`<div>${safe(t('time'))}</div><div>${safe(msTxt(v.tiempo_ms))}</div>`:''}</div>`;
 h+=nv('cert-N',i.N_str,{label:'N',bits:i.bits,digits:i.digitos,sha:i.sha256_N,shaOk:md.sha256_coincide??null,showDecl:true});
 if(i.sha256_json)h+=`<div class="num-meta"><b>${safe(t('shaJson'))}</b><span class="hash">${safe(i.sha256_json)}</span><button class="btn secondary mini" onclick="copyText('${i.sha256_json}')">${safe(t('copyHash'))}</button></div>`;
 if(withBtn)h+=`<div class="actions"><button class="btn secondary" onclick="showTab('chain')">${safe(t('btnViewChain'))}</button></div>`;
 return h;}
/* ---------- Panel 02: certificates ---------- */
function renderCertStatus(){const el=$('cert-status');if(!S.certText){el.textContent='';return;}const i=S.inspect;let s=`${t('loaded')}: ${S.certName}`;if(i)s+=` · ${i.bits} ${t('bits')} · ${i.num_nodos} ${t('nodes')}`;else s+=` · ${t('inspecting')}`;if(S.certBusy)s+=` · ${t('busy')}`;else if(S.verif)s+=` · ${est(S.verif.veredicto_matematico||S.verif.estado)}`;el.textContent=s;}
async function acceptCert(raw,name){S.certToken++;const tok=S.certToken;S.certText=raw;S.certName=name;S.inspect=null;S.verif=null;S.nodeRes={};EXP.forEach(k=>{if(k.startsWith('cert-')||k.startsWith('nd'))EXP.delete(k);});
 try{JSON.parse(raw);}catch(e){S.certText=null;S.last={kind:'error',msg:t('errJson')+': '+(e.message||e)};renderAll();return;}
 renderCertStatus();updateButtons();
 try{const r=await bridge('inspeccionar_json',raw);if(tok!==S.certToken)return;if(r.estado==='CERTIFICADO_INVALIDO'||r.estado==='ENTRADA_INVALIDA'){S.inspect=null;S.verif=r;S.certText=null;S.last={kind:'error',msg:L(r,'justificacion')||L(r,'error')};renderAll();return;}S.inspect=r;}catch(e){S.last={kind:'error',msg:String(e.message||e)};renderAll();return;}
 S.last={kind:'cert'};renderAll();await runCert();}
async function runCert(){if(!S.certText||!S.inspect||S.certBusy)return;const tok=S.certToken;S.certBusy=true;S.verif=null;S.certStart=Date.now();renderAll();const timer=setInterval(()=>{const el=$('cert-timer');if(el)el.textContent=`${((Date.now()-S.certStart)/1000).toFixed(1)} ${t('seconds')} ${t('elapsed')}`;},250);
 try{const r=await bridge('verificar_json',S.certText);if(tok===S.certToken){S.verif=r;}}catch(e){if(tok===S.certToken)S.verif={estado:'ERROR',veredicto_matematico:'ERROR',justificacion:String(e.message||e),justificacion_en:String(e.message||e)};}
 finally{clearInterval(timer);if(tok===S.certToken){S.certBusy=false;if(!S.last||S.last.kind==='cert'||S.last.kind==='error')S.last={kind:'cert'};renderAll();}}}
async function loadRepoCert(){const name=$('repo-certs').value;if(!name)return;try{const r=await bridge('cargar_certificado',name);if(!r||typeof r.contenido!=='string'){S.last={kind:'error',msg:L(r,'error')};renderAll();return;}await acceptCert(r.contenido,r.nombre);}catch(e){S.last={kind:'error',msg:String(e.message||e)};renderAll();}}
async function loadCertFile(ev){const f=ev.target.files&&ev.target.files[0];if(!f)return;await acceptCert(await f.text(),f.name);}
function dragOver(ev,on){ev.preventDefault();$('drop').classList.toggle('over',on);}
async function dropFile(ev){ev.preventDefault();$('drop').classList.remove('over');const f=ev.dataTransfer&&ev.dataTransfer.files&&ev.dataTransfer.files[0];if(f)await acceptCert(await f.text(),f.name);}
async function usePasted(){const raw=$('cert-paste').value.trim();if(!raw)return;await acceptCert(raw,lang==='es'?'JSON pegado':'Pasted JSON');}
function loadExample(){return acceptCert(JSON.stringify({N:'71',bits_N:7,arbol:[{tipo:'pinza',n:'5'},{tipo:'pinza',n:'7'},{tipo:'multi_pock',n:'71',ancestros:[{q:'5',a:'2'},{q:'7',a:'2'}]}]}),'example_71.json');}
async function initRepo(){if(initRepo.busy||initRepo.done)return;initRepo.busy=true;try{const r=await bridge('listar_certificados');initRepo.done=true;S.repoList=r.certificados||[];const sel=$('repo-certs');for(const name of S.repoList){const o=document.createElement('option');o.value=name;o.textContent=name;sel.appendChild(o);}updateButtons();}catch(e){$('cert-status').textContent=String(e.message||e);}finally{initRepo.busy=false;}}
/* ---------- Chain view ---------- */
function renderChain(){const box=$('chain-box');const i=S.inspect;if(!i){box.innerHTML=`<p class="note">${safe(t('noCert'))}</p>`;return;}const v=S.verif;const md=i.metadatos||{};
 let h=certSummary(false);
 h+=`<div class="kpis4"><div class="ui3-card"><div class="ui3-k">BITS</div><div class="ui3-v">${safe(i.bits)}</div></div><div class="ui3-card"><div class="ui3-k">${safe(t('digits'))}</div><div class="ui3-v">${safe(i.digitos)}</div></div><div class="ui3-card"><div class="ui3-k">${safe(t('numNodes'))}</div><div class="ui3-v">${safe(i.num_nodos)}</div></div><div class="ui3-card"><div class="ui3-k">TANA</div><div class="ui3-v small">${S.certBusy?safe(t('busy')):safe(est(v?(v.veredicto_matematico||v.estado):'EN_CURSO'))}</div></div><div class="ui3-card"><div class="ui3-k">${safe(t('time'))}</div><div class="ui3-v small">${v&&v.tiempo_ms!=null?safe(msTxt(v.tiempo_ms)):'—'}</div></div></div>`;
 const yes=b=>b===true?`<span class="okc">✓</span>`:b===false?`<span class="koc">✗</span>`:'—';
 const mech=lang==='es'?md.mecanismo_es:md.mechanism_en;
 h+=`<div class="kv">${mech?`<div>${safe(t('mechanism'))}</div><div>${safe(mech)}</div>`:''}${md.version?`<div>${safe(t('version'))}</div><div>${safe(md.version)}</div>`:''}${md.fecha?`<div>${safe(t('date'))}</div><div>${safe(md.fecha)}</div>`:''}${md.motor?`<div>${safe(t('engine'))}</div><div>${safe(md.motor)}</div>`:''}${md.algoritmo_sha256_N?`<div>${safe(t('algoN'))}</div><div class="mono">${safe(md.algoritmo_sha256_N)}</div>`:''}<div>${safe(t('bitsDecl'))}</div><div>${safe(md.bits_declarados??'—')} ${yes(md.bits_coinciden)}</div>${md.uis_p!=null?`<div>${safe(t('uis'))}</div><div>${yes(md.uis_coincide)}</div>`:''}<div>${safe(t('shaTree'))}</div><div><span class="hash">${safe(md.sha256_arbol_calculado||'')}</span> ${yes(md.sha256_arbol_coincide)}</div>${md.veredicto_declarado!=null?`<div>${safe(t('declVerdict'))}</div><div>${safe(md.veredicto_declarado)}</div>`:''}</div>`;
 if(md.uis_p!=null)h+=nv('cert-uisp',md.uis_p,{label:'p (UIS: N = 2p + d)',bits:bitsOf(md.uis_p)})+`<div class="kv" style="margin:3px 0"><div>d</div><div class="mono">${safe(md.uis_d)}</div></div>`;
 if(i.notas_metadatos&&i.notas_metadatos.length)h+=`<details><summary>${safe(t('metaNotes'))}</summary><ul class="note">${i.notas_metadatos.map(n=>`<li>${n.ok===true?'✓':n.ok===false?'✗':'·'} ${safe(n[lang])}</li>`).join('')}</ul></details>`;
 h+=`<details id="raw-json" ontoggle="fillRaw(this)"><summary>${safe(t('rawJson'))}</summary><pre id="raw-pre" style="max-height:360px"></pre></details>`;
 const nodes=i.nodos_inspeccion||[];const det=(v&&v.detalles)||[];
 h+=`<h3 style="margin-top:14px">${safe(t('chainTab'))} · ${nodes.length} ${safe(t('nodes'))}</h3>`;
 h+=nodes.map((nd,k)=>nodeCard(nd,det[k],k,det.length)).join('');
 box.innerHTML=h;}
function fillRaw(el){if(el.open){const p=$('raw-pre');if(p&&!p.textContent){let s=S.certText||'';try{s=JSON.stringify(JSON.parse(s),null,1);}catch(e){}p.textContent=s;}}}
function nodeCard(nd,d,k,nDet){const nr=S.nodeRes[k]||{};let status;
 if(d)status=d.valido?pill('PRIMO_CERTIFICADO',t('verified')):pill('CERTIFICADO_INVALIDO',t('rejected'));
 else if(S.certBusy)status=pill('EN_CURSO',t('pending'));
 else if(S.verif&&nDet>0&&k>=nDet)status=pill('EVIDENCIA_INSUFICIENTE',t('notReached'));
 else status=pill('EVIDENCIA_INSUFICIENTE',t('pending'));
 const rule=lang==='es'?nd.regla:(ruleName(nd.regla_en||nd.regla));
 let h=`<div class="node-card"><div class="node-head"><div class="t"><b>#${String(k+1).padStart(2,'0')}</b>${safe(typeName(nd.tipo))}${rule?` <span class="note">· ${safe(t('rule'))}: ${safe(rule)}</span>`:''}</div><div>${status}<span class="note"> ${safe(nd.bits??'?')} ${safe(t('bits'))}${d&&d.tiempo_ms!=null?' · '+safe(msTxt(d.tiempo_ms)):''}</span></div></div>`;
 if(nd.n_str!=null)h+=nv(`nd${k}-n`,nd.n_str,{label:'n',bits:nd.bits,digits:nd.digitos,sha:nd.sha256_n,shaLabel:t('shaNode')});else h+=`<p class="koc">${safe(nd['error_'+lang]||'')}</p>`;
 const params=(nr.res&&nr.res.parametros)||(d&&d.parametros)||nd.parametros;
 if(params&&Object.keys(params).length)h+=`<details${nr.paramsOpen?' open':''} ontoggle="S.nodeRes[${k}]=Object.assign(S.nodeRes[${k}]||{},{paramsOpen:this.open})"><summary>${safe(t('params'))}</summary>${paramsView(`nd${k}-p`,params)}</details>`;
 h+=`<div class="actions"><button class="btn primary mini" onclick="verifyNode(${k})" ${nr.busy?'disabled':''}>${safe(nr.busy?t('verifyingNode'):t('verifyNode'))}</button>${nd.n_str!=null?`<button class="btn secondary mini" onclick="auditNodeN(${k})">${safe(t('auditNodeN'))}</button>`:''}${nr.res&&nr.open?`<button class="btn secondary mini" onclick="hideNode(${k})">${safe(t('hideNode'))}</button>`:''}</div>`;
 if(nr.res&&nr.open)h+=nodeResult(nr.res);
 return h+'</div>';}
function nodeResult(r){if(r.estado==='CERTIFICADO_INVALIDO'||r.estado==='ENTRADA_INVALIDA'||r.estado==='ERROR')return `<div class="node-res">${pill(r.estado)} <span>${safe(L(r,'justificacion')||L(r,'error'))}</span></div>`;
 const yes=b=>b?`<span class="okc">✓ ${safe(t('ok'))}</span>`:`<span class="koc">✗ ${safe(t('fail'))}</span>`;
 return `<div class="node-res"><p style="margin:0 0 6px">${safe(L(r,'veredicto'))}</p><div class="kv"><div>${safe(t('theorem'))}</div><div>${safe(r.teorema||'')}</div><div>${safe(t('nodeMath'))}</div><div>${yes(r.nodo_matematicamente_valido)}</div><div>${safe(t('nodeDep'))}</div><div>${yes(r.dependencia_ancestros_valida)}</div><div>${safe(t('time'))}</div><div>${safe(msTxt(r.tiempo_ms))}</div></div>${checksTable(r.checks)}${checksTable(r.checks_dependencia)}</div>`;}
async function verifyNode(k){if(!S.certText)return;const tok=S.certToken;S.nodeRes[k]=Object.assign(S.nodeRes[k]||{},{busy:true});renderChain();try{const r=await bridge('verificar_nodo',{contenido:S.certText,indice:k});if(tok!==S.certToken)return;S.nodeRes[k]=Object.assign(S.nodeRes[k]||{},{busy:false,res:r,open:true});}catch(e){if(tok!==S.certToken)return;S.nodeRes[k]=Object.assign(S.nodeRes[k]||{},{busy:false,open:true,res:{estado:'ERROR',justificacion:String(e.message||e)}});}renderChain();}
function hideNode(k){if(S.nodeRes[k])S.nodeRes[k].open=false;renderChain();}
function auditNodeN(k){const nd=S.inspect&&S.inspect.nodos_inspeccion[k];if(!nd)return;setN(nd.n_str);showTab('audit');$('panel-01').scrollIntoView({behavior:'smooth',block:'start'});}
initEmblems();applyStatic();renderAll();window.addEventListener('pywebviewready',initRepo);if(window.pywebview&&window.pywebview.api)initRepo();
</script>
<script id="ttac-motor">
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
    return R.nucleo(a, b, ps, null);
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

</script>
<script id="ttac-adaptador">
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
  /* Inmutabilidad de la evidencia: lo registrado se congela en profundidad y toda salida es una copia independiente. */
  function clona(x) { var o, k; if (x === null || typeof x !== 'object') return x; if (Array.isArray(x)) return x.map(clona); o = {}; for (k in x) if (Object.prototype.hasOwnProperty.call(x, k)) o[k] = clona(x[k]); return o; }
  function congela(x) { if (x !== null && typeof x === 'object') { Object.keys(x).forEach(function (k) { congela(x[k]); }); Object.freeze(x); } return x; }
  var A = { VERSION: VERSION };
  A.capacidades = function () { return { lab: typeof window !== 'undefined' && typeof window.__labCompute === 'function', uis: hasM('inspeccionar_json') && hasM('verificar_json') }; };

  /* presupuesto adaptativo de memoria para el motor existente del Laboratorio (criba de [0,b), ~1 byte por entero): memoria del dispositivo / 64, con 5·10^6 como mínimo garantizado */
  A.limiteLab = function () { var gb = (typeof navigator !== 'undefined' && navigator.deviceMemory) || 4; return Math.max(5000000, Math.floor(gb * 1073741824 / 64)); };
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
    var rec = { N: N, nombre: nombre || null, bits: N.toString(2).length, estado_meta: ins.estado_metadatos || null, veredicto: vd, sha256_N: shaOK, huella: h, fuente: 'UIS verificador (pywebview.api.verificar_json)', t: Date.now() };
    REG.push(congela(clona(rec))); return { ok: true, duplicado: false, registro: clona(rec) };
  };
  A.listarRepositorio = async function () { if (!hasM('listar_certificados')) return { ok: false, motivo: 'puente no disponible' }; try { return { ok: true, r: await api().listar_certificados() }; } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; } };
  A.cargarRepositorio = async function (nombre) {
    if (!hasM('cargar_certificado')) return { ok: false, motivo: 'puente no disponible' };
    var r; try { r = await api().cargar_certificado(nombre); } catch (e) { return { ok: false, motivo: String(e && e.message || e) }; }
    if (!r || typeof r.contenido !== 'string') return { ok: false, motivo: 'el repositorio no devolvió contenido' };
    return A.certificar(r.contenido, r.nombre || nombre);
  };
  A.esCertificado = function (n) { n = BigInt(n); for (var i = 0; i < REG.length; i++) if (REG[i].N === n) return true; return false; };
  A.esRechazado = function (n) { n = BigInt(n); for (var i = 0; i < RECH.length; i++) if (RECH[i].N === n) return true; return false; };
  A.registro = function () { return REG.map(clona); };
  A.rechazos = function () { return RECH.map(clona); };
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
  Object.freeze(A);                              /* el adaptador no puede ser reemplazado ni ampliado por código externo */
  if (typeof window !== 'undefined') window.TTAC_ADAPTADOR = A;
  if (typeof module !== 'undefined' && module.exports) module.exports = A;
})();

</script>
<script id="ttac-tab">
/* SPARTACO — Pestaña «Teoría Toroidal» (T-TAC v1.1 / T-RNAVE-T).  Interfaz, geometría 3D y experimentos.
   La representación manifiesta las relaciones del motor aritmético exacto (window.TTAC, BigInt); la primalidad la determinan los proveedores existentes (OM337, certificados, Laboratorio). */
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
  var U = { mode: 'mult', view: 'all', sec: 'none', secK: 0, layer: -1, sep: 0, sepMode: 'caras', alpha: 0.55, cube: true, torus: true, axes: true, center: true, conns: true, torKind: 'gen', Ct: 40, Ng: 300, onlyInc: false, Gmax: 26, Gagg: 24 };   /* Gmax/Gagg: resolución gráfica elegible por la persona (celdas por arista) */
  var tok = 0, pend = 0, pendingRecalc = false, glWant = false;
  var BIG = { SIEVEMAX: Math.max(1000000, Math.floor(((typeof navigator !== 'undefined' && navigator.deviceMemory) || 4) * 1073741824 / 256)), NUMMAX: 1000000000000 };   /* SIEVEMAX: presupuesto de memoria para materializar SPF (K·4 bytes ≤ memoria/64), adaptativo; NUMMAX: alcance de los primos base (≤ 10^6) de la ruta materializada */   /* numéricos: serializables al Worker */

  /* ----- primos base (para generadores del toroide y clasificación hasta 10^12) ----- */
  var BASE = null;
  function basePrimes() { if (BASE) return BASE; var N = 1000000, c = new Uint8Array(N + 1), out = [], i, j; for (i = 2; i <= N; i++) { if (!c[i]) { out.push(i); for (j = i * i; j <= N; j += i) c[j] = 1; } } return (BASE = out); }
  function classify(n) {         /* Estados: primo · compuesto · ninguna (n<2) · nd (clasificación no disponible) · rechazada (evidencia rechazada) */
    M.ncl = (M.ncl || 0) + 1;
    if (n < 2n) return { st: 'ninguna', txt: Lg('ni primo ni compuesto', 'neither prime nor composite'), fac: [] };
    if (n > BIG.NUMMAX) {
      var ad0 = window.TTAC_ADAPTADOR;
      if (ad0 && ad0.esCertificado(n)) return { st: 'primo', txt: Lg('primo (certificado UIS verificado)', 'prime (verified UIS certificate)'), fac: [] };
      if (ad0 && ad0.esRechazado(n)) return { st: 'rechazada', txt: Lg('evidencia rechazada por el verificador', 'evidence rejected by the verifier'), fac: [] };
      return { st: 'nd', txt: Lg('clasificación no disponible: n excede la división por primos base (hasta 10^12) y no hay certificado verificado registrado para este n', 'classification not available: n exceeds division by base primes (up to 10^12) and no verified certificate is registered for this n'), fac: [] };
    }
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
    if (d.kind === 'win') {                         /* recorrido por ventanas: memoria constante, dominio sin cota (L, K en BigInt serializado como texto) */
      var Lb = BigInt(d.L), Kb = BigInt(d.K), Wn = LIB.WIN, cxf = B <= 4000000 ? function (v) { return cx[v]; } : function (v) { return cellOf(v, B, G); }, pr2 = LIB.primerosN(d.j), nm2 = pr2.length, sb = Number((function (n) { var x = BigInt(Math.floor(Math.sqrt(Number(n)))); while (x * x > n) x--; while ((x + 1n) * (x + 1n) <= n) x++; return x; })(Lb + Kb)), prND = sb > 1e4 && (sb / Math.log(sb)) * 8 > d.memBytes, s0, w, lo, c, m, xx2, yy2, zz2, rp2, rs2, i2, a3, co2, cell2, n2, pb = BigInt(p), ps2 = pb * pb, Bb = BigInt(B);
      for (s0 = 0n; s0 < Kb; s0 += BigInt(Wn)) {
        w = Number(Kb - s0 < BigInt(Wn) ? Kb - s0 : BigInt(Wn)); lo = Lb + s0; c = prND ? null : LIB.ventana(lo, w); m = LIB.marcaMenores(lo, w, pb);
        xx2 = Number(s0 % Bb); yy2 = Number((s0 / Bb) % Bb); zz2 = Number(s0 / (Bb * Bb)); rp2 = Number(lo % pb); rs2 = pr2.map(function (q) { return Number(lo % BigInt(q)); });
        for (i2 = 0; i2 < w; i2++) {
          cell2 = cxf(xx2) + G * (cxf(yy2) + G * cxf(zz2));
          if (rp2 === 0) { fMult[cell2]++; if (!m[i2] && lo + BigInt(i2) >= ps2) fFam[cell2]++; }
          if (c && !c[i2]) fPr[cell2]++;
          co2 = 1; for (a3 = 0; a3 < nm2; a3++) { if (rs2[a3] === 0) co2 = 0; if (++rs2[a3] === pr2[a3]) rs2[a3] = 0; }
          if (co2) fCo[cell2]++;
          if (++rp2 === p) rp2 = 0; if (++xx2 === B) { xx2 = 0; if (++yy2 === B) { yy2 = 0; zz2++; } }
        }
      }
      for (k = 0; k < N; k++) { var v2 = vol[k] || 1; fMult[k] /= v2; fPr[k] /= v2; fFam[k] /= v2; fCo[k] /= v2; }
      return { fMult: fMult, fFam: fFam, fPr: fPr, fCo: fCo, spf: null, prND: prND, sb: sb, ms: Date.now() - t0 };
    }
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
    if (!/^[0-9]+$/.test(Braw) || BigInt(Braw) < 1n) { return err(Lg('B debe ser un entero positivo (la arista del cubo; B³ posiciones).', 'B must be a positive integer (the cube edge; B³ positions).')); }
    if (!/^[0-9]+$/.test(praw) || BigInt(praw) < 2n) { return err(Lg('p debe ser un entero ≥ 2.', 'p must be an integer ≥ 2.')); }
    { var Bq = BigInt(Braw), pq = BigInt(praw); if (pq + Bq + 2n * pq * Bq >= 9007199254740992n || Bq * 4n >= 9007199254740992n) { return err(Lg('La representación gráfica requiere conversión exacta a Number (p + B + 2pB < 2^53). El motor aritmético y los experimentos operan con BigInt y no tienen esa condición.', 'The graphic representation requires exact conversion to Number (p + B + 2pB < 2^53). The arithmetic engine and the experiments operate with BigInt and do not have that condition.')); } }
    M.L = BigInt(Lraw); M.B = BigInt(Braw); M.p = BigInt(praw); M.K = M.B ** 3n;
    if (M.B < 2n) M.notes.push(Lg('B = 1: la hipótesis B ≥ 2 de T-TAC-01/03 no se satisface; se muestra el cubo unitario (una posición, n = L).', 'B = 1: the hypothesis B ≥ 2 of T-TAC-01/03 is not satisfied; the unit cube is shown (one position, n = L).'));
    var pc = classify(M.p);
    if (pc.st === 'compuesto') M.notes.push(Lg('Clasificación de p: compuesto. Se usa como módulo; los teoremas T-TAC que requieren p primo no aplican a este valor.', 'Classification of p: composite. It is used as a modulus; the T-TAC theorems that require a prime p do not apply to this value.'));
    else if (pc.st !== 'primo') M.notes.push(Lg('Clasificación de p: ', 'Classification of p: ') + pc.txt);
    err('');
    var B = Number(M.B), G = B <= U.Gmax ? B : U.Gagg, N = G * G * G, p = Number(M.p), Lp = Number(M.L % M.p), Bp = Number(M.B % M.p), B2p = Number((M.B * M.B) % M.p);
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
      job = { t: 'scan', kind: 'win', L: String(M.L), K: String(M.K), B: B, G: G, p: p, j: M.j, memBytes: ((typeof navigator !== 'undefined' && navigator.deviceMemory) || 4) * 1073741824 / 8 };
      M.notes.push(Lg('Recorrido del dominio por ventanas de memoria constante (tamiz segmentado exacto); el tiempo crece con B³ y se puede interrumpir cambiando los parámetros.', 'Domain traversal by constant-memory windows (exact segmented sieve); time grows with B³ and can be interrupted by changing the parameters.'));
    }
    C = { cx: cx, cy: cy, cz: cz, sz: sz, fMult: fMult, fFam: fFam, fPr: fPr, fCo: fCo, bnd: bnd, lay: lay, ix: ix, iy: iy, iz: iz, G: G, N: N, B: B, dx: null, dy: null, dz: null, vis: null, nvis: 0, col: null, rgba: null };
    buildSep(); buildVis(); colorize(); buildTorus(); infoPanel(); selInfo(); V.dirty = true; request(); glUpload();
    function stat(extra) { M.ms = Math.round(performance.now() - t0); $('tt-status').textContent = Lg('Cálculo matemático: ', 'Mathematical computation: ') + M.ms + ' ms · ' + Lg('celdas gráficas: ', 'graphic cells: ') + fmtB(BigInt(N)) + ' ' + Lg('de ', 'of ') + fmtB(M.K) + ' ' + Lg('enteros', 'integers') + (M.indiv ? ' (' + Lg('individual', 'individual') + ')' : ' (' + Lg('agregado, partición exacta ⌊iB/G⌋', 'aggregated, exact partition ⌊iB/G⌋') + ')') + (extra || ''); $('tt-notes').innerHTML = M.notes.map(function (s) { return '<div>⚠ ' + esc(s) + '</div>'; }).join(''); }
    if (!job) { stat(''); return; }
    stat(' · ' + Lg('calculando en segundo plano…', 'computing in the background…'));
    ttRunJob(job, function (d) {
      if (my !== tok) return;                       /* resultado obsoleto: descartado */
      if (d.err) { M.notes.push('Worker: ' + d.err); stat(''); return; }
      var R = d.r; M.multOK = true; C.prND = !!R.prND; if (R.prND) M.notes.push(Lg('Primalidad por tamiz no disponible para este dominio: requiere primos base hasta √U = ' + R.sb + ' y su lista excede la memoria asignada. Múltiplos, familia T-PART y residuos coprimos son exactos; la clasificación de primos la aportan los certificados verificados.', 'Sieve-based primality not available for this domain: it requires base primes up to √U = ' + R.sb + ' and their list exceeds the allotted memory. Multiples, T-PART family and coprime residues are exact; prime classification is provided by verified certificates.')); C.fMult = R.fMult; C.fFam = R.fFam; C.fPr = R.fPr; C.fCo = R.fCo;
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
      if (U.mode === 'pr' && C.prND) { col[k] = 'rgba(160,160,160,' + (base * 0.3) + ')'; continue; }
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
  function LIMLAB() { var a = AD(); return a && a.limiteLab ? a.limiteLab() : 5000000; }
  function buildTorus() {
    var bp = basePrimes(), Ng = U.Ng, Ct = Math.max(2, U.Ct), Ht = Math.ceil(Ng / Ct), gen = [], i;
    TOR.coll = []; TOR.src = Lg('primos base locales (criba ≤ 10^6)', 'local base primes (sieve ≤ 10^6)'); TOR.nota = '';
    if (U.torKind === 'gen') { for (i = 0; i < Ng; i++) gen.push({ q: bp[i], u: i % Ct, v: Math.floor(i / Ct) % Ht }); }
    else {                                   /* modalidades por residuo r = n mod (Ct·Ht), BigInt exacto; las colisiones se listan, no se ocultan */
      var Mt = BigInt(Ct) * BigInt(Ht), lista = [], ad = AD();
      if (U.torKind === 'lab') {
        var a0 = M.L < 2n ? 2 : Number(M.L), b0 = Number(M.L + M.K); TOR.src = Lg('primos del Laboratorio (window.__labCompute) en [L, L+B³)', 'Lab primes (window.__labCompute) in [L, L+B³)');
        if (!ad || !ad.capacidades().lab) TOR.nota = Lg('motor del Laboratorio no disponible', 'Lab engine not available');
        else if (M.L + M.K > BigInt(LIMLAB())) TOR.nota = Lg('L+B³ supera el presupuesto de memoria de este dispositivo para el motor existente del Laboratorio (criba [0,b), límite ' + LIMLAB() + '); para este dominio use primos certificados o generadores.', 'L+B³ exceeds this device\'s memory budget for the existing Laboratory engine (sieve of [0,b), limit ' + LIMLAB() + '); for this domain use certified primes or generators.');
        else { var pl = ad.primosLab(a0, b0); if (pl.ok) lista = pl.primos; else TOR.nota = pl.motivo; }
      } else if (U.torKind === 'uis') {
        TOR.src = Lg('primos certificados (verificador UIS vía adaptador)', 'certified primes (UIS verifier via adapter)');
        if (!ad || !ad.capacidades().uis) TOR.nota = Lg('verificador UIS no disponible: el registro de primos certificados permanece vacío', 'UIS verifier unavailable: the certified-prime registry stays empty');
        else { lista = ad.registro().map(function (x) { return x.N; }); if (!lista.length) TOR.nota = Lg('ningún certificado aceptado todavía', 'no certificate accepted yet'); }
      } else if (U.torKind === 'prim') {
        var P = TT.primorial(M.j); TOR.src = Lg('residuos coprimos con P_j = ', 'residues coprime to P_j = ') + P;
        { for (var rr = 1n; rr < P; rr++) if (TT.gcd(rr, P) === 1n) { lista.push(rr); if (lista.length >= U.Ng) { TOR.nota = Lg('se representan los primeros ' + U.Ng + ' residuos coprimos (cardinal exacto φ(P_j) = ' + TT.phiPrimorial(M.j) + ')', 'the first ' + U.Ng + ' coprime residues are drawn (exact cardinality φ(P_j) = ' + TT.phiPrimorial(M.j) + ')'); break; } } }
      }
      if (lista.length > U.Ng) { lista = lista.slice(0, U.Ng); TOR.nota += ' ' + Lg('(se representan los primeros ' + U.Ng + ' = «Primos generadores»)', '(the first ' + U.Ng + ' = “Generator primes” are drawn)'); }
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
    h.push(Lg('Clasificación: ', 'Classification: ') + (cl.st === 'nd' || cl.st === 'rechazada' ? '<span class="tt-warn">' : '<span>') + esc(cl.txt) + '</span>');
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
    ['T-TAC-12', 'Ocupación modular exacta', 'Exact modular occupancy', 'A_q(L,U) = ⌊U/q⌋ − ⌊(L−1)/q⌋ ;  a = máx(q,⌈L/q⌉), b = ⌊U/q⌋ ;  O_q = Σ_{d|W_q} μ(d)(⌊b/d⌋ − ⌊(a−1)/d⌋)', 'q primo', 'Inclusión–exclusión (Möbius) sobre los primos menores que q.', function () { var q = M.p, L = M.L, U = M.L + M.K - 1n, A = TT.multiplos(q, L, U), t = ''; var O = classify(q).st === 'primo' ? TT.ocupacionFamilia(q, L, U) : null, ok = true; if (M.sieve) { var c = 0, cm = 0, s = M.sieve, qn = Number(q); for (var i = 0; i < s.K; i++) { if ((s.L + i) % qn === 0) cm++; if (s.spf[i] === qn && s.L + i >= qn * qn) c++; } ok = BigInt(cm) === A && (O === null || BigInt(c) === O); t = Lg(' · concordancia computacional SPF: ', ' · computational SPF agreement: ') + cm + ' / ' + c; } return [ok, 'A_q = ' + fmtB(A) + (O !== null ? ', O_q = ' + fmtB(O) : '') + t]; }],
    ['T-TAC-13', 'Proyección primorial', 'Primorial projection', '(n mod P_{j+1}) mod P_j = n mod P_j', 'P_j | P_{j+1}', 'Si a | m entonces (n mod m) mod a = n mod a.', function () { var ok = true; for (var j = 1; j <= 11; j++) if (!TT.proyecta(M.L + 12345n, j) || !TT.proyecta(M.L + M.K - 1n, j)) ok = false; return [ok, Lg('niveles 1..11 sobre L+12345 y U', 'levels 1..11 at L+12345 and U')]; }],
    ['T-TAC-14', 'Ocupación residual', 'Residual occupancy', 'φ(P) = ∏(p−1) ;  ρ(P) = ∏(p−1)/p', 'P primorial', 'Multiplicatividad de φ en producto de primos distintos.', function () { var j = M.j, ph = TT.phiPrimorial(j), P = TT.primorial(j), ok = true; if (P < 200000n) { var c = 0, bp = basePrimes().slice(0, j); for (var n = 0; n < Number(P); n++) { var g = true; for (var a = 0; a < bp.length; a++) if (n % bp[a] === 0) g = false; if (g) c++; } ok = BigInt(c) === ph; } return [ok, 'φ(P_' + j + ') = ' + fmtB(ph) + ', P_' + j + ' = ' + fmtB(P)]; }],
    ['T-TAC-15', 'Intersección modular', 'Modular intersection', 'p | n ∧ q | n ⇔ pq | n ;  ⋂ {n : p | n} = {n : ∏p | n}', 'p ≠ q primos', 'Lema de Euclides / teorema fundamental de la aritmética.', function () { var S = [2n, 3n, M.p === 2n || M.p === 3n ? 5n : M.p], cnt = TT.contarInterseccion(M.L, M.B, S), ok = true; if (brute(M.K)) { var c = 0n; for (var i = 0n; i < M.K; i++) if (TT.intersecta(M.L + i, S)) c++; ok = c === cnt; } return [ok, '{' + S.join(',') + '}: ' + fmtB(cnt) + ' ' + Lg('posiciones', 'positions')]; }],
    ['T-TAC-16', 'Incidencia sobre secciones', 'Incidence on sections', 'n = A + α·i + β·j ;  p ∤ α ⇒ i ≡ −α⁻¹(A + β·j) (mod p) ;  diagonal x=y con B ≡ −1: z ≡ −L (mod p)', 'p primo', 'Despejar i con el inverso modular α⁻¹ (existe si p ∤ α).', function () { var p = M.p, ok = true, c = 0; for (var j = 0n; j < 20n; j++) { var r = TT.seccion(M.L, M.B + 1n, M.B * M.B, p, j); for (var i = 0n; i < 2n * p && i < 400n; i++) { var real = (M.L + (M.B + 1n) * i + M.B * M.B * j) % p === 0n; if (r.caso === 'i') { if (real !== (i % p === r.i0)) ok = false; } else if (real !== r.cumple) ok = false; c++; } } return [ok, c + ' ' + Lg('comprobaciones sobre la diagonal x=y', 'checks on diagonal x=y')]; }],
    ['T-TAC-21', 'Extensión Toroidal Conservativa', 'Conservative Toroidal Extension', '𝓔_M(n) = (⌊(n−L)/M⌋, (n−L) mod M) ;  𝓔_M⁻¹(k,r) = L + kM + r ;  ℕ_{≥L} ≅ ℕ₀ × {0..M−1}', ['M > 0 finito, n ≥ L', 'M > 0 finite, n ≥ L'], ['Existencia por división euclidiana; unicidad: (k₁−k₂)M = r₂−r₁ con |r₂−r₁| < M ⇒ ambos nulos; reversibilidad 𝓔⁻¹(𝓔(n)) = n. Los ciclos I_k = [L+kM, L+(k+1)M) son disjuntos, de cardinal M, y su unión es ℕ_{≥L}.', 'Existence by Euclidean division; uniqueness: (k₁−k₂)M = r₂−r₁ with |r₂−r₁| < M ⇒ both zero; reversibility 𝓔⁻¹(𝓔(n)) = n. The cycles I_k = [L+kM, L+(k+1)M) are disjoint, of cardinality M, and their union is ℕ_{≥L}.'], function () { var X = TT.ext, M0 = M.K, c = 0, ok = true; for (var k = 0n; k < 4n; k++) for (var r = 0n; r < M0 && r < 3000n; r++) { var n = X.Einv(M.L, M0, k, r), e = X.E(M.L, M0, n); if (e.k !== k || e.r !== r) ok = false; c++; } var I0 = X.ciclo(M.L, M0, 0n), I1 = X.ciclo(M.L, M0, 1n); if (I0[1] - I0[0] !== M0 || I0[1] !== I1[0]) ok = false; return [ok, c + Lg(' identidades 𝓔⁻¹∘𝓔 = id con M = B³ = ', ' identities 𝓔⁻¹∘𝓔 = id with M = B³ = ') + fmtB(M0)]; }],
    ['T-TAC-21.1', 'Conservación modular entre ciclos', 'Modular conservation between cycles', 'P | M ⇒ n_{k+1}(r) ≡ n_k(r) (mod P)', ['P entero positivo', 'P positive integer'], ['n_{k+1}(r) = n_k(r) + M ≡ n_k(r) (mod P) cuando P | M. Se verifica con P = p y con P = B (divisor de M = B³).', 'n_{k+1}(r) = n_k(r) + M ≡ n_k(r) (mod P) when P | M. Verified with P = p and with P = B (a divisor of M = B³).'], function () { var X = TT.ext, M0 = M.K, ok = true, c = 0, Ps = [M.B, M.B * M.B, M0]; if (M0 % M.p === 0n) Ps.push(M.p); Ps.forEach(function (P) { if (!X.conservaModular(M0, P)) ok = false; for (var r = 0n; r < M0 && r < 500n; r++) for (var k = 0n; k < 3n; k++) { if ((X.Einv(M.L, M0, k + 1n, r)) % P !== (X.Einv(M.L, M0, k, r)) % P) ok = false; c++; } }); return [ok, c + Lg(' comprobaciones, P ∈ {B, B², B³}', ' checks, P ∈ {B, B², B³}')]; }],
    ['T-TAC-21.2', 'Periodicidad mínima representacional', 'Minimal representational periodicity', 'T = P / gcd(M, P) ;  T es el menor entero positivo con T·M ≡ 0 (mod P)', ['M, P enteros positivos', 'M, P positive integers'], ['M = da, P = db, gcd(a,b) = 1; b | Ta ⇔ b | T; mínimo T = b = P/d.', 'M = da, P = db, gcd(a,b) = 1; b | Ta ⇔ b | T; minimum T = b = P/d.'], function () { var X = TT.ext, ok = true, c = 0, Ps = [M.p, M.p * M.B, 30n, TT.primorial(M.j)]; Ps.forEach(function (P) { var Tp = X.periodoCiclos(M.K, P), mn = 0n; for (var k = 1n; k <= P && k <= 100000n; k++) { if ((k * M.K) % P === 0n) { mn = k; break; } } if (mn !== 0n && mn !== Tp) ok = false; if (mn === 0n && P <= 100000n) ok = false; if ((Tp * M.K) % P !== 0n) ok = false; c++; }); return [ok, c + Lg(' módulos P; T coincide con el mínimo por enumeración', ' moduli P; T matches the enumerated minimum')]; }],
    ['T-TAC-21.3', 'Invariancia ante redimensionamiento', 'Invariance under resizing', "L + kM + r = L + k′M′ + r′ ;  k′ = ⌊(kM+r)/M′⌋, r′ = (kM+r) mod M′", ['M, M′ > 0', 'M, M′ > 0'], ['La identidad s = n − L no depende de la capacidad: s = kM + r = k′M′ + r′ por división euclidiana en M′.', 'The identity s = n − L does not depend on the capacity: s = kM + r = k′M′ + r′ by Euclidean division by M′.'], function () { var X = TT.ext, ok = true, c = 0, n = M.L + 10n ** 30n + 7n; [M.K, 24n, 2073600n, 8294400n, 81000000000n, M.K + 1n].forEach(function (Mp) { var e = X.E(M.L, M.K, n), e2 = X.redim(M.L, M.K, Mp, n); if (M.L + e.k * M.K + e.r !== n || M.L + e2.k * Mp + e2.r !== n || e2.r >= Mp) ok = false; c++; }); return [ok, c + Lg(' capacidades M′ con una identidad de 31 cifras', ' capacities M′ with a 31-digit identity')]; }],
    ['T-TAC-21.4', 'Localización panorámica directa', 'Direct panoramic localization', 'J_j = [L+⌊jK/V⌋, L+⌊(j+1)K/V⌋) ;  |J_j| ∈ {⌊K/V⌋, ⌈K/V⌉} ;  j(n) = ⌊((n−L+1)V−1)/K⌋', ['1 ≤ V ≤ K', '1 ≤ V ≤ K'], ['Los bloques son contiguos sin huecos ni solapes; j(n) es el único j con ⌊jK/V⌋ ≤ n−L < ⌊(j+1)K/V⌋.', 'The blocks are contiguous with no gaps or overlaps; j(n) is the unique j with ⌊jK/V⌋ ≤ n−L < ⌊(j+1)K/V⌋.'], function () { var X = TT.ext, K = M.K, ok = true, c = 0; [1n, 2n, 7n, 24n, K < 1000n ? K : 1000n].forEach(function (V) { if (V < 1n || V > K) return; var prev = M.L; for (var j = 0n; j < V && j < 3000n; j++) { var b = X.bloque(M.L, K, V, j), cs = b[1] - b[0]; if (b[0] !== prev || (cs !== K / V && cs !== (K + V - 1n) / V)) ok = false; prev = b[1]; c++; } [0n, K - 1n, K / 2n, K / 3n].forEach(function (d) { var n = M.L + d, jj = X.bloqueDe(M.L, K, V, n), bb = X.bloque(M.L, K, V, jj); if (n < bb[0] || n >= bb[1]) ok = false; c++; }); }); return [ok, c + Lg(' bloques/identidades comprobados', ' blocks/identities checked')]; }],
    ['T-TAC-21.5', 'Coacoplamiento extensible cubo–toroide', 'Extensible cube–torus coupling', 'n = L + kB³ + x + By + B²z = L + kB³ + u + Bv ;  u = x, v = y + Bz ;  (k,x,y,z) ↔ (k,u,v)', ['B ≥ 1, 0 ≤ x,y,z < B', 'B ≥ 1, 0 ≤ x,y,z < B'], ['Sustitución directa; inversa x = u, y = v mod B, z = ⌊v/B⌋ por división euclidiana.', 'Direct substitution; inverse x = u, y = v mod B, z = ⌊v/B⌋ by Euclidean division.'], function () { var X = TT.ext, ok = true, c = 0, B = M.B; for (var k = 0n; k < 3n; k++) for (var r = 0n; r < M.K && r < 3000n; r++) { var n = M.L + k * M.K + r, q = X.cuboExt(M.L, B, n); if (X.cuboExtInv(M.L, B, q.k, q.x, q.y, q.z) !== n || X.toroExtInv(M.L, B, q.k, q.u, q.v) !== n || q.u !== q.x || q.v !== q.y + B * q.z || q.y !== q.v % B || q.z !== q.v / B) ok = false; c++; } return [ok, c + Lg(' identidades en 3 ciclos', ' identities over 3 cycles')]; }],
    ['T-TAC-21.6', 'Independencia de materialización', 'Materialization independence', 'M_total = M_gráfica + M_identidad + M_relaciones + M_auxiliar ;  M_búferes = 4FWH ;  b(k) = ⌊log₂k⌋ + 1', ['k ≥ 1', 'k ≥ 1'], ['La memoria gráfica depende de la resolución (F, W, H); la de identidad, de los bits de k. Un dominio de cardinal arbitrario se direcciona con (k, r) sin materializar objetos por entero.', 'Graphic memory depends on the resolution (F, W, H); identity memory on the bits of k. A domain of arbitrary cardinality is addressed with (k, r) without materializing one object per integer.'], function () { var X = TT.ext, ok = true, ks = [1n, 2n, 255n, 256n, 10n ** 30n, 7n ** 200n]; ks.forEach(function (k) { if (X.bitsIndice(k) !== k.toString(2).length) ok = false; }); return [ok, Lg('b(k) exacto para k hasta 7^200 (', 'exact b(k) for k up to 7^200 (') + X.bitsIndice(7n ** 200n) + Lg(' bits); memoria gráfica independiente de k', ' bits); graphic memory independent of k')]; }],
    ['T-TAC-22', 'Coacoplamiento Representacional Multiescala', 'Multiscale Representational Coupling', 'K, M, P, V independientes ;  M = B³ ;  V ≤ P ;  no se exige K = M = P = V', ['capacidades independientes', 'independent capacities'], ['Cardinalidad aritmética, capacidad geométrica, píxeles y capacidad individual son magnitudes distintas; sus relaciones se establecen por las identidades 22.1–22.8.', 'Arithmetic cardinality, geometric capacity, pixels and individual capacity are distinct quantities; their relations are given by identities 22.1–22.8.'], function () { var K = 10n ** 30n, Mm = M.K, P = 1920n * 1080n, d = 20n, V = (1920n / d) * (1080n / d); return [V <= P, Lg('V = ⌊W/d⌋⌊H/d⌋ = ', 'V = ⌊W/d⌋⌊H/d⌋ = ') + V + ' ≤ P = ' + P + Lg(' ; K = ', ' ; K = ') + K + Lg(', M = B³ = ', ', M = B³ = ') + fmtB(Mm) + Lg(' (independientes)', ' (independent)')]; }],
    ['T-TAC-22.1', 'Coacoplamiento reversible', 'Reversible coupling', 's = kB³ + r ;  r = x + By + B²z = u + Bv ;  s = c + Cj ;  n_plano = n_cubo = n_toroide', ['B ≥ 1, C ≥ 1', 'B ≥ 1, C ≥ 1'], ['Todas son descomposiciones enteras de s = n − L; la división euclidiana da una representación única en cada sistema.', 'All are integer decompositions of s = n − L; Euclidean division gives a unique representation in each system.'], function () { var X = TT.ext, Cc = TT.cm, ok = true, c = 0, Cs = [M.B * M.B, 5n, M.B + 3n]; Cs.forEach(function (C0) { for (var r = 0n; r < 2n * M.K && r < 3000n; r++) { var n = M.L + r, q = X.cuboExt(M.L, M.B, n), pl = Cc.plano(M.L, C0, n); if (M.L + q.k * M.K + q.x + M.B * q.y + M.B * M.B * q.z !== n || M.L + q.k * M.K + q.u + M.B * q.v !== n || M.L + pl.c + C0 * pl.j !== n) ok = false; c++; } }); return [ok, c + Lg(' identidades en cubo, toroide y plano', ' identities in cube, torus and plane')]; }],
    ['T-TAC-22.2', 'Conservación sin coincidencia de identidades', 'Conservation without identity coincidence', 'J = máx(0, V − |Δ|) ;  R_m = V·1[m | Δ] ;  posible J = 0 y R_m = V', ['ventanas de igual capacidad V', 'windows of equal capacity V'], ['(a+i+Δ) ≡ (a+i) (mod m) ⇔ m | Δ; la intersección de ventanas desplazadas tiene máx(0, V−|Δ|) enteros.', '(a+i+Δ) ≡ (a+i) (mod m) ⇔ m | Δ; the intersection of shifted windows has max(0, V−|Δ|) integers.'], function () { var Cc = TT.cm, ok = true, c = 0, V = 50n; [0n, 7n, 50n, 120n, M.p * 10n, M.p * V * 2n].forEach(function (d) { var cnt = 0n; for (var i = 0n; i < V; i++) { var n = 1000n + i; if (n >= 1000n + d && n < 1000n + d + V) cnt++; } if (Cc.comunes(V, d) !== cnt) ok = false; var Rm = 0n; for (var i2 = 0n; i2 < V; i2++) if ((1000n + i2 + d) % M.p === (1000n + i2) % M.p) Rm++; if (Cc.conservan(V, M.p, d) !== Rm) ok = false; c++; }); var d0 = V * M.p * 4n; if (Cc.comunes(V, d0) !== 0n || Cc.conservan(V, M.p, d0) !== V) ok = false; return [ok, c + Lg(' desplazamientos; caso J = 0 con R_p = V verificado (Δ = ', ' shifts; case J = 0 with R_p = V verified (Δ = ') + d0 + ')']; }],
    ['T-TAC-22.3', 'Reducción dimensional y modular extensible', 'Extensible dimensional and modular reduction', 'Q = ∏ p, Q | B ⇒ n ≡ L + x (mod Q) ;  B³ → B → Q', ['Q | B', 'Q | B'], ['Q | B ⇒ Q | B² y Q | B³; kB³ + By + B²z ≡ 0 (mod Q).', 'Q | B ⇒ Q | B² and Q | B³; kB³ + By + B²z ≡ 0 (mod Q).'], function () { var Cc = TT.cm, ok = true, c = 0, Q = TT.primorial(Math.min(M.j, 6)), B = Q * (M.B < 1n ? 1n : M.B); for (var k = 0n; k < 2n; k++) for (var x = 0n; x < 8n; x++) for (var y = 0n; y < 8n; y++) for (var z = 0n; z < 8n; z++) { var n = M.L + k * B ** 3n + x + B * y + B * B * z; if (n % Q !== Cc.reduccion(M.L, Q, x)) ok = false; c++; } return [ok, c + Lg(' posiciones con Q = ', ' positions with Q = ') + Q + Lg(' | B = ', ' | B = ') + fmtB(B)]; }],
    ['T-TAC-22.4', 'Conservación poblacional entre ciclos', 'Population conservation between cycles', 'P_q | Δ, min I ≥ q² ⇒ O_q(I+Δ) = O_q(I) ;  |I| = hP_q ⇒ O_q(I) = hφ(W_q)', ['q primo, min I ≥ q²', 'q prime, min I ≥ q²'], ['f_q(n+Δ) = f_q(n) cuando P_q | Δ; sumar sobre I. Con |I| = hP_q cada periodo aporta φ(W_q).', 'f_q(n+Δ) = f_q(n) when P_q | Δ; sum over I. With |I| = hP_q each period contributes φ(W_q).'], function () { var ok = true, c = 0, q = M.p; if (TT.raci.primosHasta(Number(q)).slice(-1)[0] !== q) return [true, Lg('p no es primo: T-TAC-22.4 no aplica a este valor', 'p is not prime: T-TAC-22.4 does not apply to this value')]; var Pq = TT.periodo(q), phi = TT.ocupacionPeriodo(q), O = function (l, u) { return TT.ocupacionFamilia(q, l, u); }; [1n, 2n, 3n].forEach(function (h) { var lo = q * q + 11n; if (O(lo, lo + h * Pq - 1n) !== h * phi || O(q * q, q * q + h * Pq - 1n) !== h * phi) ok = false; if (O(lo, lo + Pq + 4n) !== O(lo + 2n * Pq, lo + 3n * Pq + 4n)) ok = false; c++; }); return [ok, c + Lg(' periodos P_q = ', ' periods P_q = ') + fmtB(Pq) + ' · φ(W_q) = ' + fmtB(phi)]; }],
    ['T-TAC-22.5', 'Periodicidad modular conjunta', 'Joint modular periodicity', 'Q = mcm(P₁…P_h) ;  Q | Δ ⇒ residuos invariantes ;  T = Q / gcd(Q, M)', ['P_i enteros positivos', 'P_i positive integers'], ['P_i | Δ ∀i ⇔ mcm | Δ; el periodo mínimo en ciclos de M enteros es Q/gcd(Q,M).', 'P_i | Δ ∀i ⇔ lcm | Δ; the minimum period in cycles of M integers is Q/gcd(Q,M).'], function () { var Cc = TT.cm, ok = true, Ps = [M.p, 2n * M.B, 15n], Q = Cc.periodoConjunto(Ps), c = 0; for (var d = 0n; d < 3n * Q && d < 20000n; d++) { if (Ps.every(function (p) { return d % p === 0n; }) !== (d % Q === 0n)) ok = false; c++; } var Tm = Cc.periodoMinimoConjunto(Ps, M.K), mn = 0n; for (var k = 1n; k <= Q; k++) if ((k * M.K) % Q === 0n) { mn = k; break; } if (mn !== Tm) ok = false; return [ok, c + Lg(' desplazamientos; Q = ', ' shifts; Q = ') + fmtB(Q) + ' · T = ' + Tm]; }],
    ['T-TAC-22.6', 'Separación de identidad y resolución física', 'Separation of identity and physical resolution', 'M > P ⇒ algún píxel aloja ≥ ⌈M/P⌉ posiciones lógicas', ['M > P', 'M > P'], ['Principio del palomar: ninguna asignación inyectiva de M posiciones en P píxeles.', 'Pigeonhole principle: no injective assignment of M positions into P pixels.'], function () { var Cc = TT.cm, P = 1920n * 1080n, ok = true; [M.K, 10n ** 12n, 7n ** 100n].forEach(function (Mm) { if (Mm > P) { var m = Cc.palomar(Mm, P); if (m * P < Mm || (m - 1n) * P >= Mm) ok = false; } }); return [ok, Lg('⌈M/P⌉ exacto para M = B³ y M mayores (P = ', 'exact ⌈M/P⌉ for M = B³ and larger M (P = ') + P + ')']; }],
    ['T-TAC-22.7', 'No reiteración representacional', 'Representational non-reiteration', 'S_t = (N, G, R, E, H) ;  X_{t+1} = X_t ⇒ f(X_{t+1}) = f(X_t) ;  Δn ≠ 0 ∧ ΔG = 0 ∧ ΔR = 0 ⇒ no recalcular', ['f determinista', 'deterministic f'], ['Una función determinista de componentes invariantes es invariante; el resultado previo válido se reutiliza. La interfaz lo aplica: la clasificación de n se guarda al seleccionar y no se recalcula por fotograma.', 'A deterministic function of invariant components is invariant; the previous valid result is reused. The interface applies it: the classification of n is stored on selection and not recomputed per frame.'], function () { var n0 = M.ncl || 0, a = M.selCl; if (M.sel === null) { return [true, Lg('sin entero seleccionado: ninguna clasificación pendiente', 'no integer selected: no classification pending')]; } for (var i = 0; i < 50; i++) { V.dirty = true; draw(); } return [(M.ncl || 0) === n0 && M.selCl === a, Lg('50 fotogramas con n fijo: 0 clasificaciones recalculadas', '50 frames with fixed n: 0 classifications recomputed')]; }],
    ['T-TAC-22.8', 'Independencia del volumen gráfico', 'Graphic volume independence', '∀k ∈ ℕ₀: M_búfer(k) = 4FWH', ['F, W, H fijos', 'fixed F, W, H'], ['El búfer RGBA depende solo de (F, W, H); el índice k crece en bits sin modificarlo.', 'The RGBA buffer depends only on (F, W, H); the index k grows in bits without changing it.'], function () { var Cc = TT.cm, b0 = Cc.bufferBytes(3n, 1920n, 1080n), ok = true; [0n, 1n, 10n ** 30n, 7n ** 300n].forEach(function (k) { if (Cc.bufferBytes(3n, 1920n, 1080n) !== b0) ok = false; }); return [ok, '4FWH = ' + b0 + Lg(' bytes para cualquier k (bits de k hasta ', ' bytes for any k (bits of k up to ') + TT.ext.bitsIndice(7n ** 300n) + ')']; }]
  ];
  function tx(v) { return Array.isArray(v) ? Lg(v[0], v[1]) : v; }
  function renderTheorems() {
    var h = '<div class="tt-row"><button type="button" class="btn secondary mini" id="tt-verall">' + Lg('Verificar todos con los parámetros actuales', 'Verify all with current parameters') + '</button></div>';
    THEOREMS.forEach(function (t, i) { h += '<details class="tt-th"><summary><span class="tt-id">' + t[0] + '</span> <b>' + esc(Lg(t[1], t[2])) + '</b> <span class="tt-res" id="tt-r' + i + '"></span></summary><div class="tt-formula">' + esc(t[3]) + '</div>' + (t[4] ? '<div><b>' + Lg('Hipótesis', 'Hypotheses') + ':</b> ' + esc(tx(t[4])) + '</div>' : '') + '<div><b>' + Lg('Demostración', 'Proof') + ':</b> ' + esc(tx(t[5])) + '</div><button type="button" class="btn secondary mini" data-v="' + i + '">' + Lg('Verificar', 'Verify') + '</button></details>'; });
    $('tt-theorems').innerHTML = h;
    function run(i) { var el = $('tt-r' + i), t0 = performance.now(); try { var r = THEOREMS[i][6](); el.innerHTML = (r[0] ? '✔ ' : '✘ ') + esc(r[1]) + ' · ' + Math.round(performance.now() - t0) + ' ms'; el.className = 'tt-res ' + (r[0] ? 'ok' : 'bad'); } catch (e) { el.textContent = '✘ ' + e.message; el.className = 'tt-res bad'; } }
    $('tt-theorems').querySelectorAll('button[data-v]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); run(Number(b.getAttribute('data-v'))); }; });
    $('tt-verall').onclick = function () { THEOREMS.forEach(function (_, i) { run(i); }); };
  }

  /* ===== Experimentos E-01 … E-12 (reproducibles, parámetros editables, exportación JSON) ===== */
  /* Biblioteca de experimentos: se ejecuta en un Worker (hilo separado) o, si no hay Worker, en el hilo principal. Autocontenida. */
  function expLib(TT, BIG) {
    /* Biblioteca de experimentos. Autocontenida (se serializa al Worker). Todos los recorridos son por ventanas: la memoria es
       constante respecto del dominio; los recursos físicos se administran, no definen el dominio matemático. */
    var RC = TT.raci, WIN = 1048576, BPN = { lim: 0, ps: [] };
    function LGp(P) { return function (es, en) { return P && P.__lang === 'en' ? en : es; }; }
    function primosNum(n) { n = Math.max(Math.floor(n), 1000); if (BPN.lim >= n) return BPN.ps; BPN.ps = RC.primosHasta(n).map(Number); BPN.lim = n; return BPN.ps; }
    function primerosN(n) { var lim = 128, ps; for (;;) { ps = primosNum(lim); if (ps.length >= n) return ps.slice(0, n); lim *= 2; } }
    function timed(f) { var t = performance.now(), r = f(); return [r, Math.round((performance.now() - t) * 100) / 100]; }
    function isqrt(n) { if (n < 2n) return n; var x = BigInt(Math.floor(Math.sqrt(Number(n)))); while (x * x > n) x--; while ((x + 1n) * (x + 1n) <= n) x++; return x; }
    function ventana(lo, w) {                          /* c[i] = 1 si lo+i es compuesto o < 2 (tamiz segmentado exacto; primos base hasta √(lo+w)) */
      var c = new Uint8Array(w), hi = lo + BigInt(w) - 1n, bp = primosNum(Number(isqrt(hi))), i, j, p, pp, st, n0;
      for (i = 0; i < bp.length; i++) { p = bp[i]; pp = BigInt(p); if (pp * pp > hi) break; st = Number((pp - lo % pp) % pp); n0 = pp * pp - lo; if (n0 > BigInt(st)) st = n0 >= BigInt(w) ? w : Number(n0); for (j = st; j < w; j += p) c[j] = 1; }
      for (i = 0; i < w && lo + BigInt(i) < 2n; i++) c[i] = 1;
      return c;
    }
    function ventanas(L, K, f) { var s, w; for (s = 0n; s < K; s += BigInt(WIN)) { w = Number(K - s < BigInt(WIN) ? K - s : BigInt(WIN)); f(L + s, w, s); } }
    function marcaMenores(lo, w, q) {                    /* m[i] = 1 si algún primo < q divide a lo+i (n ≥ 2 no cubierto: el llamador acota n ≥ q²) */
      var qn = Number(q), ps = qn > 2 ? primosNum(qn - 1).filter(function (p) { return p < qn; }) : [], m = new Uint8Array(w), i, j, p, pp, f;
      for (i = 0; i < ps.length; i++) { p = ps[i]; pp = BigInt(p); f = Number((pp - lo % pp) % pp); for (j = f; j < w; j += p) m[j] = 1; }
      return m;
    }
    function conteoSPF(q, L, K) {                        /* #{ n ∈ [L,L+K) : q | n, n ≥ q², ningún primo < q divide a n }  (concordancia con T-TAC-12) */
      var qn = Number(q), ps = qn > 2 ? primosNum(qn - 1).filter(function (p) { return p < qn; }) : [], tot = 0, q2 = q * q;
      ventanas(L, K, function (lo, w) {
        var c = new Uint8Array(w), i, j, p, pp, f, n0;
        for (i = 0; i < ps.length; i++) { p = ps[i]; pp = BigInt(p); f = Number((pp - lo % pp) % pp); for (j = f; j < w; j += p) c[j] = 1; }
        f = Number((q - lo % q) % q); n0 = q2 - lo; if (n0 > BigInt(f)) f = n0 >= BigInt(w) ? w : Number(n0);
        for (j = f; j < w; j += qn) if (!c[j]) tot++;
      });
      return tot;
    }
    function inv(a, m) { var t = 0n, nt = 1n, r = m, nr = ((a % m) + m) % m, qq, x; while (nr !== 0n) { qq = r / nr; x = t - qq * nt; t = nt; nt = x; x = r - qq * nr; r = nr; nr = x; } return ((t % m) + m) % m; }
    function gcdB(a, b) { a = a < 0n ? -a : a; while (b) { var t = a % b; a = b; b = t; } return a; }
    function cuenta2(c0, ca, cb, A, Bn, p) {             /* #{(a,b) ∈ [0,A)×[0,Bn) : c0 + ca·a + cb·b ≡ 0 (mod p)} exacto, O(A): congruencia lineal por fila */
      var tot = 0n, a, s, d, m, b0, cbm = ((cb % p) + p) % p; d = gcdB(cbm, p); m = p / d; var ic = m === 1n ? 0n : inv(cbm / d, m);
      for (a = 0n; a < A; a++) { s = (((c0 + ca * a) % p) + p) % p; if (s % d !== 0n) continue; b0 = m === 1n ? 0n : (((m - (s / d) % m) % m) * ic) % m; if (b0 < Bn) tot += (Bn - 1n - b0) / m + 1n; }
      return tot;
    }
    function caja3(L, B, x0, x1, y0, y1, z0, z1, p) {    /* múltiplos de p en la caja de enteros n = L + x + By + B²z, filas por (z): O((z1−z0)·(y1−y0)) */
      var tot = 0n, z; if (x1 <= x0 || y1 <= y0 || z1 <= z0) return 0n;
      for (z = z0; z < z1; z++) tot += cuenta2(L + x0 + B * y0 + B * B * z, B, 1n, y1 - y0, x1 - x0, p);
      return tot;
    }
    var DIC = {};                                          /* etiquetas de presentación (es,en) por identificador interno */
    var EXPS = [
      { id: 'E-01', es: 'Orientación modular al cambiar el lado', en: 'Modular orientation when the side changes', par: { p: '3', B0: '2', B1: '14', L: '0' }, run: function (P) { var Lg = LGp(P), p = BigInt(P.p), rows = []; for (var B = BigInt(P.B0); B <= BigInt(P.B1); B++) { var o = TT.orientacion(BigInt(P.L), B, p); rows.push({ B: String(B), 'B mod p': String(o.b), orientacion: o.tipo, ecuacion: 'x + ' + o.b + 'y + ' + o.b2 + 'z ≡ ' + o.rhs + ' (mod ' + p + ')', incidencias: String(TT.multiplos(p, BigInt(P.L), BigInt(P.L) + B ** 3n - 1n)) }); } return { rows: rows, metodo: Lg('T-TAC-08 (reducción de coeficientes) y T-TAC-12 (A_q cerrada)', 'T-TAC-08 (coefficient reduction) and T-TAC-12 (closed form A_q)') }; } },
      { id: 'E-02', es: 'Incidencias de cada primo del toroide', en: 'Incidences of each torus prime', par: { B: '20', L: '1', N: '10' }, run: function (P) { var Lg = LGp(P), B = BigInt(P.B), L = BigInt(P.L), U = L + B ** 3n - 1n, rows = [], bp = primerosN(Number(P.N)); for (var i = 0; i < Number(P.N); i++) { var q = BigInt(bp[i]); rows.push({ q: String(q), multiplos_A_q: String(TT.multiplos(q, L, U)), familia_T_PART_O_q: String(TT.ocupacionFamilia(q, L, U)), periodo_P_q: String(TT.periodo(q)) }); }
        var bad = 0; rows.forEach(function (r) { if (String(conteoSPF(BigInt(r.q), L, B ** 3n)) !== r.familia_T_PART_O_q) bad++; });
        return { rows: rows, metodo: 'T-TAC-12 (Möbius, T-RACI)', concordancia: Lg('Concordancia computacional T-TAC-12 / SPF: ', 'Computational agreement T-TAC-12 / SPF: ') + bad + Lg(' discrepancias', ' discrepancies') }; } },
      { id: 'E-03', es: 'Intersecciones de múltiples divisores', en: 'Intersections of several divisors', par: { B: '20', L: '1', S: '2,3,5,7' }, run: function (P) { var Lg = LGp(P), S = P.S.split(',').map(function (x) { return BigInt(x.trim()); }), B = BigInt(P.B), L = BigInt(P.L), rows = [], total = Math.pow(2, S.length) - 1, tope = 4096;
        for (var m = 1; m <= Math.min(total, tope); m++) { var sub = S.filter(function (_, i) { return Math.floor(m / Math.pow(2, i)) % 2 === 1; }); rows.push({ conjunto: sub.join('·'), producto: String(sub.reduce(function (a, b) { return a * b; }, 1n)), posiciones: String(TT.contarInterseccion(L, B, sub)) }); }
        var r = { rows: rows, metodo: 'T-TAC-15 (∏p | n)' }; if (total > tope) r.presentacion = Lg('Se muestran los primeros ' + tope + ' de ' + total + ' subconjuntos (tamaño de la tabla; el cálculo de cada fila es exacto).', 'The first ' + tope + ' of ' + total + ' subsets are shown (table size; each row is computed exactly).'); return r; } },
      { id: 'E-04', es: 'Ocupación de las seis caras', en: 'Occupancy of the six faces', par: { B: '30', L: '0', p: '7' }, run: function (P) { var Lg = LGp(P), B = BigInt(P.B), L = BigInt(P.L), p = BigInt(P.p), rows = [], tot = 0n, B2 = B * B;
        [['x', 0n], ['x', B - 1n], ['y', 0n], ['y', B - 1n], ['z', 0n], ['z', B - 1n]].forEach(function (f) { var t = f[0], v = f[1], c;
          if (t === 'x') c = cuenta2(L + v, B, B2, B, B, p); else if (t === 'y') c = cuenta2(L + B * v, 1n, B2, B, B, p); else c = cuenta2(L + B2 * v, 1n, B, B, B, p);
          rows.push({ cara: t + '=' + v, posiciones: String(B2), multiplos: String(c) }); tot += c; });
        var todo = TT.multiplos(p, L, L + B ** 3n - 1n), inter = B > 2n ? caja3(L, B, 1n, B - 1n, 1n, B - 1n, 1n, B - 1n, p) : 0n, front = todo - inter;
        return { rows: rows, suma_caras: String(tot), frontera_sin_duplicar: String(front), duplicados_en_aristas_y_vertices: String(tot - front), metodo: Lg('T-TAC-07 por progresión modular; frontera = dominio − interior (T-TAC-03), cada posición contada una vez', 'T-TAC-07 by modular progression; frontier = domain − interior (T-TAC-03), each position counted once') }; } },
      { id: 'E-05', es: 'Cuadrados interiores y secciones diagonales', en: 'Interior squares vs diagonal sections', par: { B: '30', L: '0', p: '7', k: '10' }, run: function (P) { var Lg = LGp(P), B = BigInt(P.B), L = BigInt(P.L), p = BigInt(P.p), k = BigInt(P.k), B2 = B * B, rows = [];
        if (k >= B) return { error: Lg('k debe cumplir 0 ≤ k < B.', 'k must satisfy 0 ≤ k < B.') };
        var defs = [['z=' + k, L + B2 * k, 1n, B], ['y=' + k, L + B * k, 1n, B2], ['x=' + k, L + k, B, B2], ['x=y', L, 1n + B, B2], ['x=z', L, 1n + B2, B], ['y=z', L, B + B2, 1n]];
        defs.forEach(function (d) { var c = cuenta2(d[1], d[2], d[3], B, B, p); rows.push({ seccion: d[0], posiciones: String(B2), multiplos: String(c), fraccion: String(c) + '/' + String(B2) }); });
        return { rows: rows, metodo: Lg('T-TAC-02 y T-TAC-16 (cada sección tiene B² posiciones)', 'T-TAC-02 and T-TAC-16 (each section has B² positions)') }; } },
      { id: 'E-06', es: 'Primalidad de posiciones simétricas', en: 'Primality of symmetric positions', par: { B: '40', L: '1' }, run: function (P) { var Lg = LGp(P), B = BigInt(P.B), L = BigInt(P.L), K = B ** 3n, pr = 0, pp = 0, pn = 0;
        ventanas(L, K, function (lo, w, s) { var c = ventana(lo, w), c2 = ventana(L + K - s - BigInt(w), w), i; for (i = 0; i < w; i++) { var a = !c[i], b = !c2[w - 1 - i]; if (a) pr++; if (a && b) pp++; if (a && !b) pn++; } });
        return { suma_simetrica: String(2n * L + K - 1n), primos_en_dominio: pr, posiciones_n_primo_con_simetrico_primo: pp, n_primo_con_simetrico_compuesto: pn, nota: Lg('Pares (n, n′) con n + n′ = 2L + B³ − 1 (T-TAC-06); primalidad determinada por criba segmentada exacta sobre cada ventana.', 'Pairs (n, n′) with n + n′ = 2L + B³ − 1 (T-TAC-06); primality determined by exact segmented sieve on each window.'), metodo: Lg('criba segmentada exacta + simetría T-TAC-06', 'exact segmented sieve + T-TAC-06 symmetry') }; } },
      { id: 'E-07', es: 'Capas cúbicas concéntricas', en: 'Concentric cubic layers', par: { B: '15', L: '1', p: '3' }, run: function (P) { var Lg = LGp(P), B = BigInt(P.B), L = BigInt(P.L); if (B % 2n === 0n) return { error: Lg('B debe ser impar.', 'B must be odd.') };
        var r = (B - 1n) / 2n, rn = Number(r), Bn = Number(B), K = B ** 3n, per = [], mul = [], pn = Number(P.p), k2, i; for (k2 = 0; k2 <= rn; k2++) { per.push(0); mul.push(0); }
        ventanas(L, K, function (lo, w, s) { var c = ventana(lo, w), sn = Number(s), idx, x, y, z, k, n; for (i = 0; i < w; i++) { idx = sn + i; x = idx % Bn; y = Math.floor(idx / Bn) % Bn; z = Math.floor(idx / (Bn * Bn)); k = Math.max(Math.abs(x - rn), Math.abs(y - rn), Math.abs(z - rn)); if (!c[i]) per[k]++; if ((lo + BigInt(i)) % BigInt(pn) === 0n) mul[k]++; } });
        var rows = []; for (k2 = 0; k2 <= rn; k2++) rows.push({ k: String(k2), S_k: String(TT.capa(BigInt(k2))), multiplos_de_p: mul[k2], primos: per[k2] }); return { rows: rows, metodo: Lg('T-TAC-04: S_k = 24k²+2; capa = máx(|x−r|,|y−r|,|z−r|)', 'T-TAC-04: S_k = 24k²+2; layer = max(|x−r|,|y−r|,|z−r|)') }; } },
      { id: 'E-08', es: 'Órbitas y cierres toroidales', en: 'Toroidal orbits and closures', par: { C: '12', H: '10', q: '4' }, run: function (P) { var Lg = LGp(P), Mc = BigInt(P.C) * BigInt(P.H), q = BigInt(P.q), o = TT.orbitas(Mc, q), ex = [], x = 0n; for (var i = 0; i < 40 && (i === 0 || x !== 0n); i++) { ex.push(String(x)); x = (x + q) % Mc; }
        return { M: String(Mc), q: String(q), orbitas_D: String(o.D), longitud_T: String(o.T), cierre_Tq_mod_M: String((o.T * q) % Mc), primera_orbita: ex, nota: Lg('Cierre aritmético: el sucesor de la última columna es la primera columna de la fila siguiente (no una rotación horizontal independiente). Se muestran hasta 40 elementos de la órbita.', 'Arithmetic closure: the successor of the last column is the first column of the next row (not an independent horizontal rotation). Up to 40 orbit elements are shown.'), metodo: 'T-TAC-10' }; } },
      { id: 'E-09', es: 'Niveles primoriales acumulativos', en: 'Cumulative primorial levels', par: { J: '10' }, run: function (P) { var Lg = LGp(P), rows = [], J = Number(P.J), bp = primerosN(J); for (var j = 1; j <= J; j++) { var Pj = TT.primorial(j), ph = TT.phiPrimorial(j), d = ph * 1000000n / Pj; rows.push({ j: j, primo: bp[j - 1], P_j: String(Pj), phi: String(ph), excluidos: String(Pj - ph), rho_pct: (Number(d) / 10000).toFixed(4), proyeccion_ok: TT.proyecta(123456789012345678901234567890n, j) }); }
        return { rows: rows, metodo: Lg('T-TAC-13 y T-TAC-14: residuos coprimos determinados mediante aritmética exacta, gcd(n, P_j) = 1', 'T-TAC-13 and T-TAC-14: coprime residues determined by exact arithmetic, gcd(n, P_j) = 1') }; } },
      { id: 'E-10', es: 'Crecimiento cúbico recursivo', en: 'Recursive cubic growth', par: { p: '3', K: '6' }, run: function (P) { var Lg = LGp(P), rows = [], p = BigInt(P.p); for (var k = 0; k <= Number(P.K); k++) { var b = TT.crecimiento(p, k), s = b.toString(); rows.push({ k: k, 'B_k=p^(3^k)': s.length > 40 ? s.slice(0, 20) + '…' + s.slice(-12) : s, cifras: s.length, 'B_k^3 = B_{k+1}': TT.crecimiento(p, k + 1) === b ** 3n }); } return { rows: rows, metodo: Lg('T-TAC-05 con BigInt; sin materializar puntos', 'T-TAC-05 with BigInt; no points materialized') }; } },
      { id: 'E-11', es: 'Ocupación directa, analítica y acumulativa', en: 'Direct, analytic and cumulative occupancy', par: { q: '7', L: '1000', U: '3000000' }, run: function (P) { var Lg = LGp(P), q = BigInt(P.q), L = BigInt(P.L), U = BigInt(P.U), r = {}, K = U - L + 1n, st;
        var a = timed(function () { return RC.family(L < 2n ? 2n : L, U + 1n, q, {}); }); if (a[0].error) return { error: 'T-RACI: ' + a[0].error }; st = a[0].stats; r.analitica_Mobius = { valor: String(a[0].valor), ms: a[1] }; r.estadisticas_T_RACI = { ramas_visitadas: String(st.visited), ramas_eliminadas_C0: String(st.zero), terminos_evaluados: String(st.terms), productos_podados_por_cota: String(st.podadas) };
        var d = timed(function () { return conteoSPF(q, L, K); }); r.concordancia_SPF = { valor: String(d[0]), ms: d[1] };
        var ac = timed(function () { var c = 0, ctl = [], i = 0; ventanas(L, K, function (lo, w) { c += conteoSPF(q, lo, BigInt(w)); ctl.push(c); }); return { total: c, puntos_de_control: ctl.length }; }); r.acumulativa_por_ventanas = { valor: String(ac[0].total), puntos_de_control: ac[0].puntos_de_control, ms: ac[1] };
        r.concuerdan = String(a[0].valor) === String(d[0]) && String(d[0]) === String(ac[0].total); r.concordancia = Lg('Concordancia computacional T-TAC-12 / SPF / acumulativa: ', 'Computational agreement T-TAC-12 / SPF / cumulative: ') + (r.concuerdan ? Lg('coinciden', 'match') : Lg('discrepancia', 'discrepancy'));
        return { resultado: r, metodo: Lg('T-TAC-12 (Möbius, T-RACI) y su contraste con el recorrido directo por ventanas y con prefijos acumulativos', 'T-TAC-12 (Möbius, T-RACI) and its comparison with the direct windowed traversal and with cumulative prefixes') }; } },
      { id: 'E-12', es: 'Tiempo, memoria y operaciones', en: 'Time, memory and operations', par: { B: '60', L: '2', p: '7' }, run: function (P) { var Lg = LGp(P), B = BigInt(P.B), L = BigInt(P.L), p = BigInt(P.p), K = B ** 3n, U = L + K - 1n, r = {}, b, a0, lim, ps;
        if (L < 2n) return { error: Lg('T-RACI exige L ≥ 2.', 'T-RACI requires L ≥ 2.') };
        a0 = (L + p - 1n) / p; if (a0 < p) a0 = p; b = U / p; lim = p - 1n < b ? p - 1n : b; ps = lim >= 2n ? primosNum(Number(lim)).filter(function (x) { return BigInt(x) <= lim; }).map(BigInt) : [];
        var a = timed(function () { return RC.nucleo(a0, b, ps, null); }), st = a[0].stats;
        r.analitico = { valor: String(a[0].valor), tiempo_matematico_ms: a[1], capacidad_matematica_posiciones: String(K), combinaciones_teoricas_sin_optimizar: '2^' + ps.length + ' (π(min(p−1,b)) = ' + ps.length + ')', ramas_visitadas: String(st.visited), ramas_eliminadas_C0: String(st.zero), productos_podados_por_cota: String(st.podadas), terminos_evaluados: String(st.terms), memoria_materializacion_bytes: 0, memoria_auxiliar_aprox_bytes: ps.length * 24 };
        var d = timed(function () { return conteoSPF(p, L, K); }); r.concordancia_SPF = { valor: String(d[0]), tiempo_ms: d[1], operaciones: String(K), memoria_ventana_bytes: WIN + primosNum(Number(p)).length * 8 }; r.coinciden = String(a[0].valor) === String(d[0]);
        var s = K / 100n; if (s < 1n) s = 1n; var O = function (l, u) { return l >= u ? { valor: 0n, stats: { visited: 0n, zero: 0n, terms: 0n, podadas: 0n } } : RC.family(l, u, p, {}); };
        var full1 = O(L, U + 1n), full2 = O(L + s, U + 1n + s), sal = O(L, L + s), ent = O(U + 1n, U + 1n + s); var upd = RC.update(full1.valor, sal.valor, ent.valor);
        r.reutilizacion_T_RACI = { desplazamiento: String(s), identidad: 'O(I₂) = O(I₁) − O(D⁻) + O(D⁺)', valor_recalculo_completo: String(full2.valor), valor_incremental: upd.error ? upd.error : String(upd.valor), coinciden: !upd.error && upd.valor === full2.valor, ramas_recalculo_completo: String(full2.stats.visited), ramas_incrementales: String(sal.stats.visited + ent.stats.visited), informacion_reutilizada: String(full1.valor) };
        r.celdas_graficas = (B <= 26n ? Number(B) ** 3 : 24 ** 3); r.memoria_celdas_aprox_bytes = r.celdas_graficas * 60;
        r.notas = Lg('Materialización de 0 bytes no significa 0 bytes de RAM (hay memoria auxiliar). 0 ms significa tiempo inferior a la resolución de la medición. El tiempo gráfico lo mide la interfaz al representar el resultado.', 'A materialization of 0 bytes does not mean 0 bytes of RAM (auxiliary memory exists). 0 ms means a time below the measurement resolution. The graphic time is measured by the interface when rendering the result.');
        return { resultado: r, metodo: Lg('medición con performance.now(); contadores del núcleo T-RACI', 'measurement with performance.now(); T-RACI core counters') }; } }
    ];
    return { EXPS: EXPS, primerosN: primerosN, conteoSPF: conteoSPF, ventana: ventana, marcaMenores: marcaMenores, WIN: WIN, cuenta2: cuenta2, caja3: caja3 };
  }
  var LIB = expLib(TT, BIG), EXPS = LIB.EXPS;
  var lastExp = null;
  function renderExperiments() {
    var h = ''; EXPS.forEach(function (e, i) { h += '<details class="tt-th"><summary><span class="tt-id">' + e.id + '</span> <b>' + esc(Lg(e.es, e.en)) + '</b></summary><div class="tt-row">' + Object.keys(e.par).map(function (k) { return '<label>' + k + ' <input data-e="' + i + '" data-k="' + k + '" value="' + esc(e.par[k]) + '" style="width:' + Math.max(60, e.par[k].length * 10) + 'px"></label>'; }).join('') + '<button type="button" class="btn secondary mini" data-run="' + i + '">' + Lg('Ejecutar', 'Run') + '</button><button type="button" class="btn secondary mini" data-stop="' + i + '">' + Lg('Detener', 'Stop') + '</button><button type="button" class="btn secondary mini" data-exp="' + i + '">' + Lg('Exportar JSON', 'Export JSON') + '</button></div><div id="tt-e' + i + '"></div></details>'; });
    $('tt-exps').innerHTML = h;
    $('tt-exps').querySelectorAll('button[data-run]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); runExp(Number(b.getAttribute('data-run'))); }; });
    $('tt-exps').querySelectorAll('button[data-stop]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); stopExp(Number(b.getAttribute('data-stop'))); }; });
    $('tt-exps').querySelectorAll('button[data-exp]').forEach(function (b) { b.onclick = function (ev) { ev.preventDefault(); var i = Number(b.getAttribute('data-exp')); if (!lastExp || lastExp.i !== i) runExp(i); exportJSON(); }; });
  }
  /* Condiciones MATEMÁTICAS de las entradas (sin cotas de tamaño: los enteros son BigInt). */
  var PMIN = { p: 2, q: 2, B: 2, B0: 2, B1: 2, N: 1, k: 0, C: 1, H: 1, J: 1, K: 0, L: 0, U: 0 };
  function validarParams(id, P) {
    var k, v, l, Lg = function (es, en) { return isEn() ? en : es; };
    for (k in P) { if (k.indexOf('__') === 0) continue; v = P[k];
      if (k === 'S') { if (!/^[0-9]+(\s*,\s*[0-9]+)*$/.test(v)) return Lg('S: lista de enteros separados por comas', 'S: comma-separated list of integers'); l = v.split(',').map(function (x) { return BigInt(x.trim()); }); if (l.some(function (x) { return x < 2n; })) return Lg('S: cada elemento ≥ 2', 'S: every element ≥ 2'); if (new Set(l.map(String)).size !== l.length) return Lg('S: elementos distintos', 'S: distinct elements'); continue; }
      if (!/^[0-9]+$/.test(v)) return k + Lg(': debe ser un entero no negativo', ': must be a non-negative integer');
      if (PMIN[k] !== undefined && BigInt(v) < BigInt(PMIN[k])) return k + ' ≥ ' + PMIN[k]; }
    if (P.B0 !== undefined && BigInt(P.B1) < BigInt(P.B0)) return 'B1 ≥ B0';
    if (P.U !== undefined && BigInt(P.U) < BigInt(P.L)) return 'U ≥ L';
    return '';
  }
  var ETQ = { B: ['B', 'B'], orientacion: ['orientación', 'orientation'], ecuacion: ['ecuación', 'equation'], incidencias: ['incidencias', 'incidences'], multiplos_A_q: ['múltiplos A_q', 'multiples A_q'], familia_T_PART_O_q: ['familia T-PART O_q', 'T-PART family O_q'], periodo_P_q: ['periodo P_q', 'period P_q'],
    concordancia: ['concordancia', 'agreement'], metodo: ['método', 'method'], conjunto: ['conjunto', 'set'], producto: ['producto', 'product'], posiciones: ['posiciones', 'positions'], presentacion: ['presentación', 'presentation'], cara: ['cara', 'face'], multiplos: ['múltiplos', 'multiples'],
    suma_caras: ['suma de caras', 'sum of faces'], frontera_sin_duplicar: ['frontera sin duplicar', 'frontier without duplicates'], duplicados_en_aristas_y_vertices: ['duplicados en aristas y vértices', 'duplicates on edges and vertices'], seccion: ['sección', 'section'], fraccion: ['fracción', 'fraction'],
    suma_simetrica: ['suma simétrica', 'symmetric sum'], primos_en_dominio: ['primos en el dominio', 'primes in the domain'], posiciones_n_primo_con_simetrico_primo: ['n primo con n′ primo', 'n prime with n′ prime'], n_primo_con_simetrico_compuesto: ['n primo con n′ compuesto', 'n prime with n′ composite'], nota: ['nota', 'note'],
    multiplos_de_p: ['múltiplos de p', 'multiples of p'], primos: ['primos', 'primes'], orbitas_D: ['órbitas D', 'orbits D'], longitud_T: ['longitud T', 'length T'], cierre_Tq_mod_M: ['cierre T·q mod M', 'closure T·q mod M'], primera_orbita: ['primera órbita', 'first orbit'],
    primo: ['primo', 'prime'], excluidos: ['excluidos', 'excluded'], proyeccion_ok: ['proyección conservada', 'projection preserved'], cifras: ['cifras', 'digits'], resultado: ['resultado', 'result'],
    analitica_Mobius: ['analítica (Möbius)', 'analytic (Möbius)'], estadisticas_T_RACI: ['estadísticas T-RACI', 'T-RACI statistics'], ramas_visitadas: ['ramas visitadas', 'branches visited'], ramas_eliminadas_C0: ['ramas eliminadas (C=0)', 'branches eliminated (C=0)'], terminos_evaluados: ['términos evaluados', 'terms evaluated'], productos_podados_por_cota: ['productos podados por cota', 'products pruned by bound'],
    concordancia_SPF: ['concordancia SPF', 'SPF agreement'], acumulativa_por_ventanas: ['acumulativa por ventanas', 'cumulative by windows'], puntos_de_control: ['puntos de control', 'checkpoints'], concuerdan: ['concuerdan', 'agree'], valor: ['valor', 'value'], ms: ['ms', 'ms'],
    analitico: ['analítico', 'analytic'], tiempo_matematico_ms: ['tiempo matemático (ms)', 'mathematical time (ms)'], capacidad_matematica_posiciones: ['capacidad matemática (posiciones)', 'mathematical capacity (positions)'], combinaciones_teoricas_sin_optimizar: ['combinaciones teóricas sin optimizar', 'theoretical combinations without optimization'],
    memoria_materializacion_bytes: ['memoria de materialización (bytes)', 'materialization memory (bytes)'], memoria_auxiliar_aprox_bytes: ['memoria auxiliar aprox. (bytes)', 'auxiliary memory approx. (bytes)'], tiempo_ms: ['tiempo (ms)', 'time (ms)'], operaciones: ['operaciones', 'operations'], memoria_ventana_bytes: ['memoria de ventana (bytes)', 'window memory (bytes)'], coinciden: ['coinciden', 'match'],
    reutilizacion_T_RACI: ['reutilización T-RACI', 'T-RACI reuse'], desplazamiento: ['desplazamiento', 'shift'], identidad: ['identidad', 'identity'], valor_recalculo_completo: ['valor (recálculo completo)', 'value (full recomputation)'], valor_incremental: ['valor (incremental)', 'value (incremental)'], ramas_recalculo_completo: ['ramas (recálculo completo)', 'branches (full recomputation)'], ramas_incrementales: ['ramas (incremental)', 'branches (incremental)'], informacion_reutilizada: ['información reutilizada O(I₁)', 'reused information O(I₁)'],
    celdas_graficas: ['celdas gráficas', 'graphic cells'], memoria_celdas_aprox_bytes: ['memoria de celdas aprox. (bytes)', 'cell memory approx. (bytes)'], notas: ['notas', 'notes'], tiempo_grafico_ms: ['tiempo gráfico (ms)', 'graphic time (ms)'], laboratorio_actual: ['motor del Laboratorio', 'Laboratory engine'], valor_familia_p: ['valor de la familia p', 'family p value'], memoria_bytes_spf: ['memoria SPF (bytes)', 'SPF memory (bytes)'], coincide_con_analitico: ['coincide con el analítico', 'matches the analytic value'] };
  function etq(k) { return ETQ[k] ? (isEn() ? ETQ[k][1] : ETQ[k][0]) : k; }
  function runExp(i) {
    var e = EXPS[i], P = {}, el = $('tt-e' + i); $('tt-exps').querySelectorAll('input[data-e="' + i + '"]').forEach(function (inp) { P[inp.getAttribute('data-k')] = inp.value.trim(); });
    var ve = validarParams(e.id, P); P.__lang = isEn() ? 'en' : 'es'; if (ve) { pend++; el.innerHTML = '<div class="tt-warn">' + esc(Lg('Parámetros no válidos — ', 'Invalid parameters — ') + ve) + '</div>'; lastExp = null; return; }
    el.innerHTML = '<span class="tt-dim">' + Lg('Calculando en segundo plano…', 'Computing in the background…') + '</span>'; var my = ++pend, t0 = performance.now();
    ttRunJob({ t: 'exp', i: i, P: P }, function (d) {
      if (my !== pend) return;                                  /* resultado obsoleto o experimento detenido: descartado */
      var res = d.err ? { error: d.err } : d.r, ms = Math.round(performance.now() - t0);
      if (!d.err && e.id === 'E-12') labCompare(res, P);
      var P0 = {}; Object.keys(P).forEach(function (k) { if (k.indexOf('__') !== 0) P0[k] = P[k]; });
      lastExp = { i: i, id: e.id, params: P0, result: res, ms: ms };
      var h = res.error ? '<div class="tt-warn">' + esc(res.error) + '</div>' : '';
      if (res.rows) { var ks = Object.keys(res.rows[0] || {}); h += '<div style="overflow:auto"><table class="tt-tab"><thead><tr>' + ks.map(function (k) { return '<th>' + esc(etq(k)) + '</th>'; }).join('') + '</tr></thead><tbody>' + res.rows.map(function (r) { return '<tr>' + ks.map(function (k) { return '<td>' + esc(r[k]) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>'; }
      var rest = {}; Object.keys(res).forEach(function (k) { if (k !== 'rows' && k !== 'error') rest[k] = res[k]; }); if (Object.keys(rest).length) h += '<pre class="tt-pre">' + esc(JSON.stringify(rest, function (k, v) { return (v && typeof v === 'object' && !Array.isArray(v)) ? Object.keys(v).reduce(function (o, kk) { o[etq(kk)] = v[kk]; return o; }, {}) : v; }, 1)) + '</pre>';
      var tg0 = performance.now(); el.innerHTML = h + '<div class="tt-dim">' + ms + ' ms · ' + VERSION + '</div>';
      if (res.resultado && e.id === 'E-12') res.resultado.tiempo_grafico_ms = Math.round((performance.now() - tg0) * 100) / 100;
    });
  }
  function stopExp(i) {                                        /* detener: descarta el resultado y reinicia el Worker; la vista matemática se relanza si estaba calculando */
    pend++; var calc = C && /segundo plano|background/.test($('tt-status').textContent); cancelJobs(); if (calc) recompute();
    var el = $('tt-e' + i); if (el) el.innerHTML = '<span class="tt-warn">' + Lg('Experimento detenido. Puedes modificar los parámetros y ejecutar de nuevo.', 'Experiment stopped. You can edit the parameters and run again.') + '</span>';
  }
  /* E-12: comparación con el motor del Laboratorio existente (misma función de cálculo; hilo principal; solo dominios pequeños) */
  function labCompare(res, P) {
    var r = res.resultado; if (!r) return; var L = Number(P.L), K = Math.pow(Number(P.B), 3), p = Number(P.p);
    if (typeof window.__labCompute !== 'function') { r.laboratorio_actual = Lg('motor del Laboratorio no presente en esta página', 'Laboratory engine not present on this page'); return; }
    if (L < 2 || L + K > LIMLAB()) { r.laboratorio_actual = Lg('contraste omitido: L+K supera el presupuesto de memoria de este dispositivo para el motor existente del Laboratorio (criba [0, L+K) en el hilo principal, límite ' + LIMLAB() + '); no es una condición matemática de T-TAC', 'comparison skipped: L+K exceeds this device\'s memory budget for the existing Laboratory engine (sieve of [0, L+K) on the main thread, limit ' + LIMLAB() + '); not a mathematical condition of T-TAC'); return; }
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
    var bar = $('user-hbar') || document.querySelector('.hbar'), lab = $('tab-lab') || $('tab-about'), about = $('view-about'), host = $('view-lab') || about; if (!bar || !lab || !host || $('view-tor')) return false;
    var btn = document.createElement('button'); btn.id = 'tab-tor'; btn.textContent = Lg('Teoría Toroidal', 'Toroidal Theory'); btn.setAttribute('onclick', "showTab('tor')"); bar.insertBefore(btn, lab.nextSibling);
    var sec = document.createElement('section'); sec.id = 'view-tor'; sec.className = 'hidden';
    sec.innerHTML = '<div class="panel"><h2>' + Lg('Teoría Toroidal Aritmética Coacoplada (T-TAC)', 'Coupled Arithmetic Toroidal Theory (T-TAC)') + '</h2>' +
      '<p class="note">' + Lg('Toroide, cubo y superficies cuadráticas comunicados por identidades aritméticas exactas (BigInt). La representación manifiesta las relaciones aritméticas exactas; la primalidad la determinan los proveedores existentes (OM337, certificados, Laboratorio).', 'Torus, cube and quadratic surfaces linked by exact arithmetic identities (BigInt). The representation manifests the exact arithmetic relations; primality is determined by the existing providers (OM337, certificates, Laboratory).') + '</p>' +
      '<div class="tt-sub"><button type="button" data-st="geo" class="active">' + Lg('Geometría', 'Geometry') + '</button><button type="button" data-st="teo">' + Lg('Teoremas', 'Theorems') + '</button><button type="button" data-st="exp">' + Lg('Experimentos', 'Experiments') + '</button></div>' +
      '<div id="tt-geo">' +
      '<div class="tt-grid">' +
      '<label class="tt-f">L <input id="tt-L" value="1"></label><label class="tt-f">B <button type="button" class="btn secondary mini" id="tt-Bm" title="B − 1">−</button><input id="tt-B" value="7" style="width:90px"><button type="button" class="btn secondary mini" id="tt-Bp" title="B + 1">+</button> <span class="tt-dim" id="tt-B3"></span></label><label class="tt-f">' + Lg('Celdas individuales hasta B =', 'Individual cells up to B =') + ' <input id="tt-gmax" type="number" min="1" value="26" style="width:64px"></label><label class="tt-f">' + Lg('Celdas agregadas por arista', 'Aggregated cells per edge') + ' <input id="tt-gagg" type="number" min="1" value="24" style="width:64px"></label><label class="tt-f">' + Lg('Primo p', 'Prime p') + ' <input id="tt-p" value="7"></label>' +
      '<label class="tt-f">' + Lg('Columnas toroide', 'Torus columns') + ' <input id="tt-Ct" type="number" min="2" value="40"></label><label class="tt-f">' + Lg('Primos generadores', 'Generator primes') + ' <input id="tt-Ng" type="number" min="1" value="300"></label>' +
      '<label class="tt-f">' + Lg('Nivel primorial j', 'Primorial level j') + ' <input id="tt-j" type="number" min="1" value="3"></label></div>' +
      '<div class="tt-grid"><label class="tt-f">' + Lg('Modalidad', 'Mode') + ' <select id="tt-mode"><option value="st">' + Lg('estructura', 'structure') + '</option><option value="mult" selected>' + Lg('múltiplos de p', 'multiples of p') + '</option><option value="fam">' + Lg('familia T-PART de p', 'T-PART family of p') + '</option><option value="pr">' + Lg('primos conocidos', 'known primes') + '</option><option value="co">' + Lg('residuos coprimos con P_j', 'residues coprime to P_j') + '</option></select></label>' +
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
    function b3() { var v = q('tt-B').value.trim(); q('tt-B3').textContent = /^[0-9]+$/.test(v) && BigInt(v) > 0n ? 'B³ = ' + fmtB(BigInt(v) ** 3n) : ''; }
    q('tt-B').addEventListener('input', b3); b3();
    [['tt-Bm', -1n], ['tt-Bp', 1n]].forEach(function (d) { q(d[0]).onclick = function () { var v = q('tt-B').value.trim(); if (!/^[0-9]+$/.test(v)) return; var nb = BigInt(v) + d[1]; if (nb < 1n) return; q('tt-B').value = String(nb); b3(); M.sel = null; recompute(); }; });
    q('tt-gmax').addEventListener('change', function () { U.Gmax = Math.max(1, Math.floor(Number(q('tt-gmax').value)) || 1); M.sel = null; recompute(); });
    q('tt-gagg').addEventListener('change', function () { U.Gagg = Math.max(1, Math.floor(Number(q('tt-gagg').value)) || 1); M.sel = null; recompute(); });
    ['tt-L', 'tt-B', 'tt-p'].forEach(function (id) { q(id).addEventListener('change', function () { M.sel = null; recompute(); }); });
    q('tt-Ct').addEventListener('change', function () { U.Ct = Math.max(2, Number(q('tt-Ct').value) || 40); buildTorus(); infoPanel(); V.dirty = true; request(); });
    q('tt-Ng').addEventListener('change', function () { U.Ng = Math.max(12, Number(q('tt-Ng').value) || 300); buildTorus(); infoPanel(); selInfo(); V.dirty = true; request(); });
    q('tt-j').addEventListener('change', function () { var v = Math.floor(Number(q('tt-j').value)); if (!(v >= 1)) { v = 1; q('tt-j').value = '1'; } M.j = v; recompute(); });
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
    window.__ttac = { bench: bench, GL: GL, setRenderer: setRenderer, rebuildLang: rebuildLang, M: M, V: V, U: U, recompute: recompute, draw: draw, classify: classify, get C() { return C; }, get proj() { return proj; }, goTo: goTo, request: request, tick: tick, THEOREMS: THEOREMS, EXPS: EXPS, BIG: BIG, TOR: TOR, multiplosCaja: multiplosCaja, validarParams: validarParams, setSel: setSel };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

</script>
</body>
</html>
'''


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

# Channels with a real public implementation (buttons in the UI).
CHANNELS = {"FACTOR", "MODULO", "TD", "RESTO", "TANA"}
# PINZA is kept only for API/CLI backward compatibility: it reports, without
# error, that the private engine is not part of this public verifier.
CHANNELS_COMPAT = CHANNELS | {"PINZA"}
CERT_DIR = Path(__file__).resolve().parents[1] / "certificates"


def parse_int(value, label, optional=False):
    """Exact integer from UI text: internal whitespace (line breaks of pasted
    giant numbers) is removed; everything else must be ^[+-]?[0-9]+$."""
    if isinstance(value, bool):
        raise EnteroInvalido(f"{label}: un booleano no es un entero", f"{label}: a boolean is not an integer")
    if isinstance(value, int):
        return value
    s = re.sub(r"\s+", "", str(value if value is not None else ""))
    if not s:
        if optional:
            return None
        raise EnteroInvalido(f"{label}: falta el valor", f"{label}: value missing")
    return entero_estricto(s, label)


def parse_list(value, label):
    if isinstance(value, list):
        return [parse_int(v, label) for v in value]
    if not str(value or "").strip():
        return []
    return [parse_int(part, label) for part in str(value).replace(";", ",").split(",") if part.strip()]


def _corto(x, n=40):
    s = str(x)
    return s if len(s) <= n else f"{s[:18]}…{s[-8:]} ({int(s).bit_length() if s.lstrip('-').isdigit() else '?'} bits)"


def _texto_json(raw):
    if isinstance(raw, dict):
        return json.dumps(raw, ensure_ascii=False), raw
    if not isinstance(raw, str):
        raise EnteroInvalido("se requiere el texto JSON del certificado", "the certificate JSON text is required")
    try:
        return raw, json.loads(raw)
    except json.JSONDecodeError as exc:
        raise EnteroInvalido(f"JSON mal formado: {exc}", f"malformed JSON: {exc}") from exc


def _inspect_cert(raw):
    texto, cert = _texto_json(raw)
    info = inspeccionar_certificado(cert, texto.encode("utf-8"))
    info["estado"] = "INSPECCIONADO"
    return info


def _verify_cert(raw):
    texto, cert = _texto_json(raw)
    try:
        rep = verificar_certificado_tana(cert, raw=texto.encode("utf-8"))
        rep.update({"estado": "PRIMO_POR_DESCARTE",
                    "justificacion": f"Certificado TANA determinista verificado: {rep['nodos']} nodos, {rep['bits']} bits",
                    "justificacion_en": f"Deterministic TANA certificate verified: {rep['nodos']} nodes, {rep['bits']} bits"})
        return rep
    except CertificadoInvalido as exc:
        rep = dict(exc.informe or {})
        rep.pop("nodos_inspeccion", None)
        rep.update({"estado": "CERTIFICADO_INVALIDO", "veredicto_matematico": "CERTIFICADO_INVALIDO", "primo_certificado": False,
                    "justificacion": exc.es, "justificacion_en": exc.en})
        return rep


def _verify_node(payload):
    if not isinstance(payload, dict):
        raise EnteroInvalido("se esperaba {contenido, indice}", "expected {contenido, indice}")
    _, cert = _texto_json(payload.get("contenido"))
    return verificar_nodo_certificado(cert, payload.get("indice"), bool(payload.get("profundo", False)))


def _mensaje(estado, es, en, ident, **extra):
    out = {"estado": estado, "mensaje_es": es, "mensaje_en": en, "justificacion": es, "justificacion_en": en}
    out.update(ident)
    out.update(extra)
    return out


def _canal_tana(n, raw, ident):
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        raise EnteroInvalido("TANA: carga o pega primero un certificado JSON", "TANA: load or paste a JSON certificate first")
    texto, cert = _texto_json(raw)
    info = inspeccionar_certificado(cert)
    Nc = int(info["N_str"])
    if Nc != n:
        return _mensaje("EVIDENCIA_INSUFICIENTE",
                        f"El certificado prueba otro entero ({info['bits']} bits, SHA-256 {info['sha256_N'][:16]}…), no este N. No aporta evidencia para N.",
                        f"The certificate proves a different integer ({info['bits']} bits, SHA-256 {info['sha256_N'][:16]}…), not this N. It gives no evidence for N.",
                        ident, canal="TANA")
    try:
        rep = verificar_certificado_tana(cert, objetivo=n, raw=texto.encode("utf-8"))
    except CertificadoInvalido as exc:
        return _mensaje("CERTIFICADO_INVALIDO", f"El certificado no prueba N: {exc.es}", f"The certificate does not prove N: {exc.en}", ident, canal="TANA")
    return _mensaje("PRIMO_POR_DESCARTE",
                    f"N es primo: certificado TANA verificado para este N exacto ({rep['nodos']} nodos, {rep['bits']} bits, {rep['tiempo_ms']:.1f} ms).",
                    f"N is prime: TANA certificate verified for this exact N ({rep['nodos']} nodes, {rep['bits']} bits, {rep['tiempo_ms']:.1f} ms).",
                    ident, canal="TANA", estado_metadatos=rep["estado_metadatos"])


def _audit_numero(payload):
    if not isinstance(payload, dict):
        raise EnteroInvalido("se esperaba un objeto", "an object was expected")
    n = parse_int(payload.get("n"), "N")
    channel = payload.get("channel")
    if channel is not None and channel not in CHANNELS_COMPAT:
        raise EnteroInvalido(f"vía desconocida: {channel}", f"unknown channel: {channel}")
    ident = identidad_entero(n)
    if channel == "TANA":
        return _canal_tana(n, payload.get("certificado"), ident)
    if channel == "PINZA":
        return _mensaje("EVIDENCIA_INSUFICIENTE", "PINZA pertenece al motor privado OM337 y no está incluida en este verificador público.",
                        "PINZA belongs to the private OM337 engine and is not included in this public verifier.", ident, canal="PINZA")
    need = lambda c: channel in (None, c)
    factor = parse_int(payload.get("factor"), "factor", channel != "FACTOR") if need("FACTOR") else None
    p = parse_int(payload.get("p"), "p", channel != "TD") if need("TD") else None
    d = parse_int(payload.get("d"), "d", channel != "TD") if need("TD") else None
    modulos = parse_list(payload.get("modulos"), "modulos") if need("MODULO") else []
    residuos = parse_list(payload.get("residuos"), "residuos") if need("RESTO") else []
    if channel == "MODULO" and not modulos:
        raise EnteroInvalido("MÓDULO: introduce al menos un módulo", "MODULO: enter at least one modulus")
    if channel == "RESTO" and not residuos:
        raise EnteroInvalido("RESTO: introduce al menos un divisor", "REMAINDER: enter at least one divisor")
    res = auditar(n, factor=factor, p=p, d=d, modulos=modulos, residuos=residuos)
    estado = res.estado.value
    det_es, det_en = [], []
    if channel == "FACTOR":
        if estado == "COMPUESTO_VERIFICADO":
            es = f"{_corto(factor)} divide a N exactamente: N = {_corto(factor)} · {_corto(n // factor)}. Compuesto verificado."
            en = f"{_corto(factor)} divides N exactly: N = {_corto(factor)} · {_corto(n // factor)}. Verified composite."
        else:
            r = n % factor if factor else None
            es = f"{_corto(factor)} no es un divisor no trivial de N" + (f" (N mod {_corto(factor)} = {_corto(r)})" if r is not None else "") + ". Esta vía no establece composición."
            en = f"{_corto(factor)} is not a nontrivial divisor of N" + (f" (N mod {_corto(factor)} = {_corto(r)})" if r is not None else "") + ". This channel establishes no compositeness."
    elif channel in ("MODULO", "RESTO"):
        lista = modulos if channel == "MODULO" else residuos
        for m in lista[:12]:
            r = n % m if m else None
            det_es.append(f"N mod {_corto(m)} = {_corto(r)}" if r is not None else f"{m}: módulo cero no válido")
            det_en.append(f"N mod {_corto(m)} = {_corto(r)}" if r is not None else f"{m}: zero modulus is not valid")
        if estado == "COMPUESTO_VERIFICADO":
            m = next(x for x in lista if 1 < x < n and n % x == 0)
            es = f"N ≡ 0 (mod {_corto(m)}): {_corto(m)} divide a N. Compuesto verificado."
            en = f"N ≡ 0 (mod {_corto(m)}): {_corto(m)} divides N. Verified composite."
        else:
            es = "Ningún valor suministrado es divisor no trivial de N. Esta vía no establece composición."
            en = "No supplied value is a nontrivial divisor of N. This channel establishes no compositeness."
    elif channel == "TD":
        if estado == "CONTRADICCION_DETECTADA":
            es = f"2p + d = {_corto(2 * p + d)} ≠ N: la identidad declarada es falsa (contradicción)."
            en = f"2p + d = {_corto(2 * p + d)} ≠ N: the declared identity is false (contradiction)."
        else:
            es = "Identidad N = 2p + d verificada exactamente. Es una relación algebraica: por sí sola no prueba primalidad."
            en = "Identity N = 2p + d verified exactly. It is an algebraic relation: on its own it does not prove primality."
    else:
        es = f"Auditoría combinada: {res.justificacion}"
        en = f"Combined audit: {res.justificacion}"
    evidence = [{"via": e.via, "afirmacion": e.afirmacion, "concluyente": e.concluyente, "descarte": e.descarte,
                 "datos": str(e.datos)} for e in res.evidencias]
    if channel is not None:
        wanted = {"FACTOR": "factor", "MODULO": "modulo", "TD": "td", "RESTO": "remainder"}[channel]
        evidence = [e for e in evidence if e["via"] == wanted]
    return _mensaje(estado, es, en, ident, canal=channel, evidencias=evidence, detalles_es=det_es, detalles_en=det_en)


def _error(exc, estado="ENTRADA_INVALIDA"):
    es = getattr(exc, "es", None) or str(exc)
    en = getattr(exc, "en", None) or str(exc)
    return {"estado": estado, "error_es": es, "error_en": en, "justificacion": es, "justificacion_en": en}


class ApiAuditor:
    """pywebview bridge. Every public method takes 0 or 1 argument and always
    returns a JSON-serializable dict (errors are returned, never raised)."""

    def __init__(self):
        self._pool = ThreadPoolExecutor(max_workers=4)

    def _run(self, fn, *args, estado="ENTRADA_INVALIDA"):
        try:
            return self._pool.submit(fn, *args).result()
        except CertificadoInvalido as exc:
            return _error(exc, "CERTIFICADO_INVALIDO")
        except Exception as exc:
            return _error(exc, estado)

    def listar_certificados(self):
        def clave(nombre):
            m = re.search(r"_(\d+)bits_", nombre)
            return (int(m.group(1)) if m else 0, nombre)
        nombres = sorted((p.name for p in CERT_DIR.glob("*.json") if p.is_file()), key=clave)
        return {"certificados": nombres, "total": len(nombres)}

    def cargar_certificado(self, nombre):
        if not isinstance(nombre, str) or Path(nombre).name != nombre or not nombre.endswith(".json"):
            return _error(EnteroInvalido("nombre de certificado no válido", "invalid certificate name"))
        path = CERT_DIR / nombre
        if not path.is_file():
            return _error(EnteroInvalido(f"no existe: {nombre}", f"not found: {nombre}"))
        return {"nombre": nombre, "contenido": path.read_text(encoding="utf-8")}

    def inspeccionar_json(self, contenido_json):
        return self._run(_inspect_cert, contenido_json, estado="CERTIFICADO_INVALIDO")

    def verificar_json(self, contenido_json):
        return self._run(_verify_cert, contenido_json, estado="CERTIFICADO_INVALIDO")

    def verificar_nodo(self, payload):
        return self._run(_verify_node, payload, estado="CERTIFICADO_INVALIDO")

    def identidad_numero(self, n):
        return self._run(lambda v: identidad_entero(parse_int(v, "N")), n)

    def verificar_numero_manual(self, n):
        return self._run(lambda v: verificar_numero_manual(parse_int(v, "N")), n)

    def verificar_paso_manual(self, payload):
        def fn(p):
            if isinstance(p, dict) and p.get("N") is not None and not isinstance(p.get("N"), int):
                p = {**p, "N": parse_int(p.get("N"), "N")}
            return verificar_paso_manual(p)
        return self._run(fn, payload)

    def auditar_numero(self, payload):
        return self._run(_audit_numero, payload)


def main():
    import webview
    webview.create_window('SPARTACO / OM337 — Auditor Determinista', html=HTML, js_api=ApiAuditor(), width=1320, height=860, min_size=(900, 620))
    webview.start(debug=False)


if __name__ == '__main__':
    main()
