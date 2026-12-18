from common import *
OUT = 'C:/Users/quiqu/AppData/Local/Temp/claude/s/425550053111/scratchpad/canvas/project/'
AC = '#1f2a24'
form = ('<button onClick="{{ inspeccion }}" style="{{ inspStyle }}"><span style="font-size: 19px; font-weight: 700">🗂️ Preparar para una inspección</span><span style="font-size: 15px; font-weight: 400">{{ inspSub }}</span></button>\n'
 + q('¿Qué registros? <span style="font-weight: 400; color: #3f4a44">(puedes marcar varios)</span>', 'regs', 7)
 + q('¿De qué fechas?', 'periodos', 4, extra='<sc-if value="{{ elegirFechas }}" hint-placeholder-val="{{ false }}">\n<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px">\n'
   '<label style="display: flex; flex-direction: column; gap: 6px; font-size: 16px">Desde<input type="date" value="{{ desdeTxt.value }}" onChange="{{ desdeTxt.onChange }}" style="min-height: 52px; border-radius: 12px; border: 2px solid #1f2a24; padding: 0 10px; font-size: 16px"></label>\n'
   '<label style="display: flex; flex-direction: column; gap: 6px; font-size: 16px">Hasta<input type="date" value="{{ hastaTxt.value }}" onChange="{{ hastaTxt.onChange }}" style="min-height: 52px; border-radius: 12px; border: 2px solid #1f2a24; padding: 0 10px; font-size: 16px"></label>\n</div>\n</sc-if>\n')
 + q('¿En qué formato?', 'formatos', 2, extra='<div style="font-size: 15px; color: #3f4a44; line-height: 1.4">{{ formatoNota }}</div>\n')
 + q('¿Con las fotos?', 'fotosOp', 2, grid=True, extra='<div style="font-size: 15px; color: #3f4a44; line-height: 1.4">Guías, albaranes, etiquetas de producto y partes de la empresa de plagas, al final del documento.</div>\n')
 + q('¿Qué hago con él?', 'destinos', 3, extra='<sc-if value="{{ correoOtro }}" hint-placeholder-val="{{ false }}">\n<div style="display: flex; flex-direction: column; gap: 12px">\n'
   + inp(None, 'correoTxt', 'Para (se guarda para la próxima vez)', AC, 'veterinario@…')
   + inp(None, 'granjaTxt', 'Nombre de la granja (sale como remitente y en la firma)', AC, 'Granja Los Pinos')
   + inp(None, 'yoTxt', 'Tu correo (si te contestan, te llega a ti)', AC, 'tucorreo@…')
   + '<div style="background: #ffffff; border: 2px solid #cfc8b2; border-radius: 14px; padding: 14px; display: flex; flex-direction: column; gap: 8px">\n'
   + '<div style="font-size: 15px; color: #3f4a44">Asunto</div>\n<div style="font-size: 16px; font-weight: 700">{{ asunto }}</div>\n'
   + '<label style="display: flex; flex-direction: column; gap: 6px; font-size: 15px; color: #3f4a44">Mensaje (puedes cambiarlo)<textarea value="{{ cuerpoTxt.value }}" onChange="{{ cuerpoTxt.onChange }}" rows="8" style="border-radius: 12px; border: 2px solid #1f2a24; padding: 10px 12px; font-size: 16px; line-height: 1.4; font-family: inherit; color: #1f2a24; resize: vertical; cursor: text"></textarea></label>\n'
   + '<div style="font-size: 14px; color: #3f4a44">📎 {{ adjunto }}</div>\n'
   + '</div>\n</div>\n</sc-if>\n')
 + '<div style="background: #ffffff; border: 2px solid #cfc8b2; border-radius: 14px; padding: 14px 16px; font-size: 16px; line-height: 1.4">{{ resumen }}</div>\n'
 + '<button onClick="{{ guardar }}" style="{{ guardarStyle }}">{{ boton }}</button>\n')
