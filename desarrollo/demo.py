import re, json, sys
D = 'C:/Users/quiqu/AppData/Local/Temp/claude/s/425550053111/scratchpad/canvas/project/'
OUT = sys.argv[1]
names = ['Granja', 'Main', 'Bajas', 'Movimientos', 'Limpieza', 'Ambiente', 'Mantenimiento', 'Incidencias', 'Exportar']
tpls, comps = {}, []
for n in names:
    t = open(D + n + '.dc.html', encoding='utf-8').read()
    m = t.split('<x-dc>')[1].split('</x-dc>')[0]
    m = re.sub(r'<helmet>[\s\S]*?</helmet>', '', m).strip()
    m = m.replace('width: 390px;', 'width: 100%; max-width: 480px; margin: 0 auto;', 1).replace('min-height: 844px;', 'min-height: 100vh; min-height: 100dvh;', 1)
    tpls[n] = m
    js = re.search(r'data-dc-script[^>]*>([\s\S]*?)</script>', t).group(1)
    comps.append('"' + n + '": (function (DCLogic) {\n' + js + '\nreturn Component;\n})(DCLogic)')
html = r'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#1f2a24">
<title>Registros de granja · demo</title>
<meta name="claude:search" content="Prueba en el móvil de una app para apuntar los registros diarios de una granja de porcino, vacuno u ovino: bajas y sacrificios, entradas y salidas, limpieza y plagas, ambiente, mantenimiento e incidencias. Casi todo se rellena tocando botones grandes y se puede exportar en PDF o Excel. Parecido a un cuaderno de explotación ganadera digital.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<style>
html,body{margin:0;background:#f4f1e8}
a{color:#ffffff;text-decoration:none}
button,input,textarea{font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
button:active{transform:scale(0.98)}
input,textarea{cursor:text}
</style>
</head>
<body>
<div id="app"></div>
<script>
(function () { try { localStorage.setItem('__t', '1'); localStorage.removeItem('__t'); } catch (e) { const m = {}; try { Object.defineProperty(window, 'localStorage', { configurable: true, value: { getItem: (k) => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: (k) => { delete m[k]; } } }); } catch (e2) {} } })();
const TPL = ''' + json.dumps(tpls, ensure_ascii=False).replace('</', '<\\/') + r''';
let current = null, inst = null, pending = false;
class DCLogic {
  constructor(p) { this.props = p; }
  setState(o) { this.state = Object.assign({}, this.state, typeof o === 'function' ? o(this.state) : o); if (this === inst && !pending) { pending = true; Promise.resolve().then(() => { pending = false; render(); }); } }
}
const SCREENS = {
''' + ',\n'.join(comps) + r'''
};
function key(expr) { const m = /\{\{\s*([\w.]+)\s*\}\}/.exec(expr || ''); return m ? m[1] : null; }
function get(expr, vals, scope) {
  const k = key(expr); if (!k) return undefined; if (k === 'true') return true; if (k === 'false') return false;
  const p = k.split('.'); let v = (p[0] in scope) ? scope[p[0]] : vals[p[0]];
  for (let i = 1; i < p.length && v != null; i++) v = v[p[i]];
  return v;
}
function sub(s, vals, scope) { return s.replace(/\{\{\s*([\w.]+)\s*\}\}/g, (m) => { const v = get(m, vals, scope); return v == null ? '' : String(v); }); }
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
    proc(n.content || n, el, vals, scope);
    if (valueToSet !== undefined) el.value = valueToSet;
    dst.appendChild(el);
  }
}
function render() {
  const root = document.getElementById('app');
  const act = document.activeElement, k = act && act.getAttribute && act.getAttribute('data-k');
  let sel = null; try { sel = k ? [act.selectionStart, act.selectionEnd] : null; } catch (e) {}
  const vals = inst.renderVals();
  const t = document.createElement('template'); t.innerHTML = TPL[current];
  const frag = document.createDocumentFragment(); proc(t.content, frag, vals, {});
  root.replaceChildren(frag);
  if (k) { const el = root.querySelector('[data-k="' + k + '"]'); if (el) { el.focus({ preventScroll: true }); try { if (sel) el.setSelectionRange(sel[0], sel[1]); } catch (e) {} } }
}
function go(name, push) {
  if (!SCREENS[name]) name = 'Main';
  current = name; inst = new SCREENS[name]({}); render(); window.scrollTo(0, 0);
  if (push) history.pushState({ s: name }, '', '#' + name); else history.replaceState({ s: name }, '', '#' + name);
}
window.addEventListener('popstate', (e) => go((e.state && e.state.s) || 'Main', false));
let first = location.hash.slice(1);
if (!SCREENS[first]) { let hay = false; try { hay = !!localStorage.getItem('granja-perfil'); } catch (e) {} first = hay ? 'Main' : 'Granja'; }
go(first, false);
</script>
</body>
</html>
'''
open(OUT, 'w', encoding='utf-8').write(html)
print('ok', len(html))
