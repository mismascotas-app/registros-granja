import fs from 'fs';
const dir = process.argv[2];
const store = {};
globalThis.window = { localStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v; } }, addEventListener() {} };
class DCLogic { constructor(p) { this.props = p; } setState(o) { this.state = Object.assign({}, this.state, typeof o === 'function' ? o(this.state) : o); } }
const profs = [['Porcino','Madres'],['Porcino','Destete'],['Porcino','Cebo'],['Bovino','Leche'],['Bovino','Carne'],['Ovino','Leche'],['Ovino','Carne']];
let errors = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.dc.html'))) {
  const html = fs.readFileSync(dir + f, 'utf8');
  const js = html.match(/<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/)[1];
  const markup = html.split('<x-dc>')[1].split('</x-dc>')[0];
  const holes = [...markup.matchAll(/\{\{\s*([\w.]+)\s*\}\}/g)].map(m => m[1]).filter(h => !['true','false'].includes(h));
  const Component = new Function('DCLogic', js + '\nreturn Component;')(DCLogic);
  const check = (v, tag) => {
    for (const h of holes) {
      const [a, b] = h.split('.');
      if (a === 'c') continue;
      if (!(a in v)) { console.log(f, tag, 'falta', h); errors++; }
      else if (b && (v[a] == null || !(b in v[a]))) { console.log(f, tag, 'falta', h); errors++; }
    }
    // c.* en listas
    const lists = [...markup.matchAll(/<sc-for list="\{\{ (\w+) \}\}"[\s\S]*?<\/sc-for>/g)];
    for (const m of lists) { const items = v[m[1]]; if (!Array.isArray(items)) { console.log(f, tag, 'lista no es array', m[1]); errors++; continue; }
      const ks = [...m[0].matchAll(/\{\{ c\.(\w+) \}\}/g)].map(x => x[1]);
      for (const it of items) for (const k of ks) if (!(k in it)) { console.log(f, tag, m[1], 'item sin', k); errors++; } }
  };
  for (const [esp, tipo] of profs) {
    store['granja-perfil'] = JSON.stringify({ esp, tipo });
    const c = new Component({}); let v = c.renderVals(); check(v, esp + tipo);
    // tocar todo: pulsar primer elemento de cada lista y llamar funciones sin args
    for (let round = 0; round < 2; round++) {
      for (const [k, val] of Object.entries(v)) if (Array.isArray(val)) for (const it of val.slice(0, 2)) if (typeof it.pick === 'function' && !['especies','tiposPerfil'].includes(k)) { it.pick(); v = c.renderVals(); }
      for (const k of ['inspeccion','guardar','leerGuia','toggleGases','mas','tMas','arreglarPendiente']) if (typeof v[k] === 'function') { v[k](); v = c.renderVals(); }
      check(v, esp + tipo + ' tras tocar');
    }
    if (f === 'Bajas.dc.html') { c.setState({ como: 'Sacrificado' }); v = c.renderVals(); check(v, 'sacr'); c.setState({ aturde: 'Pistola de perno cautivo', catT: 'x' }); v = c.renderVals(); v.motivos[0].pick(); v = c.renderVals(); v.rematas[0].pick(); v = c.renderVals(); if (v.indiv) { c.setState({ crotal: 'ES1' }); v = c.renderVals(); } v.guardar(); v = c.renderVals(); if (!v.saved) { console.log('Bajas no guarda', esp, tipo); errors++; } else if (esp==='Bovino'&&tipo==='Leche') console.log('  ej. bajas:', v.summary); }
    if (f === 'Movimientos.dc.html' && esp === 'Bovino' && tipo === 'Carne') { const c2 = new Component({}); let v2 = c2.renderVals(); v2.leerGuia(); v2 = c2.renderVals(); v2.leerGuia(); v2 = c2.renderVals(); v2.guardar(); v2 = c2.renderVals(); console.log('  ej. guía bovino:', v2.saved, v2.summary); }
    if (f === 'Limpieza.dc.html' && tipo === 'Cebo') { const c2 = new Component({}); let v2 = c2.renderVals(); v2.acciones[1].pick(); v2 = c2.renderVals(); v2.productos[0].cambiar(); v2 = c2.renderVals(); check(v2,'edit'); v2.productos[0].foto2(); v2 = c2.renderVals(); console.log('  ej. limpieza:', JSON.stringify(v2.productos.map(p => [p.prod, p.lote, p.foto]))); }
  }
  console.log(f, 'revisado,', holes.length, 'huecos');
}
console.log('errores:', errors);
{ const html = fs.readFileSync(dir + 'Exportar.dc.html', 'utf8'); const js = html.match(/<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/)[1];
  const C = new Function('DCLogic', js + '\nreturn Component;')(DCLogic); const c = new C({}); let v = c.renderVals(); v.inspeccion(); v = c.renderVals(); v.destinos[1].pick(); v = c.renderVals();
  console.log('ASUNTO:', v.asunto); console.log(v.cuerpoTxt.value); }