js = r'''
blank(esp, tipo) { let g = {}; try { g = JSON.parse(window.localStorage.getItem('granja-datos') || '{}') || {}; } catch (e) {} return { regs: ['Todos'], per: 'Este mes', desde: '', hasta: '', fmt: 'PDF', fotos: 'Sí', dest: 'Descargar', correo: g.para || '', granja: g.granja || '', yo: g.yo || '', cuerpo: null, saved: false, insp: false }; }
guardaDatos(cambios) { const s = Object.assign({}, this.state, cambios); try { window.localStorage.setItem('granja-datos', JSON.stringify({ para: s.correo, granja: s.granja, yo: s.yo })); } catch (e) {} this.setState(cambios); }
campo(key) { return { value: this.state[key], onChange: (e) => this.guardaDatos({ [key]: e.target.value }) }; }
renderVals() {
const s = this.state;
const todos = ['Bajas', 'Entradas y salidas', 'Limpieza y plagas', 'Ambiente', 'Mantenimiento', 'Incidencias'];
const regsSel = s.regs.indexOf('Todos') >= 0 ? todos : s.regs;
const fechasOk = s.per !== 'Elegir fechas' || (s.desde !== '' && s.hasta !== '');
const correoOk = s.dest !== 'Enviar por correo' || (/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(s.correo.trim()) && s.granja.trim() !== '' && (s.yo.trim() === '' || /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(s.yo.trim())));
const ok = regsSel.length > 0 && fechasOk && correoOk;
const perTxt = s.per === 'Elegir fechas' ? (s.desde && s.hasta ? 'del ' + s.desde + ' al ' + s.hasta : 'fechas sin elegir') : s.per.toLowerCase();
const fmtTxt = s.fmt === 'PDF' ? 'PDF' : 'Excel';
const h = new Date().getHours();
const saludo = h >= 6 && h < 14 ? 'Buenos días' : (h >= 14 && h < 21 ? 'Buenas tardes' : 'Buenas noches');
const queTxt = regsSel.length === todos.length ? 'todos los registros' : 'los registros de ' + regsSel.join(', ').toLowerCase();
const auto = saludo + ':\n\nAdjunto la documentación solicitada: ' + queTxt + ' (' + perTxt + ').\n\nGracias por la atención.\nUn saludo,\n' + (s.granja.trim() || '(nombre de la granja)');
const cuerpo = s.cuerpo === null ? auto : s.cuerpo;
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved,
asunto: 'Registros de la granja · ' + perTxt, adjunto: 'registros-granja.pdf' + (s.fotos === 'Sí' ? ' (con fotos; si pesa mucho, va como enlace)' : ''),
cuerpoTxt: { value: cuerpo, onChange: (e) => this.setState({ cuerpo: e.target.value }) },
inspeccion: () => this.setState({ regs: ['Todos'], per: 'Últimos 12 meses', fmt: 'PDF', fotos: 'Sí', insp: true }),
inspSub: s.insp ? '✓ Todo marcado: todos los registros, último año, PDF y fotos. Solo falta elegir a quién mandarlo.' : 'Marca de una vez todo lo que piden en una inspección o auditoría',
inspStyle: 'min-height: 76px; border-radius: 16px; padding: 12px 16px; text-align: left; display: flex; flex-direction: column; justify-content: center; gap: 4px; border: 2px solid #176b3a; ' + (s.insp ? 'background: #e6f2ea; color: #1f2a24' : 'background: #176b3a; color: #ffffff'),
regs: ['Todos'].concat(todos).map((x) => ({ label: x, style: this.chip(s.regs.indexOf(x) >= 0), pick: () => { if (x === 'Todos') return this.setState({ regs: ['Todos'] }); if (s.insp) this.setState({ insp: false }); const cur = s.regs.filter((y) => y !== 'Todos'); this.setState({ regs: cur.indexOf(x) >= 0 ? cur.filter((y) => y !== x) : cur.concat(x) }); } })),
periodos: this.one(['Este mes', 'Últimos 3 meses', 'Últimos 12 meses', 'Elegir fechas'], 'per', { insp: false }), elegirFechas: s.per === 'Elegir fechas', desdeTxt: this.txt('desde'), hastaTxt: this.txt('hasta'),
formatos: this.one(['PDF', 'Excel'], 'fmt', { insp: false }),
formatoNota: s.fmt === 'PDF' ? 'Para enseñar en una inspección o auditoría: cada registro en su tabla, con fecha, quién lo apuntó y los datos de la granja arriba.' : 'Para trabajar los datos: una hoja por registro.',
fotosOp: this.one(['Sí', 'No'], 'fotos', { insp: false }),
destinos: this.one(['Descargar', 'Enviar por correo', 'Enviar por WhatsApp'], 'dest'), correoOtro: s.dest === 'Enviar por correo', correoTxt: this.campo('correo'), granjaTxt: this.campo('granja'), yoTxt: this.campo('yo'),
resumen: fmtTxt + ' de ' + (regsSel.length === todos.length ? 'todos los registros' : regsSel.join(', ').toLowerCase()) + ' · ' + perTxt + ' · ' + s.esp + ' · ' + s.tipo + (s.fotos === 'Sí' ? ' · con fotos' : ' · sin fotos'),
boton: s.dest === 'Descargar' ? 'Exportar' : 'Exportar y enviar',
summary: fmtTxt + ' preparado: ' + (regsSel.length === todos.length ? 'todos los registros' : regsSel.join(', ').toLowerCase()) + ', ' + perTxt + '.',
aviso: s.dest === 'Descargar' ? 'Se ha guardado en el móvil, en Descargas.' : (s.dest === 'Enviar por correo' ? 'Enviado a ' + s.correo + '.' : 'Se abre WhatsApp para elegir a quién mandarlo.'),
guardar: () => { if (ok) this.setState({ saved: true }); }, guardarStyle: this.btn(ok),
again: () => this.setState(this.blank(s.esp, s.tipo))
});
}
'''
body = reg('Exportar registros', 1350, AC, '#e6f2ea', 'Exportar otra cosa', form)
open(OUT + 'Exportar.dc.html', 'w', encoding='utf-8').write(page('Exportar registros', 1350, AC, body, js))
print('ok4')
