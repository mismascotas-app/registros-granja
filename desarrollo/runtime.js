// ---------- Guardado en el móvil ----------
const CORREO_URL = '__CORREO_URL__';
const NOMBRES = { Bajas: 'Bajas', Movimientos: 'Entradas y salidas', Limpieza: 'Limpieza y plagas', Ambiente: 'Ambiente', Mantenimiento: 'Mantenimiento', Incidencias: 'Incidencias' };
const COLORES = { Bajas: '#a63a1f', Movimientos: '#5b3a86', Limpieza: '#1d5f86', Ambiente: '#0f6e6e', Mantenimiento: '#176b3a', Incidencias: '#8a5a00' };
const DB = {
  recs() { try { return JSON.parse(localStorage.getItem('granja-registros') || '[]'); } catch (e) { return []; } },
  save(a) { try { localStorage.setItem('granja-registros', JSON.stringify(a)); return true; } catch (e) { return false; } }
};
function perfilActual() { try { const v = JSON.parse(localStorage.getItem('granja-perfil') || 'null'); if (v) return v; } catch (e) {} return { esp: 'Porcino', tipo: 'Cebo' }; }
function nuevoId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }
function fechaCorta(iso) { const d = new Date(iso); return d.toLocaleDateString('es-ES', { day: 'numeric', month: 'short' }) + ' · ' + d.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' }); }
let fotosPendientes = [];
let avisoGuardado = '';
function idb() { return new Promise((res, rej) => { const r = indexedDB.open('granja-fotos', 1); r.onupgradeneeded = () => r.result.createObjectStore('f'); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); }); }
async function fotoPut(id, blob) { const db = await idb(); return new Promise((res, rej) => { const tx = db.transaction('f', 'readwrite'); tx.objectStore('f').put(blob, id); tx.oncomplete = res; tx.onerror = () => rej(tx.error); }); }
async function fotoGet(id) { const db = await idb(); return new Promise((res) => { const q = db.transaction('f').objectStore('f').get(id); q.onsuccess = () => res(q.result || null); q.onerror = () => res(null); }); }
async function fotoDel(id) { try { const db = await idb(); db.transaction('f', 'readwrite').objectStore('f').delete(id); } catch (e) {} }
function hacerFoto() {
  return new Promise((res) => {
    const i = document.createElement('input'); i.type = 'file'; i.accept = 'image/*';
    i.onchange = async () => { const f = i.files && i.files[0]; if (!f) return res(null); res(await reducir(f)); };
    i.click();
  });
}
async function reducir(file) {
  try {
    const img = await createImageBitmap(file); const s = Math.min(1, 1400 / Math.max(img.width, img.height));
    const c = document.createElement('canvas'); c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
    c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    return await new Promise((r) => c.toBlob((b) => r(b || file), 'image/jpeg', 0.75));
  } catch (e) { return file; }
}
function guardarRegistro(reg, resumen, extra) {
  const p = perfilActual(), id = nuevoId();
  const r = Object.assign({ id, reg, fecha: new Date().toISOString(), esp: p.esp, tipo: p.tipo, resumen, fotos: fotosPendientes.length }, extra || {});
  const todos = DB.recs(); todos.push(r);
  if (!DB.save(todos)) { avisoGuardado = '⚠ No se ha podido guardar: el móvil no deja más espacio a esta app.'; return null; }
  fotosPendientes.forEach((b, i) => fotoPut(id + '-' + i, b).catch(() => {}));
  fotosPendientes = []; avisoGuardado = '';
  return r;
}
function borrarRegistro(r) { DB.save(DB.recs().filter((x) => x.id !== r.id)); for (let i = 0; i < (r.fotos || 0); i++) fotoDel(r.id + '-' + i); }
function cerrarPendiente(id) { const t = DB.recs(); t.forEach((r) => { if (r.id === id) { r.abierto = false; r.cerrado = new Date().toISOString(); } }); DB.save(t); }

