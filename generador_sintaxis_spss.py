import sys
import os
import re
import datetime
import unicodedata
from pathlib import Path


def show_dependency_error(message):
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Dependencia requerida", message)
        root.destroy()
    except Exception:
        print(message)
        input("Presione Enter para cerrar...")


try:
    import webview
except Exception:
    show_dependency_error("Falta instalar pywebview.\n\nEjecute:\npython -m pip install pywebview")
    sys.exit(1)

try:
    import pyreadstat
except Exception:
    pyreadstat = None


APP_HTML = r"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Generador de sintaxis SPSS para cuadros estadísticos</title>
<style>
:root{
  --azul:#0F2C52;
  --azul2:#003D6A;
  --azul3:#155A8A;
  --celeste:#EAF3FA;
  --borde:#D9E3EC;
  --texto:#1F2937;
  --gris:#6B7280;
  --fondo:#F4F7FB;
  --blanco:#FFFFFF;
  --verde:#0F766E;
  --rojo:#B42318;
  --sombra:0 10px 24px rgba(15,44,82,.08);
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:Inter,Segoe UI,Arial,sans-serif;background:#F4F7FB;color:var(--texto);overflow:hidden}
.app{height:100vh;display:grid;grid-template-rows:auto auto 1fr auto}
.app.hidden{display:none}
.topbar{padding:11px 24px;background:var(--azul);color:white;position:relative;z-index:5;overflow:hidden}
.topbar::before{display:none}
.topbar::after{display:none}
.topbar-inner{position:relative;z-index:2;display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand{display:flex;align-items:center;gap:12px;min-width:0}
.title-mark{width:4px;height:34px;border-radius:99px;background:#BFD7EA}
.title h1{margin:0;font-size:20px;font-weight:850;letter-spacing:.12px;line-height:1.18;position:relative}
.title h1::after{display:none}
.title p{display:none}
.actions{display:flex;align-items:center;gap:8px}
.btn{border:0;border-radius:999px;padding:9px 16px;font-weight:800;cursor:pointer;transition:.18s opacity,.18s background,.18s border-color;font-size:14px;display:inline-flex;align-items:center;justify-content:center;gap:8px;white-space:nowrap}
.btn:hover{opacity:.92}
.btn:active{opacity:.86}
.btn-primary{background:white;color:var(--azul)}
.btn-blue{background:var(--azul2);color:white}
.btn-green{background:var(--verde);color:white}
.btn-soft{background:rgba(255,255,255,.14);color:white;border:1px solid rgba(255,255,255,.22)}
.btn-light{background:#F3F8FC;color:var(--azul);border:1px solid var(--borde)}
.btn:disabled{opacity:.46;cursor:not-allowed}
.help{width:38px;height:38px;border-radius:50%;font-size:18px;padding:0;background:rgba(255,255,255,.13);color:white;border:1px solid rgba(255,255,255,.24)}
.panel{padding:10px 24px;background:#FFFFFF;border-bottom:1px solid var(--borde);display:grid;grid-template-columns:1.15fr .85fr;gap:10px;align-items:stretch}
.card{background:var(--blanco);border:1px solid var(--borde);border-radius:18px;padding:11px}
.card-title{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:7px}
.card-title strong{font-size:14px;color:var(--azul)}
.badge{font-size:12px;background:var(--celeste);color:var(--azul2);font-weight:800;border-radius:999px;padding:5px 9px}
.controls{display:grid;grid-template-columns:1fr 160px 120px;gap:9px}
.field label{display:block;font-size:11.5px;font-weight:800;color:var(--gris);margin-bottom:5px}
input[type="text"],input[type="number"],select{width:100%;border:1px solid var(--borde);background:white;border-radius:13px;padding:8px 11px;font-size:14px;outline:none;transition:.2s border,.2s box-shadow}
input[type="text"]:focus,input[type="number"]:focus,select:focus{border-color:#77A9D6;box-shadow:0 0 0 4px rgba(0,61,106,.10)}
.filebox{display:flex;align-items:center;justify-content:space-between;gap:12px}
.filemeta{min-width:0}
.filemeta h3{margin:0 0 3px;font-size:14px;color:var(--azul)}
.filemeta p{margin:0;color:var(--gris);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:560px}
.statusline{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.status-pill{border-radius:999px;padding:5px 9px;font-size:11.5px;background:#F3F4F6;color:#374151;font-weight:700}
.workspace{padding:10px 24px;min-height:0;display:grid;grid-template-rows:auto 1fr;gap:8px}
.toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px}
.searchbox{position:relative;flex:1}
.searchbox input{padding-left:42px}
.searchbox span{position:absolute;left:14px;top:50%;transform:translateY(-50%);color:var(--gris)}
.switches{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.checkline{display:inline-flex;align-items:center;gap:8px;font-weight:800;color:var(--azul);font-size:13px;background:white;border:1px solid var(--borde);border-radius:999px;padding:8px 12px}
input[type="checkbox"]{width:18px;height:18px;accent-color:var(--azul2);cursor:pointer}
.tablewrap{background:white;border:1px solid var(--borde);border-radius:20px;box-shadow:var(--sombra);overflow:hidden;min-height:0;display:grid;grid-template-rows:auto 1fr}
.tablehead{padding:8px 14px;border-bottom:1px solid var(--borde);display:flex;align-items:center;justify-content:space-between;gap:10px;background:#FFFFFF}
.tablehead h2{margin:0;color:var(--azul);font-size:15px}
.tablehead p{display:none}
.table-scroll{overflow:auto}
table{width:100%;border-collapse:separate;border-spacing:0;min-width:1120px}
thead th{position:sticky;top:0;z-index:2;background:#F8FAFC;color:#334155;font-size:12px;text-transform:uppercase;letter-spacing:.04em;text-align:left;border-bottom:1px solid var(--borde);padding:9px 9px}
tbody td{border-bottom:1px solid #EEF2F6;padding:8px 9px;vertical-align:middle}
tbody tr:hover{background:#FBFDFF}
.varcell strong{display:block;font-size:13.5px;color:var(--azul);margin-bottom:3px}
.varcell span{display:block;color:var(--gris);font-size:12.5px;line-height:1.32;max-width:360px}
.small-select{min-width:140px}
.group-select{min-width:120px}
.missing-input{width:110px!important}
.disabled-row td:nth-child(n+3){opacity:.52}
.empty{height:100%;display:grid;place-items:center;text-align:center;padding:60px;color:var(--gris)}
.empty-inner{max-width:520px;background:linear-gradient(180deg,#ffffff,#fbfdff);border:1px solid var(--borde);border-radius:24px;padding:32px;box-shadow:0 12px 30px rgba(15,44,82,.06)}
.empty h2{color:var(--azul);margin:0 0 8px;font-size:22px}
.empty p{margin:0;line-height:1.5}
.footer{padding:8px 24px;background:white;border-top:1px solid var(--borde);display:flex;align-items:center;justify-content:space-between;gap:12px}
.note{font-size:12px;color:var(--gris)}
.toast{position:fixed;right:24px;bottom:24px;background:#111827;color:white;padding:14px 16px;border-radius:16px;box-shadow:0 18px 40px rgba(0,0,0,.25);opacity:0;transform:translateY(14px);pointer-events:none;transition:.28s opacity,.28s transform;z-index:50;max-width:460px;font-size:14px;line-height:1.4}
.toast.show{opacity:1;transform:translateY(0)}
.toast.ok{background:#065F46}
.toast.error{background:#991B1B}
.spinner{width:18px;height:18px;border:3px solid rgba(255,255,255,.45);border-top-color:white;border-radius:50%;animation:spin .85s linear infinite;display:none}
.loading .spinner{display:inline-block}
.help-page{display:none;height:100vh;overflow:auto;background:linear-gradient(135deg,#f7fbff 0%,#edf4fb 54%,#ffffff 100%)}
.help-page.show{display:block;animation:fadeIn .18s ease both}
.help-top{padding:18px 28px;background:var(--azul);color:white;position:relative;overflow:hidden}
.help-top::before{display:none}
.help-top-inner{position:relative;z-index:2;display:flex;align-items:flex-start;justify-content:space-between;gap:20px}
.help-top h1{margin:0;font-size:24px;line-height:1.18}
.help-top p{margin:8px 0 0;color:rgba(255,255,255,.76);max-width:820px;line-height:1.5}
.help-content{padding:28px 32px 38px;display:grid;gap:18px;max-width:1180px;margin:0 auto}
.help-section{background:white;border:1px solid var(--borde);border-radius:24px;box-shadow:0 12px 32px rgba(15,44,82,.08);padding:22px}
.help-section h2{margin:0 0 10px;color:var(--azul);font-size:19px}
.help-section p{margin:0 0 10px;color:#374151;line-height:1.58}
.help-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.help-card{background:#F8FAFC;border:1px solid var(--borde);border-radius:18px;padding:16px}
.help-card strong{display:block;color:var(--azul);margin-bottom:7px;font-size:15px}
.help-card p{margin:0;color:#374151;line-height:1.55;font-size:14px}
.help-steps{display:grid;gap:10px;counter-reset:step}
.help-step{display:grid;grid-template-columns:auto 1fr;gap:12px;align-items:flex-start;background:#F8FAFC;border:1px solid var(--borde);border-radius:18px;padding:14px}
.help-step::before{counter-increment:step;content:counter(step);width:30px;height:30px;border-radius:50%;background:var(--azul2);color:white;display:grid;place-items:center;font-weight:850}
.help-step strong{display:block;color:var(--azul);margin-bottom:4px}
.help-step span{display:block;color:#374151;font-size:14px;line-height:1.48}
.code-inline{font-family:Consolas,monospace;background:#EEF5FA;color:var(--azul);padding:2px 6px;border-radius:7px;font-weight:800}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@media(max-width:980px){
  .panel{grid-template-columns:1fr}
  .controls{grid-template-columns:1fr}
  .topbar-inner,.footer,.toolbar,.help-top-inner{align-items:flex-start;flex-direction:column}
  .actions{width:100%;justify-content:flex-start;flex-wrap:wrap}
  .help-grid{grid-template-columns:1fr}
}
</style>
</head>
<body>
<div class="app" id="mainPage">
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <div class="title-mark"></div>
        <div class="title">
          <h1>Generador de sintaxis SPSS para cuadros estadísticos</h1>
          <p>Seleccione variables, defina agrupaciones, configure cruces y genere una sintaxis lista para ejecutar en SPSS.</p>
        </div>
      </div>
      <div class="actions">
        <button class="btn btn-soft help" id="helpBtn">?</button>
      </div>
    </div>
  </header>

  <section class="panel">
    <div class="card">
      <div class="card-title">
        <strong>Archivo importado</strong>
        <span class="badge" id="fileBadge">Sin archivo</span>
      </div>
      <div class="filebox">
        <div class="filemeta">
          <h3 id="fileName">Seleccione un archivo .sav o .zsav</h3>
          <p id="filePath">Las variables aparecerán automáticamente después de importar la base.</p>
          <div class="statusline">
            <span class="status-pill" id="totalVars">0 variables</span>
            <span class="status-pill" id="selectedVars">0 seleccionadas</span>
            <span class="status-pill" id="crossVars">0 cruces</span>
            <span class="status-pill" id="avgVars">0 promedios</span>
          </div>
        </div>
        <button class="btn btn-blue" id="importFileBtn"><span class="spinner"></span><span id="importFileText">Importar archivo SPSS</span></button>
      </div>
    </div>

    <div class="card">
      <div class="card-title">
        <strong>Datos del estudio</strong>
        <span class="badge">Título automático</span>
      </div>
      <div class="controls">
        <div class="field">
          <label>Nombre del proyecto</label>
          <input type="text" id="projectName" placeholder="Ej.: OP ACP">
        </div>
        <div class="field">
          <label>Mes del estudio</label>
          <select id="monthSelect"></select>
        </div>
        <div class="field">
          <label>Año</label>
          <input type="text" id="yearSelect" inputmode="numeric" maxlength="4" pattern="[0-9]*" placeholder="2026">
        </div>
      </div>
    </div>
  </section>

  <main class="workspace">
    <div class="toolbar">
      <div class="searchbox">
        <span>⌕</span>
        <input type="text" id="searchInput" placeholder="Buscar por nombre o etiqueta de variable">
      </div>
      <div class="switches">
        <label class="checkline"><input type="checkbox" id="selectAll" checked> Seleccionar todas</label>
      </div>
    </div>

    <section class="tablewrap">
      <div class="tablehead">
        <div>
          <h2>Variables de la base</h2>
        </div>
        <span class="badge" id="visibleCount">0 visibles</span>
      </div>
      <div class="table-scroll" id="tableArea">
        <div class="empty">
          <div class="empty-inner">
            <h2>Importe una base SPSS para comenzar</h2>
            <p>Después de cargar el archivo, aquí aparecerán las variables disponibles para configurar los cuadros estadísticos.</p>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="note" id="titlePreview">Título: ESTUDIO {Nombre del proyecto} - {Mes} {Año}</div>
    <button class="btn btn-green" id="generateBtn" disabled><span class="spinner"></span><span>Generar sintaxis</span></button>
  </footer>
</div>

<section class="help-page" id="helpPage">
  <div class="help-top">
    <div class="help-top-inner">
      <div>
        <h1>Guía de uso del generador</h1>
        <p>Esta página explica cómo importar la base, seleccionar variables, definir agrupaciones de respuesta múltiple y generar la sintaxis final para cuadros estadísticos en SPSS.</p>
      </div>
      <button class="btn btn-primary" id="backBtn">Volver</button>
    </div>
  </div>
  <div class="help-content">
    <section class="help-section">
      <h2>Flujo general</h2>
      <div class="help-steps">
        <div class="help-step"><div><strong>Importar la base SPSS</strong><span>Use el botón del cuadro “Archivo importado” para cargar un archivo <span class="code-inline">.sav</span> o <span class="code-inline">.zsav</span>. El programa lee nombres y etiquetas de variables.</span></div></div>
        <div class="help-step"><div><strong>Seleccionar variables de fila</strong><span>Las variables marcadas en “Usar” entran en los cuadros. La casilla “Seleccionar todas” permite activar o desactivar la selección completa.</span></div></div>
        <div class="help-step"><div><strong>Elegir variables de cruce</strong><span>Las casillas de “Variable de cruce” definen las columnas de cruce para todos los cuadros. Debe seleccionar al menos una antes de generar la sintaxis.</span></div></div>
        <div class="help-step"><div><strong>Completar el estudio</strong><span>El nombre del proyecto, mes y año se usan para construir el título: <span class="code-inline">ESTUDIO {Nombre del proyecto} - {Mes} {Año}</span>.</span></div></div>
      </div>
    </section>

    <section class="help-section">
      <h2>Diferencia entre MCGROUP y MDGROUP</h2>
      <div class="help-grid">
        <div class="help-card">
          <strong>MCGROUP</strong>
          <p>Se usa cuando varias variables forman un conjunto de respuesta múltiple y SPSS debe leer las categorías contenidas en esas variables. La sintaxis crea un bloque <span class="code-inline">/MCGROUP</span> sin indicar un valor específico de selección. Es útil para variables donde las respuestas están codificadas como categorías dentro de cada campo.</p>
        </div>
        <div class="help-card">
          <strong>MDGROUP</strong>
          <p>Se usa cuando cada variable del conjunto funciona como una marca dicotómica, por ejemplo, una columna por opción de respuesta. En este caso el programa genera <span class="code-inline">/MDGROUP</span> y agrega siempre <span class="code-inline">VALUE=1</span>, de modo que SPSS cuente como selección los casos con valor 1.</p>
        </div>
      </div>
    </section>

    <section class="help-section">
      <h2>Cómo se agrupan las variables</h2>
      <p>Cuando varias variables tienen el mismo “Valor agrupado”, el programa crea un solo bloque <span class="code-inline">MRSETS</span> para ese conjunto. En los cuadros, esas variables individuales se reemplazan por el grupo correspondiente, como <span class="code-inline">$P1</span> o <span class="code-inline">$P2</span>.</p>
      <p>El orden de salida respeta el orden original de la base SPSS. Si un grupo contiene varias variables, el grupo se coloca en la posición donde aparece la primera variable de ese conjunto dentro de la base.</p>
      <p>La etiqueta del grupo se toma de la primera etiqueta disponible dentro del conjunto. Si esa etiqueta contiene <span class="code-inline"> ::</span> o <span class="code-inline">::</span>, el programa elimina esa sección y conserva solamente el texto de la izquierda.</p>
    </section>

    <section class="help-section">
      <h2>Promedios y valores faltantes</h2>
      <p>Al marcar “Promedio”, la variable se incluye en los cuadros de medias. Si se escribe un “Valor faltante”, el programa coloca antes del cuadro un bloque <span class="code-inline">TEMPORARY.</span> y <span class="code-inline">MISSING VALUES</span> para excluir ese valor únicamente en ese cálculo.</p>
    </section>

    <section class="help-section">
      <h2>Archivo generado</h2>
      <p>Al presionar “Generar sintaxis”, el archivo <span class="code-inline">.sps</span> se guarda directamente en la carpeta Descargas del usuario. Si ya existe un archivo con el mismo nombre, se crea una copia con numeración para no reemplazarlo.</p>
    </section>
  </div>
</section>

<div class="toast" id="toast"></div>

<script>
const state={variables:[],groups:["$P1"],file:null,filter:""};
const months=["ENERO","FEBRERO","MARZO","ABRIL","MAYO","JUNIO","JULIO","AGOSTO","SEPTIEMBRE","OCTUBRE","NOVIEMBRE","DICIEMBRE"];
const els={
  mainPage:document.getElementById("mainPage"),
  helpPage:document.getElementById("helpPage"),
  importFileBtn:document.getElementById("importFileBtn"),
  importFileText:document.getElementById("importFileText"),
  helpBtn:document.getElementById("helpBtn"),
  backBtn:document.getElementById("backBtn"),
  fileBadge:document.getElementById("fileBadge"),
  fileName:document.getElementById("fileName"),
  filePath:document.getElementById("filePath"),
  totalVars:document.getElementById("totalVars"),
  selectedVars:document.getElementById("selectedVars"),
  crossVars:document.getElementById("crossVars"),
  avgVars:document.getElementById("avgVars"),
  visibleCount:document.getElementById("visibleCount"),
  tableArea:document.getElementById("tableArea"),
  searchInput:document.getElementById("searchInput"),
  selectAll:document.getElementById("selectAll"),
  projectName:document.getElementById("projectName"),
  monthSelect:document.getElementById("monthSelect"),
  yearSelect:document.getElementById("yearSelect"),
  generateBtn:document.getElementById("generateBtn"),
  titlePreview:document.getElementById("titlePreview"),
  toast:document.getElementById("toast")
};
function initDateControls(){
  months.forEach(m=>{
    const opt=document.createElement("option");
    opt.value=m;
    opt.textContent=m.charAt(0)+m.slice(1).toLowerCase();
    els.monthSelect.appendChild(opt);
  });
  const now=new Date();
  const year=now.getFullYear();
  els.monthSelect.value=months[now.getMonth()];
  els.yearSelect.value=String(year);
}
function showToast(message,type=""){
  els.toast.textContent=message;
  els.toast.className="toast show "+type;
  setTimeout(()=>{els.toast.className="toast"},4200);
}
function escapeHtml(value){
  return String(value??"").replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[m]));
}
function updateTitlePreview(){
  const name=els.projectName.value.trim()||"{Nombre del proyecto}";
  const month=els.monthSelect.value||"{Mes}";
  const year=els.yearSelect.value||"{Año}";
  els.titlePreview.textContent=`Título: ESTUDIO ${name} - ${month} ${year}`;
}
function updateStats(){
  const total=state.variables.length;
  const selected=state.variables.filter(v=>v.include).length;
  const cross=state.variables.filter(v=>v.cross).length;
  const avg=state.variables.filter(v=>v.average&&v.include).length;
  els.totalVars.textContent=`${total} variables`;
  els.selectedVars.textContent=`${selected} seleccionadas`;
  els.crossVars.textContent=`${cross} cruces`;
  els.avgVars.textContent=`${avg} promedios`;
  const visible=filteredVariables();
  els.selectAll.checked=visible.length>0&&visible.every(v=>v.include);
  els.selectAll.indeterminate=visible.length>0&&visible.some(v=>v.include)&&!visible.every(v=>v.include);
  els.generateBtn.disabled=total===0;
}
function filteredVariables(){
  const q=state.filter.trim().toLowerCase();
  if(!q)return state.variables;
  return state.variables.filter(v=>`${v.name} ${v.label}`.toLowerCase().includes(q));
}
function groupOptions(selected){
  let html=state.groups.map(g=>`<option value="${g}" ${g===selected?"selected":""}>${g}</option>`).join("");
  if(state.groups.length<100)html+=`<option value="ADD">Añadir grupo</option>`;
  return html;
}
function emptyContent(){
  return `<div class="empty"><div class="empty-inner"><h2>Importe una base SPSS para comenzar</h2><p>Después de cargar el archivo, aquí aparecerán las variables disponibles para configurar los cuadros estadísticos.</p></div></div>`;
}
function renderTable(){
  if(!state.variables.length){
    els.tableArea.innerHTML=emptyContent();
    els.visibleCount.textContent="0 visibles";
    updateStats();
    return;
  }
  const visible=filteredVariables();
  els.visibleCount.textContent=`${visible.length} visibles`;
  let rows=visible.map(v=>{
    const disabled=!v.include;
    const groupDisabled=disabled||v.groupType==="NONE";
    const avgDisabled=disabled||!v.average;
    return `<tr data-order="${v.order}" class="${disabled?"disabled-row":""}">
      <td><input type="checkbox" class="includeChk" ${v.include?"checked":""}></td>
      <td><input type="checkbox" class="crossChk" ${v.cross?"checked":""}></td>
      <td class="varcell"><strong>${escapeHtml(v.name)}</strong><span>${escapeHtml(v.label||"Sin etiqueta")}</span></td>
      <td>
        <select class="groupType small-select" ${disabled?"disabled":""}>
          <option value="NONE" ${v.groupType==="NONE"?"selected":""}>Sin agrupación</option>
          <option value="MCGROUP" ${v.groupType==="MCGROUP"?"selected":""}>MCGROUP</option>
          <option value="MDGROUP" ${v.groupType==="MDGROUP"?"selected":""}>MDGROUP</option>
        </select>
      </td>
      <td>
        <select class="groupValue group-select" ${groupDisabled?"disabled":""}>${groupOptions(v.groupValue)}</select>
      </td>
      <td><input type="checkbox" class="avgChk" ${v.average?"checked":""} ${disabled?"disabled":""}></td>
      <td><input type="text" class="missingInput missing-input" value="${escapeHtml(v.missingValue)}" ${avgDisabled?"disabled":""}></td>
    </tr>`;
  }).join("");
  els.tableArea.innerHTML=`<table>
    <thead><tr>
      <th style="width:82px">Usar</th>
      <th style="width:140px">Variable de cruce</th>
      <th>Variable y etiqueta</th>
      <th style="width:165px">Agrupación</th>
      <th style="width:155px">Valor agrupado</th>
      <th style="width:110px">Promedio</th>
      <th style="width:135px">Valor faltante</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>`;
  bindRowEvents();
  updateStats();
}
function findByRow(row){
  const order=Number(row.dataset.order);
  return state.variables.find(v=>v.order===order);
}
function bindRowEvents(){
  document.querySelectorAll("tbody tr").forEach(row=>{
    const v=findByRow(row);
    row.querySelector(".includeChk").addEventListener("change",e=>{
      v.include=e.target.checked;
      if(!v.include){
        v.average=false;
      }
      renderTable();
    });
    row.querySelector(".groupType").addEventListener("change",e=>{
      const previous=v.groupType;
      v.groupType=e.target.value;
      if(previous==="NONE"&&v.groupType!=="NONE")v.groupValue="$P1";
      if(v.groupType!=="NONE"&&!v.groupValue)v.groupValue="$P1";
      renderTable();
    });
    row.querySelector(".groupValue").addEventListener("change",e=>{
      if(e.target.value==="ADD"){
        if(state.groups.length>=100){
          showToast("No se pueden añadir más grupos.","error");
          e.target.value=v.groupValue;
          return;
        }
        const next="$P"+(state.groups.length+1);
        state.groups.push(next);
        v.groupValue=next;
        renderTable();
      }else{
        v.groupValue=e.target.value;
      }
    });
    row.querySelector(".avgChk").addEventListener("change",e=>{
      v.average=e.target.checked;
      renderTable();
    });
    row.querySelector(".missingInput").addEventListener("input",e=>{
      v.missingValue=e.target.value;
    });
    row.querySelector(".crossChk").addEventListener("change",e=>{
      v.cross=e.target.checked;
      updateStats();
    });
  });
}
async function importFile(){
  try{
    els.importFileBtn.classList.add("loading");
    els.importFileBtn.disabled=true;
    const result=await window.pywebview.api.import_spss();
    if(result&&result.ok){
      state.file=result.file;
      state.groups=["$P1"];
      state.variables=result.variables.map(v=>({
        order:v.order,
        name:v.name,
        label:v.label||"",
        include:true,
        groupType:"NONE",
        groupValue:"$P1",
        average:false,
        missingValue:"",
        cross:false
      }));
      els.fileBadge.textContent="Archivo cargado";
      els.fileName.textContent=result.file_name;
      els.filePath.textContent=result.file_path;
      els.importFileText.textContent="Importar archivo SPSS";
      showToast(`Se importaron ${state.variables.length} variables.`,"ok");
      renderTable();
    }else if(result&&!result.cancelled){
      showToast(result.message||"No se pudo importar el archivo.","error");
    }
  }catch(err){
    showToast("Error al importar el archivo: "+err,"error");
  }finally{
    els.importFileBtn.classList.remove("loading");
    els.importFileBtn.disabled=false;
  }
}
function payload(){
  return {
    projectName:els.projectName.value.trim(),
    month:els.monthSelect.value,
    year:els.yearSelect.value,
    rows:state.variables
  };
}
async function generateSyntax(){
  try{
    els.generateBtn.classList.add("loading");
    els.generateBtn.disabled=true;
    const result=await window.pywebview.api.generate_syntax(payload());
    if(result&&result.ok){
      showToast(`Sintaxis generada: ${result.path}`,"ok");
    }else{
      showToast(result.message||"No se pudo generar la sintaxis.","error");
    }
  }catch(err){
    showToast("Error al generar sintaxis: "+err,"error");
  }finally{
    els.generateBtn.classList.remove("loading");
    els.generateBtn.disabled=state.variables.length===0;
  }
}
els.importFileBtn.addEventListener("click",importFile);
els.generateBtn.addEventListener("click",generateSyntax);
els.searchInput.addEventListener("input",e=>{state.filter=e.target.value;renderTable();});
els.selectAll.addEventListener("change",e=>{filteredVariables().forEach(v=>{v.include=e.target.checked;if(!e.target.checked)v.average=false;});renderTable();});
els.projectName.addEventListener("input",updateTitlePreview);
els.monthSelect.addEventListener("change",updateTitlePreview);
els.yearSelect.addEventListener("input",updateTitlePreview);
els.helpBtn.addEventListener("click",()=>{els.mainPage.classList.add("hidden");els.helpPage.classList.add("show");});
els.backBtn.addEventListener("click",()=>{els.helpPage.classList.remove("show");els.mainPage.classList.remove("hidden");});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&els.helpPage.classList.contains("show")){els.helpPage.classList.remove("show");els.mainPage.classList.remove("hidden");}});
initDateControls();
updateTitlePreview();
updateStats();
</script>
</body>
</html>
"""



def repair_spanish_encoding(value):
    if value is None:
        return ""
    text = str(value).strip().rstrip("\x00")
    if not text:
        return ""
    def badness(s):
        markers = ["Ã", "Â", "â", "�", "Ð", "ð", "¤", "ƒ", "„", "œ", "€", "˜"]
        return sum(s.count(m) for m in markers) * 10 + s.count("?")
    candidates = [text]
    for enc in ("latin-1", "cp1252"):
        current = text
        for _ in range(2):
            try:
                current = current.encode(enc).decode("utf-8")
                candidates.append(current)
            except Exception:
                break
    return min(candidates, key=lambda s: (badness(s), abs(len(s) - len(text)))).strip().rstrip("\x00")


def decode_spss_bytes(value, encoding=None):
    if value is None:
        return ""
    if isinstance(value, str):
        return repair_spanish_encoding(value)
    raw = bytes(value).rstrip(b"\x00")
    candidates = []
    if encoding:
        candidates.append(encoding)
    candidates.extend(["utf-8", "cp1252", "latin-1"])
    for enc in candidates:
        try:
            return repair_spanish_encoding(raw.decode(enc))
        except Exception:
            pass
    return repair_spanish_encoding(raw.decode("latin-1", errors="replace"))


def read_spss_variables(path):
    path = Path(path)
    if path.suffix.lower() == ".sav":
        try:
            return read_sav_metadata_binary(path)
        except Exception:
            if pyreadstat is None:
                raise
    if pyreadstat is None:
        if path.suffix.lower() == ".zsav":
            raise RuntimeError("Los archivos .zsav requieren pyreadstat. Instale pyreadstat o guarde la base como .sav.")
        raise RuntimeError("No se pudo leer la estructura del archivo .sav. Instale pyreadstat como respaldo.")
    try:
        data, meta = pyreadstat.read_sav(str(path), metadataonly=True, user_missing=True, output_format="dict")
    except TypeError:
        data, meta = pyreadstat.read_sav(str(path), metadataonly=True, user_missing=True)
    names = list(getattr(meta, "column_names", []) or [])
    labels = list(getattr(meta, "column_labels", []) or [])
    variables = []
    for i, name in enumerate(names):
        label = labels[i] if i < len(labels) and labels[i] is not None else ""
        variables.append({"order": i, "name": repair_spanish_encoding(name), "label": repair_spanish_encoding(label)})
    if not variables:
        raise RuntimeError("No se encontraron variables en el archivo seleccionado.")
    return variables


def read_sav_metadata_binary(path):
    with open(path, "rb") as f:
        header = f.read(176)
        if len(header) < 176 or header[:4] not in {b"$FL2", b"$FL3"}:
            raise RuntimeError("El archivo no parece ser un .sav válido.")
        le_layout = int.from_bytes(header[64:68], "little", signed=True)
        be_layout = int.from_bytes(header[64:68], "big", signed=True)
        endian = "little" if le_layout in {2, 3} else "big" if be_layout in {2, 3} else "little"
        variables = []
        encoding = None
        long_names = {}
        def read_int():
            b = f.read(4)
            if len(b) < 4:
                raise EOFError
            return int.from_bytes(b, endian, signed=True)
        def read_bytes(n):
            b = f.read(n)
            if len(b) < n:
                raise EOFError
            return b
        while True:
            try:
                rec_type = read_int()
            except EOFError:
                break
            if rec_type == 999:
                break
            if rec_type == 2:
                var_type = read_int()
                has_label = read_int()
                n_missing = read_int()
                read_int()
                read_int()
                short_name = read_bytes(8).rstrip(b"\x00 ")
                label_bytes = b""
                if has_label:
                    label_len = read_int()
                    label_bytes = read_bytes(label_len)
                    padding = (4 - (label_len % 4)) % 4
                    if padding:
                        read_bytes(padding)
                missing_count = abs(int(n_missing))
                if missing_count:
                    read_bytes(missing_count * 8)
                if var_type != -1:
                    variables.append({"short": short_name, "label_bytes": label_bytes})
            elif rec_type == 3:
                n_labels = read_int()
                for _ in range(n_labels):
                    read_bytes(8)
                    label_len = read_bytes(1)[0]
                    read_bytes(label_len)
                    padding = (8 - ((label_len + 1) % 8)) % 8
                    if padding:
                        read_bytes(padding)
            elif rec_type == 4:
                n_vars = read_int()
                if n_vars:
                    read_bytes(n_vars * 4)
            elif rec_type == 6:
                n_lines = read_int()
                if n_lines:
                    read_bytes(n_lines * 80)
            elif rec_type == 7:
                subtype = read_int()
                size = read_int()
                count = read_int()
                data = read_bytes(size * count) if size and count else b""
                if subtype == 20:
                    enc = decode_spss_bytes(data).strip()
                    if enc:
                        aliases = {"windows-1252":"cp1252", "iso-8859-1":"latin-1", "utf8":"utf-8"}
                        encoding = aliases.get(enc.lower(), enc)
                elif subtype == 13:
                    text = decode_spss_bytes(data, encoding)
                    for part in re.split(r"[\t\r\n]+", text):
                        part = part.strip()
                        if "=" in part:
                            short, long = part.split("=", 1)
                            short = short.strip().upper()
                            long = long.strip()
                            if short and long:
                                long_names[short] = long
            else:
                raise RuntimeError("Formato interno de SPSS no reconocido en el diccionario del archivo.")
    result = []
    for i, item in enumerate(variables):
        short = decode_spss_bytes(item["short"], encoding)
        name = long_names.get(short.upper(), short)
        label = decode_spss_bytes(item["label_bytes"], encoding)
        result.append({"order": i, "name": name, "label": label})
    if not result:
        raise RuntimeError("No se encontraron variables en el archivo seleccionado.")
    return result

def clean_label(value, fallback):
    text = repair_spanish_encoding(value)
    if not text:
        text = repair_spanish_encoding(fallback)
    if " ::" in text:
        text = text.split(" ::", 1)[0].strip()
    elif "::" in text:
        text = text.split("::", 1)[0].strip()
    return text


def escape_spss(value):
    return repair_spanish_encoding(value).replace("'", "''").strip()


def unique_preserve(values):
    seen = set()
    result = []
    for value in values:
        if value not in seen:
            result.append(value)
            seen.add(value)
    return result


def safe_filename(value):
    text = unicodedata.normalize("NFKD", str(value or "sintaxis")).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r'[\\/:*?"<>|]+', " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text or "sintaxis"


def month_short(value):
    mapping = {
        "ENERO": "Ene",
        "FEBRERO": "Feb",
        "MARZO": "Mar",
        "ABRIL": "Abr",
        "MAYO": "May",
        "JUNIO": "Jun",
        "JULIO": "Jul",
        "AGOSTO": "Ago",
        "SEPTIEMBRE": "Sep",
        "OCTUBRE": "Oct",
        "NOVIEMBRE": "Nov",
        "DICIEMBRE": "Dic"
    }
    return mapping.get(str(value or "").strip().upper(), safe_filename(value)[:3].title())


def year_short(value):
    digits = re.sub(r"\D", "", str(value or ""))
    if len(digits) >= 2:
        return digits[-2:]
    return digits or "00"


def downloads_folder():
    folder = Path.home() / "Downloads"
    if folder.exists():
        return folder
    return Path.home()


def available_path(folder, base_name):
    path = folder / base_name
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    i = 1
    while True:
        candidate = folder / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def make_table_block(chunk, table_num, cross_vars, title):
    table_vars = " + ".join(f"{v}[C] [COLPCT.COUNT PCT40.1, TOTALS[UCOUNT'']]" for v in chunk)
    all_vlabels = " ".join(unique_preserve(cross_vars + chunk))
    row_cat_vars = " ".join(chunk)
    by_vars = " + ".join(cross_vars)
    return (
        "CTABLES\n"
        "  /FORMAT EMPTY=BLANK\n"
        f"  /VLABELS VARIABLES={all_vlabels} DISPLAY=LABEL\n"
        f"  /TABLE {table_vars}\n"
        f"  By {by_vars}\n"
        "  /CATEGORIES VARIABLES= ALL ORDER=A KEY=VALUE EMPTY=EXCLUDE\n"
        f"  /CATEGORIES VAR={row_cat_vars} TOTAL=yes POSITION= AFTER LABEL='Base'\n"
        "  /SLABELS POSITION=ROW\n"
        "  /TITLES\n"
        f"     TITLE=' {escape_spss(title)} ' 'CUADRO #{table_num} '\n"
        "  /CRITERIA CILEVEL=95\n"
        "  /COMPARETEST TYPE=PROP ALPHA=0.05 ADJUST=BONFERRONI ORIGIN=COLUMN INCLUDEMRSETS=YES CATEGORIES=ALLVISIBLE MERGE=NO SHOWSIG=NO.\n"
        "\n"
    )


def make_missing_block(chunk):
    by_value = {}
    for item in chunk:
        value = str(item.get("missingValue", "")).strip()
        if value:
            by_value.setdefault(value, []).append(item["name"])
    if not by_value:
        return ""
    lines = ["TEMPORARY."]
    for value, vars_for_value in by_value.items():
        lines.append(f"MISSING VALUES {' '.join(vars_for_value)} ({value}).")
    return "\n".join(lines) + "\n"


def make_average_table_block(chunk, table_num, cross_vars, title):
    table_vars = " + ".join(f"{item['name']}[S] [MEAN F40.1]" for item in chunk)
    names = [item["name"] for item in chunk]
    all_vlabels = " ".join(unique_preserve(cross_vars + names))
    by_vars = " + ".join(cross_vars)
    return (
        f"{make_missing_block(chunk)}"
        "CTABLES\n"
        "  /FORMAT EMPTY=BLANK\n"
        f"  /VLABELS VARIABLES={all_vlabels} DISPLAY=LABEL\n"
        f"  /TABLE {table_vars}\n"
        f"  By {by_vars}\n"
        "  /CATEGORIES VARIABLES= ALL ORDER=A KEY=VALUE EMPTY=EXCLUDE\n"
        "  /SLABELS POSITION=ROW\n"
        "  /TITLES\n"
        f"     TITLE=' {escape_spss(title)} ' 'CUADRO DE PROMEDIOS #{table_num} '\n"
        "  /CRITERIA CILEVEL=95.\n"
        "\n"
    )


class App:
    def __init__(self):
        self.last_file = None

    def import_spss(self):
        try:
            file_types = ("Archivos SPSS (*.sav;*.zsav)", "Todos los archivos (*.*)")
            result = webview.windows[0].create_file_dialog(webview.OPEN_DIALOG, allow_multiple=False, file_types=file_types)
            if not result:
                return {"ok": False, "cancelled": True}
            path = Path(result[0])
            if path.suffix.lower() not in {".sav", ".zsav"}:
                return {"ok": False, "message": "Seleccione un archivo con extensión .sav o .zsav."}
            variables = read_spss_variables(path)
            self.last_file = str(path)
            return {
                "ok": True,
                "file": str(path),
                "file_name": path.name,
                "file_path": str(path),
                "variables": variables
            }
        except Exception as exc:
            return {"ok": False, "message": f"No se pudo leer el archivo SPSS: {exc}"}

    def generate_syntax(self, payload):
        try:
            project = str(payload.get("projectName", "")).strip()
            month = str(payload.get("month", "")).strip()
            year = str(payload.get("year", "")).strip()
            rows = payload.get("rows", [])
            if not project:
                return {"ok": False, "message": "Ingrese el nombre del proyecto."}
            if not month or not year:
                return {"ok": False, "message": "Seleccione mes y año del estudio."}
            cross_vars = [r["name"] for r in rows if r.get("cross")]
            cross_vars = unique_preserve(cross_vars)
            if not cross_vars:
                return {"ok": False, "message": "Debe seleccionar al menos una variable de cruce."}
            selected = [r for r in rows if r.get("include")]
            if not selected:
                return {"ok": False, "message": "Debe seleccionar al menos una variable para los cuadros."}
            selected.sort(key=lambda r: int(r.get("order", 0)))
            groups = {}
            for r in selected:
                group_type = r.get("groupType", "NONE")
                group_value = r.get("groupValue", "")
                if group_type in {"MCGROUP", "MDGROUP"}:
                    if not re.fullmatch(r"\$P([1-9][0-9]?|100)", group_value or ""):
                        return {"ok": False, "message": f"El valor agrupado de {r.get('name')} no es válido."}
                    if group_value not in groups:
                        groups[group_value] = {
                            "type": group_type,
                            "vars": [],
                            "first_order": int(r.get("order", 0)),
                            "label": clean_label(r.get("label", ""), r.get("name", ""))
                        }
                    if groups[group_value]["type"] != group_type:
                        return {"ok": False, "message": f"El grupo {group_value} mezcla MCGROUP y MDGROUP. Use un solo tipo de agrupación por grupo."}
                    groups[group_value]["vars"].append(r["name"])
            mr_lines = []
            for group_value, info in sorted(groups.items(), key=lambda item: item[1]["first_order"]):
                vars_str = " ".join(info["vars"])
                label = escape_spss(info["label"])
                if info["type"] == "MDGROUP":
                    mr_lines.extend([
                        "MRSETS",
                        f"  /MDGROUP NAME={group_value} LABEL=' {label} '",
                        f"   VARIABLES= {vars_str} VALUE=1.",
                        ""
                    ])
                else:
                    mr_lines.extend([
                        "MRSETS",
                        f"  /MCGROUP NAME={group_value} LABEL=' {label} '",
                        f"   VARIABLES= {vars_str}.",
                        ""
                    ])
            row_variables = []
            emitted_groups = set()
            for r in selected:
                group_type = r.get("groupType", "NONE")
                group_value = r.get("groupValue", "")
                if group_type in {"MCGROUP", "MDGROUP"} and group_value in groups:
                    if group_value not in emitted_groups:
                        row_variables.append(group_value)
                        emitted_groups.add(group_value)
                else:
                    row_variables.append(r["name"])
            title = f"ESTUDIO {project} - {month} {year}"
            ct_lines = []
            table_num = 1

            for i in range(0, len(row_variables), 1):
                chunk = row_variables[i:i + 1]
                ct_lines.append(make_table_block(chunk, table_num, cross_vars, title))
                table_num += 1

            average_rows = [r for r in selected if r.get("average")]
            avg_table_num = 1

            for i in range(0, len(average_rows), 8):
                chunk = average_rows[i:i + 8]
                ct_lines.append(make_average_table_block(chunk, avg_table_num, cross_vars, title))
                avg_table_num += 1
            output = ""
            if mr_lines:
                output += "\n".join(mr_lines)
                if not output.endswith("\n"):
                    output += "\n"
            output += "\n".join(ct_lines)
            folder = downloads_folder()
            file_name = f"Sintaxis Cuadros {safe_filename(project)} - {month_short(month)}{year_short(year)}.sps"
            path = available_path(folder, file_name)
            path.write_text(output, encoding="utf-8-sig")
            return {
                "ok": True,
                "path": str(path),
                "tables": table_num - 1,
                "average_tables": avg_table_num - 1,
                "groups": len(groups)
            }
        except Exception as exc:
            return {"ok": False, "message": f"No se pudo generar la sintaxis: {exc}"}


if __name__ == "__main__":
    api = App()
    window = webview.create_window(
        "Generador de sintaxis SPSS para cuadros estadísticos",
        html=APP_HTML,
        js_api=api,
        width=1280,
        height=820,
        min_size=(1100, 720)
    )
    def maximize_window(win):
        try:
            win.maximize()
        except Exception:
            pass
    webview.start(maximize_window, window, debug=False)