// ---------- Lector de texto en el propio móvil (gratis, Tesseract) ----------
let lector = null;
function cargarScript(src) { return new Promise((res, rej) => { if (window.Tesseract) return res(); const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = () => rej(new Error('sin-internet')); document.head.appendChild(s); }); }
async function leerTexto(blob) {
  if (!lector) lector = (async () => { await cargarScript('https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js'); return Tesseract.createWorker('spa'); })();
  let w; try { w = await lector; } catch (e) { lector = null; throw e; }
  const r = await w.recognize(blob); return (r && r.data && r.data.text) || '';
}
function extraerGuia(texto, s) {
  const T = texto.toUpperCase().replace(/[|]/g, 'I');
  const lineas = T.split(/\n+/);
  const cambios = {}, partes = [];
  const codigo = (x) => x.replace(/\s+/g, '').replace(/O/g, '0');
  const codigos = []; for (const l of lineas) { const re = /E\s?S\s?((?:\d[\s]?){12})/g; let m; while ((m = re.exec(l))) codigos.push({ c: 'ES' + codigo(m[1]), l }); }
  const esRega = (l) => /REGA|EXPLOTACI|ORIGEN|DESTINO|C[ÓO]DIGO/.test(l);
  const regaQ = s.mov === 'Salida' ? /DESTINO/ : /ORIGEN/;
  const regas = codigos.filter((x) => esRega(x.l));
  const rega = (regas.find((x) => regaQ.test(x.l)) || regas[0] || {}).c;
  if (rega && !s.rega) { cambios.rega = rega; partes.push('REGA ' + rega); }
  const mg = T.match(/(?:N[^A-Z0-9\n]{0,3}\s*(?:DE\s*)?GU[IÍ]A|N[º°O*]?\.?\s*(?:DE\s*)?GU[IÍ]A|GU[IÍ]A\s*N[º°O]?\.?|N[º°O]\.?\s*DOCUMENTO|N[º°O]\.?\s*CERTIFICADO)\s*[:.\-]?\s*([A-Z0-9][A-Z0-9\-\/.]{4,})/);
  if (mg && !s.guiaNum) { cambios.guiaNum = mg[1].replace(/[.\-]$/, ''); partes.push('guía ' + cambios.guiaNum); }
  const mf = T.match(/\b(\d{1,2})[\/\-.](\d{1,2})[\/\-.](20\d{2}|\d{2})\b/);
  if (mf) partes.push('fecha ' + mf[1] + '/' + mf[2] + '/' + mf[3]);
  const mn = T.match(/(?:N[^A-Z0-9\n]{0,3}\s*(?:DE\s*)?ANIMALES|N[º°O*]?\.?\s*(?:DE\s*)?ANIMALES|N[ÚU]MERO\s*(?:DE\s*)?ANIMALES|TOTAL\s*(?:DE\s*)?(?:ANIMALES|CABEZAS)|CABEZAS|N[º°O]\.?\s*CABEZAS)\D{0,25}?(\d{1,5})/);
  if (mn && Number(mn[1]) > 0) { cambios.n = Number(mn[1]); partes.push(mn[1] + ' animales'); }
  if (s.esp === 'Bovino') {
    const crot = codigos.filter((x) => !esRega(x.l)).map((x) => x.c).filter((c) => c !== rega);
    const ya = (s.crotal || '').split(/[,\s]+/).filter(Boolean);
    const nuevos = crot.filter((c) => ya.indexOf(c) < 0);
    if (nuevos.length) { cambios.crotal = ya.concat(nuevos).join(', '); partes.push(nuevos.length + (nuevos.length === 1 ? ' crotal' : ' crotales')); }
  }
  if (!s.sitio && s.mov === 'Salida' && /MATADERO/.test(T)) cambios.sitio = 'Matadero';
  const resumen = partes.length ? 'Leído de la foto: ' + partes.join(' · ') + '. Compruébalo y corrige lo que esté mal.' : 'No he encontrado datos claros en la foto. Prueba con otra foto más recta y con luz, o rellénalo a mano.';
  return { cambios, resumen };
}
function extraerLote(texto) {
  const T = texto.toUpperCase();
  const m = T.match(/(?:\bLOTE?\b|\bLOT\b|\bL\.)\s*(?:N[º°O]\.?)?\s*[:#.]?\s*([A-Z0-9][A-Z0-9\-\/]{2,})/);
  return m ? m[1] : '';
}

// ---------- Motor de pantallas ----------
let current = null, inst = null, pending = false;
class DCLogic {
  constructor(p) { this.props = p; }
  setState(o) { this.state = Object.assign({}, this.state, typeof o === 'function' ? o(this.state) : o); if (this === inst && !pending) { pending = true; Promise.resolve().then(() => { pending = false; render(); }); } }
}
/*SCREENS*/
(function () {
  const hoy = new Date();
  const largo = hoy.toLocaleDateString('es-ES', { day: 'numeric', month: 'long' }), corto = hoy.toLocaleDateString('es-ES', { day: 'numeric', month: 'short' });
  for (const k in TPL) TPL[k] = TPL[k].split('18 de diciembre').join(largo).split('18 dic').join(corto);
})();
function key(expr) { const m = /\{\{\s*([\w.]+)\s*\}\}/.exec(expr || ''); return m ? m[1] : null; }
function get(expr, vals, scope) {
  const k = key(expr); if (!k) return undefined; if (k === 'true') return true; if (k === 'false') return false;
  const p = k.split('.'); let v = (p[0] in scope) ? scope[p[0]] : vals[p[0]];
  for (let i = 1; i < p.length && v != null; i++) v = v[p[i]];
  return v;
}
function sub(s, vals, scope) { return s.replace(/\{\{\s*([\w.]+)\s*\}\}/g, (m) => { const v = get(m, vals, scope); return v == null ? '' : String(v); }); }
function esBotonFoto(n) { const t = n.textContent || ''; return !n.hasAttribute('onClick') && !n.hasAttribute('onclick') && /foto/i.test(t); }
function proc(src, dst, vals, scope) {
  for (const n of src.childNodes) {
    if (n.nodeType === 3) { dst.appendChild(document.createTextNode(sub(n.nodeValue, vals, scope))); continue; }
    if (n.nodeType !== 1) continue;
    const tag = n.localName;
    if (tag === 'sc-if') { if (get(n.getAttribute('value'), vals, scope)) proc(n, dst, vals, scope); continue; }
    if (tag === 'sc-for') { const list = get(n.getAttribute('list'), vals, scope) || []; const as = n.getAttribute('as'); list.forEach((it, i) => proc(n, dst, vals, Object.assign({}, scope, { [as]: it, __i: (scope.__i || '') + '.' + i }))); continue; }
    const el = n.namespaceURI === 'http://www.w3.org/2000/svg' ? document.createElementNS(n.namespaceURI, tag) : document.createElement(tag);
    let valueToSet;
    for (const a of n.attributes) {
      const nm = a.name.toLowerCase();
      if (nm === 'onclick') { const f = get(a.value, vals, scope); if (typeof f === 'function') el.addEventListener('click', (e) => { e.preventDefault(); f(e); }); continue; }
      if (nm === 'onchange') { const f = get(a.value, vals, scope); if (typeof f === 'function') el.addEventListener('input', (e) => f(e)); el.setAttribute('data-k', a.value + (scope.__i || '')); continue; }
      if (nm === 'value' && (tag === 'input' || tag === 'textarea')) { valueToSet = sub(a.value, vals, scope); continue; }
      if (nm === 'href' && /\.dc\.html$/.test(a.value)) { const to = a.value.replace('.dc.html', ''); el.setAttribute('href', '#' + to); el.addEventListener('click', (e) => { e.preventDefault(); go(to, true); }); continue; }
      el.setAttribute(a.name, sub(a.value, vals, scope));
    }
    proc(n, el, vals, scope);
    if (tag === 'button' && esBotonFoto(n)) {
      el.addEventListener('click', async (e) => { e.preventDefault(); const b = await hacerFoto(); if (b) { fotosPendientes.push(b); render(); } });
      if (fotosPendientes.length) el.appendChild(document.createTextNode('  ✓ ' + fotosPendientes.length + (fotosPendientes.length === 1 ? ' foto' : ' fotos')));
    }
    if (valueToSet !== undefined) el.value = valueToSet;
    dst.appendChild(el);
  }
}

// ---------- Lo que en la app de verdad cambia respecto a la maqueta ----------
function ajustar(name, v) {
  const s = inst.state;
  if (name === 'Main') {
    const recs = DB.recs(), hoy = new Date().toDateString();
    const n = recs.filter((r) => new Date(r.fecha).toDateString() === hoy).length;
    v.subHist = 'Hoy: ' + n + (n === 1 ? ' apunte' : ' apuntes') + ' · en total: ' + recs.length;
  }
  if (name === 'Movimientos') {
    v.leerGuia = async () => {
      const b = await hacerFoto(); if (!b) return;
      const me = inst; fotosPendientes.push(b);
      me.setState({ fotos: (me.state.fotos || 0) + 1, guia: 'foto', leyendo: true, leidoTxt: '' });
      try {
        const texto = await leerTexto(b); if (inst !== me) return;
        const d = extraerGuia(texto, me.state);
        me.setState(Object.assign(d.cambios, { leyendo: false, leidoTxt: d.resumen }));
      } catch (e) { if (inst === me) me.setState({ leyendo: false, leidoTxt: 'No se ha podido leer la foto. La primera vez hace falta internet. Rellena los datos a mano.' }); }
    };
  }
  if (name === 'Limpieza') {
    try { localStorage.setItem('granja-productos', JSON.stringify(s.prods)); } catch (e) {}
    (v.productos || []).forEach((p) => {
      p.foto2 = async () => {
        const b = await hacerFoto(); if (!b) return; const me = inst; fotosPendientes.push(b);
        const hoy = new Date().toLocaleDateString('es-ES', { day: 'numeric', month: 'short' });
        const pon = (cambios) => { const pr = Object.assign({}, me.state.prods); pr[p.accion] = Object.assign({}, pr[p.accion], cambios); me.setState({ prods: pr }); };
        pon({ f: 'foto del ' + hoy + ' · leyendo el lote…' });
        try { const lote = extraerLote(await leerTexto(b)); if (inst !== me) return; pon(lote ? { l: lote, f: 'foto del ' + hoy + ' · lote leído, compruébalo' } : { f: 'foto del ' + hoy + ' · no he encontrado el lote, escríbelo' }); }
        catch (e) { if (inst === me) pon({ f: 'foto del ' + hoy + ' · escribe el lote a mano' }); }
      };
    });
    v.summary = String(v.summary || '');
  }
  if (name === 'Ambiente') { const f = s.venti === 'Falla' || s.calef === 'Falla' || s.alarma === 'No suena'; v.aviso = f ? 'Queda como pendiente en Mantenimiento hasta que se arregle.' : 'Guardado con fecha y hora.'; }
  if (name === 'Incidencias' && s.est !== 'Sí, ya está') v.aviso = 'Queda como pendiente en Mantenimiento hasta que alguien marque que está arreglado.';
  if (name === 'Ambiente' && s.esp === 'Porcino') {
    const ult = DB.recs().filter((r) => r.reg === 'Ambiente' && r.gases && r.esp === 'Porcino').pop();
    if (!ult) v.gasesNota = 'Todavía no hay ninguna medición apuntada. Se miden una vez al mes.';
    else { const d = Math.floor((Date.now() - new Date(ult.fecha)) / 86400000); v.gasesNota = 'Último control: ' + (d === 0 ? 'hoy' : 'hace ' + d + (d === 1 ? ' día' : ' días')) + (d >= 28 ? '. Toca medirlos este mes.' : '.'); }
  }
  if (name === 'Mantenimiento') {
    const p = perfilActual();
    const abiertos = DB.recs().filter((r) => r.abierto && r.esp === p.esp && r.tipo === p.tipo);
    const r0 = abiertos[abiertos.length - 1];
    v.hayPendiente = !!r0 && !s.saved;
    if (r0) {
      v.pendiente = r0.resumen + ' · ' + fechaCorta(r0.fecha) + (abiertos.length > 1 ? ' (y ' + (abiertos.length - 1) + ' más)' : '');
      v.arreglarPendiente = () => { cerrarPendiente(r0.id); inst.__guardado = true; guardarRegistro('Mantenimiento', 'Arreglado: ' + r0.resumen); inst.setState({ saved: true, texto: 'Arreglado: ' + r0.resumen + '. Queda cerrado.' }); };
    }
  }
  if (name === 'Exportar') {
    if (!s.saved) { inst.__archivo = null; inst.__msg = ''; inst.__aviso = ''; }
    const g = v.guardar;
    v.guardar = () => { g(); if (inst.state.regs.length) prepararExport(); };
    v.listoEnviar = !!inst.__archivo && !inst.__enviando;
    v.enviarTxt = s.dest === 'Descargar' ? 'Descargar el archivo' : (s.dest === 'Enviar por WhatsApp' ? 'Enviar por WhatsApp' : 'Enviar por correo');
    v.enviar = () => enviarArchivo();
    v.summary = inst.__msg || 'Preparando el archivo…';
    v.aviso = inst.__aviso || '';
  }
  if (typeof v.aviso === 'string') v.aviso = v.aviso.replace('con fecha y quién lo apuntó', 'con fecha y hora').replace('con fecha y quién lo hizo', 'con fecha y hora');
  if (NOMBRES[name] && avisoGuardado) v.aviso = avisoGuardado;
  return v;
}
function abiertoDe(name, s, v) {
  if (name === 'Mantenimiento') return s.est === 'Hay que avisar';
  if (name === 'Incidencias') return s.est === 'No, sigue igual';
  if (name === 'Ambiente') return s.venti === 'Falla' || s.calef === 'Falla' || s.alarma === 'No suena';
  return false;
}
function render() {
  const root = document.getElementById('app');
  const act = document.activeElement, k = act && act.getAttribute && act.getAttribute('data-k');
  let sel = null; try { sel = k ? [act.selectionStart, act.selectionEnd] : null; } catch (e) {}
  let vals = ajustar(current, inst.renderVals());
  if (NOMBRES[current]) {
    if (vals.saved && !inst.__guardado) {
      inst.__guardado = true;
      const extra = { abierto: abiertoDe(current, inst.state, vals) };
      if (current === 'Ambiente') extra.gases = !!inst.state.gases;
      guardarRegistro(current, String(vals.summary || ''), extra);
      vals = ajustar(current, inst.renderVals());
    }
    if (!vals.saved) inst.__guardado = false;
  }
  const t = document.createElement('template'); t.innerHTML = TPL[current];
  const frag = document.createDocumentFragment(); proc(t.content, frag, vals, {});
  root.replaceChildren(frag);
  if (k) { const el = root.querySelector('[data-k="' + k + '"]'); if (el) { el.focus({ preventScroll: true }); try { if (sel) el.setSelectionRange(sel[0], sel[1]); } catch (e) {} } }
}
function go(name, push) {
  if (!SCREENS[name]) name = 'Main';
  fotosPendientes = []; avisoGuardado = '';
  current = name; inst = new SCREENS[name]({});
  if (name === 'Limpieza') { try { const p = JSON.parse(localStorage.getItem('granja-productos') || 'null'); if (p) inst.state.prods = p; } catch (e) {} }
  render(); window.scrollTo(0, 0);
  if (push) history.pushState({ s: name }, '', '#' + name); else history.replaceState({ s: name }, '', '#' + name);
}

// ---------- Exportar de verdad ----------
function rangoFechas(s) {
  const n = new Date(); let desde, hasta = new Date(n.getFullYear(), n.getMonth(), n.getDate(), 23, 59, 59);
  if (s.per === 'Este mes') desde = new Date(n.getFullYear(), n.getMonth(), 1);
  else if (s.per === 'Últimos 3 meses') desde = new Date(n.getFullYear(), n.getMonth() - 3, n.getDate());
  else if (s.per === 'Últimos 12 meses') desde = new Date(n.getFullYear() - 1, n.getMonth(), n.getDate());
  else { desde = new Date(s.desde + 'T00:00:00'); hasta = new Date(s.hasta + 'T23:59:59'); }
  return [desde, hasta];
}
function blobADataUrl(b) { return new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result); f.onerror = () => r(null); f.readAsDataURL(b); }); }
async function prepararExport() {
  const me = inst, s = me.state;
  me.__archivo = null; me.__msg = 'Preparando el archivo…'; me.__aviso = ''; render();
  try {
    const todos = ['Bajas', 'Movimientos', 'Limpieza', 'Ambiente', 'Mantenimiento', 'Incidencias'];
    const porNombre = {}; for (const k in NOMBRES) porNombre[NOMBRES[k]] = k;
    const sel = s.regs.indexOf('Todos') >= 0 ? todos : s.regs.map((x) => porNombre[x]).filter(Boolean);
    const [desde, hasta] = rangoFechas(s);
    const recs = DB.recs().filter((r) => sel.indexOf(r.reg) >= 0 && new Date(r.fecha) >= desde && new Date(r.fecha) <= hasta).sort((a, b) => a.fecha < b.fecha ? -1 : 1);
    const p = perfilActual(), fD = (d) => d.toLocaleDateString('es-ES');
    const periodo = fD(desde) + ' – ' + fD(hasta);
    let file;
    if (s.fmt === 'PDF') {
      if (!window.jspdf) throw new Error('sin-libreria');
      const doc = new window.jspdf.jsPDF({ unit: 'mm', format: 'a4' });
      doc.setFontSize(18); doc.text('Registros de la granja', 14, 18);
      doc.setFontSize(11); doc.text(p.esp + ' · ' + p.tipo + '   ·   ' + periodo + '   ·   exportado el ' + new Date().toLocaleString('es-ES'), 14, 26);
      let y = 34;
      for (const reg of sel) {
        const filas = recs.filter((r) => r.reg === reg);
        doc.setFontSize(14); if (y > 260) { doc.addPage(); y = 18; } doc.text(NOMBRES[reg], 14, y);
        doc.autoTable({ startY: y + 3, head: [['Fecha', 'Hora', 'Detalle', 'Fotos']], body: filas.length ? filas.map((r) => { const d = new Date(r.fecha); return [fD(d), d.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' }), r.resumen + (r.abierto ? ' (pendiente)' : ''), r.fotos ? String(r.fotos) : '']; }) : [['', '', 'Sin apuntes en estas fechas', '']],
          styles: { fontSize: 9, cellPadding: 2 }, headStyles: { fillColor: [31, 42, 36] }, columnStyles: { 0: { cellWidth: 22 }, 1: { cellWidth: 14 }, 3: { cellWidth: 12 } }, margin: { left: 14, right: 14 } });
        y = doc.lastAutoTable.finalY + 10;
      }
      if (s.fotos === 'Sí') {
        for (const r of recs) for (let i = 0; i < (r.fotos || 0); i++) {
          const b = await fotoGet(r.id + '-' + i); if (!b) continue; const url = await blobADataUrl(b); if (!url) continue;
          const img = await new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = url; }); if (!img) continue;
          doc.addPage(); doc.setFontSize(10); doc.text(NOMBRES[r.reg] + ' · ' + fechaCorta(r.fecha) + ' · ' + r.resumen.slice(0, 90), 14, 14);
          const w = 182, h = Math.min(260, w * img.height / img.width), ww = h * img.width / img.height;
          doc.addImage(url, 'JPEG', 14, 20, ww, h);
        }
      }
      file = new File([doc.output('blob')], 'registros-granja.pdf', { type: 'application/pdf' });
    } else {
      if (!window.XLSX) throw new Error('sin-libreria');
      const wb = XLSX.utils.book_new();
      for (const reg of sel) {
        const filas = [['Fecha', 'Hora', 'Granja', 'Detalle', 'Pendiente', 'Fotos']].concat(recs.filter((r) => r.reg === reg).map((r) => { const d = new Date(r.fecha); return [fD(d), d.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' }), r.esp + ' · ' + r.tipo, r.resumen, r.abierto ? 'Sí' : '', r.fotos || 0]; }));
        const ws = XLSX.utils.aoa_to_sheet(filas); ws['!cols'] = [{ wch: 11 }, { wch: 7 }, { wch: 16 }, { wch: 90 }, { wch: 10 }, { wch: 6 }];
        XLSX.utils.book_append_sheet(wb, ws, NOMBRES[reg].slice(0, 31));
      }
      const out = XLSX.write(wb, { type: 'array', bookType: 'xlsx' });
      file = new File([out], 'registros-granja.xlsx', { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    }
    me.__archivo = file;
    me.__msg = (s.fmt === 'PDF' ? 'PDF' : 'Excel') + ' preparado: ' + recs.length + (recs.length === 1 ? ' apunte' : ' apuntes') + ', ' + periodo + '.';
    me.__aviso = 'Pulsa el botón verde para ' + (s.dest === 'Descargar' ? 'guardarlo en el móvil.' : 'elegir a quién mandarlo.');
  } catch (e) {
    me.__msg = 'No se ha podido preparar el archivo.';
    me.__aviso = e && e.message === 'sin-libreria' ? 'Hace falta internet la primera vez que se exporta. Conéctate y vuelve a probar.' : 'Error: ' + (e && e.message);
  }
  if (inst === me) render();
}
async function enviarArchivo() {
  const me = inst, s = me.state, file = me.__archivo; if (!file) return;
  let cuerpo = '', asunto = 'Registros de la granja'; try { const rv = me.renderVals(); cuerpo = rv.cuerpoTxt.value; asunto = rv.asunto; } catch (e) {}
  if (s.dest === 'Enviar por correo' && CORREO_URL) {
    if (me.__enviando) return;
    me.__enviando = true; me.__aviso = '⏳ Enviando el correo…'; render();
    try {
      const b64 = (await blobADataUrl(file)).split(',')[1];
      const res = await fetch(CORREO_URL, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify({ para: s.correo.trim(), responder: s.yo.trim(), granja: s.granja.trim(), asunto, cuerpo, ext: file.name.split('.').pop(), archivo: b64 }) });
      const j = await res.json();
      me.__aviso = j.ok ? '✓ Correo enviado a ' + s.correo.trim() + '.' : '⚠ ' + (j.error || 'No se ha podido enviar.');
      if (j.ok) me.__archivo = null;
    } catch (e) { me.__aviso = '⚠ No se ha podido enviar. ¿Hay internet? Vuelve a probar o mándalo por WhatsApp.'; }
    me.__enviando = false; if (inst === me) render(); return;
  }
  if (s.dest !== 'Descargar' && navigator.canShare && navigator.canShare({ files: [file] })) {
    try {
      await navigator.share({ files: [file], title: 'Registros de la granja', text: s.dest === 'Enviar por correo' ? cuerpo : '' });
      me.__aviso = s.dest === 'Enviar por correo' ? 'Se ha abierto el menú de compartir: elige tu app de correo. El texto va dentro.' : 'Se ha abierto el menú de compartir: elige WhatsApp.';
      return render();
    } catch (e) { if (e && e.name === 'AbortError') { me.__aviso = 'No se ha enviado.'; return render(); } }
  }
  const a = document.createElement('a'); a.href = URL.createObjectURL(file); a.download = file.name; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  me.__aviso = s.dest === 'Descargar' ? 'Guardado en Descargas.' : 'Este móvil no deja compartir desde aquí: se ha guardado en Descargas para que lo mandes tú.';
  render();
}

window.addEventListener('popstate', (e) => go((e.state && e.state.s) || 'Main', false));
let first = location.hash.slice(1);
if (!SCREENS[first]) { let hay = false; try { hay = !!localStorage.getItem('granja-perfil'); } catch (e) {} first = hay ? 'Main' : 'Granja'; }
go(first, false);
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});
