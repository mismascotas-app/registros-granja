from common import *
OUT = 'C:/Users/quiqu/AppData/Local/Temp/claude/s/425550053111/scratchpad/canvas/project/'
def w(name, s): open(OUT + name, 'w', encoding='utf-8').write(s)

# ---------------- LIMPIEZA ----------------
AC = '#1d5f86'
form = (q('¿Qué has hecho? <span style="font-weight: 400; color: #3f4a44">(puedes marcar varias)</span>', 'acciones', 6, extra=inp('accOtro', 'accTxt', '¿Qué otra cosa?', AC))
 + q('¿Dónde?', 'sitios', 9, extra=inp('sitOtro', 'sitTxt', '¿Qué sitio?', AC))
 + '<sc-if value="{{ hayProductos }}" hint-placeholder-val="{{ true }}">\n<div style="display: flex; flex-direction: column; gap: 8px">\n'
 + '<div style="font-size: 18px; font-weight: 700">¿Con qué producto?</div>\n'
 + '<sc-for list="{{ productos }}" as="c" hint-placeholder-count="2">\n'
 + '<div style="background: #ffffff; border: 2px solid #cfc8b2; border-radius: 14px; padding: 12px 14px; display: flex; flex-direction: column; gap: 10px">\n'
 + '<div style="font-size: 15px; color: #3f4a44">{{ c.accion }}</div>\n'
 + '<div style="display: flex; align-items: center; justify-content: space-between; gap: 10px">\n<div style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 18px; font-weight: 700">{{ c.prod }}</span><span style="font-size: 16px">Lote {{ c.lote }}</span><span style="font-size: 14px; color: #3f4a44">📷 {{ c.foto }}</span></div>\n'
 + '<button onClick="{{ c.cambiar }}" style="min-height: 44px; padding: 0 14px; border-radius: 12px; border: 2px solid #1d5f86; background: #ffffff; color: #1d5f86; font-size: 16px; font-weight: 700; flex-shrink: 0">{{ c.boton }}</button>\n</div>\n'
 + '<sc-if value="{{ c.editando }}" hint-placeholder-val="{{ false }}">\n<div style="display: flex; flex-direction: column; gap: 10px">\n'
 + '<button onClick="{{ c.foto2 }}" style="min-height: 56px; border-radius: 14px; border: 2px solid #1d5f86; background: #e2f0f7; color: #123f5a; font-size: 17px; font-weight: 700">📷 Foto de la etiqueta o del albarán</button>\n'
 + '<div style="font-size: 15px; color: #3f4a44">O escríbelo a mano:</div>\n'
 + '<label style="display: flex; flex-direction: column; gap: 6px; font-size: 16px">Producto<input value="{{ c.prod }}" onChange="{{ c.onProd }}" style="min-height: 52px; border-radius: 12px; border: 2px solid #1d5f86; padding: 0 14px; font-size: 17px; cursor: text"></label>\n'
 + '<label style="display: flex; flex-direction: column; gap: 6px; font-size: 16px">Lote<input value="{{ c.lote }}" onChange="{{ c.onLote }}" style="min-height: 52px; border-radius: 12px; border: 2px solid #1d5f86; padding: 0 14px; font-size: 17px; cursor: text"></label>\n'
 + '</div>\n</sc-if>\n</div>\n</sc-for>\n'
 + '<div style="font-size: 15px; color: #3f4a44; line-height: 1.4">Sale el último producto y lote que se usó. Si cambia, se hace foto y desde entonces sale el nuevo. Cada foto se guarda como prueba.</div>\n'
 + '</div>\n</sc-if>\n'
 + q('¿Quién lo ha hecho?', 'quienes', 2, extra='<sc-if value="{{ esEmpresa }}" hint-placeholder-val="{{ false }}">\n' + PHOTO('📷 Foto del parte de la empresa') + '</sc-if>\n')
 + GUARDAR)
js = r'''
sitiosDe(k) { return { 'Porcino|Madres': ['Cubrición', 'Gestación', 'Maternidad', 'Enfermería', 'Silos', 'Depósito de agua'], 'Porcino|Destete': ['Sala 1', 'Sala 2', 'Sala 3', 'Enfermería', 'Silos', 'Depósito de agua'], 'Porcino|Cebo': ['Nave 1', 'Nave 2', 'Nave 3', 'Nave 4', 'Enfermería', 'Silos', 'Depósito de agua'], 'Bovino|Leche': ['Sala de ordeño', 'Tanque de leche', 'Cubículos', 'Parideras', 'Terneras', 'Bebederos', 'Silos', 'Depósito de agua'], 'Bovino|Carne': ['Patio 1', 'Patio 2', 'Patio 3', 'Enfermería', 'Bebederos', 'Silos', 'Depósito de agua'], 'Ovino|Leche': ['Sala de ordeño', 'Tanque de leche', 'Aprisco', 'Paridera', 'Bebederos', 'Silos'], 'Ovino|Carne': ['Aprisco', 'Paridera', 'Cebadero de corderos', 'Bebederos', 'Silos'] }[k].concat('Otro sitio'); }
prodBase() { return { 'Limpieza': { p: 'Detergente', l: 'D-0311', f: 'albarán del 2 dic' }, 'Desinfección': { p: 'Desinfectante', l: 'L-2411', f: 'albarán del 2 dic' }, 'Desinsectación': { p: 'Insecticida', l: 'I-0925', f: 'etiqueta, 14 nov' }, 'Desratización': { p: 'Raticida en cebos', l: 'R-118', f: 'parte de la empresa, 30 nov' } }; }
blank(esp, tipo) { return { acc: [], sit: [], accT: '', sitT: '', quien: 'Nosotros', edit: null, prods: (this.state && this.state.prods) || this.prodBase(), saved: false }; }
setProd(a, f, v) { const p = Object.assign({}, this.state.prods); p[a] = Object.assign({}, p[a], { [f]: v }); this.setState({ prods: p }); }
renderVals() {
const s = this.state;
const accOtro = s.acc.indexOf('Otra') >= 0, sitOtro = s.sit.indexOf('Otro sitio') >= 0;
const ok = s.acc.length > 0 && s.sit.length > 0 && (!accOtro || s.accT.trim() !== '') && (!sitOtro || s.sitT.trim() !== '');
const list = (xs, o, t) => xs.map((x) => (x === o ? t : x)).join(', ');
const productos = s.acc.filter((a) => s.prods[a]).map((a) => { const pr = s.prods[a], ed = s.edit === a; return { accion: a, prod: pr.p, lote: pr.l, foto: 'Foto guardada: ' + pr.f, editando: ed, boton: ed ? 'Listo' : 'Cambiar', cambiar: () => this.setState({ edit: ed ? null : a }), onProd: (e) => this.setProd(a, 'p', e.target.value), onLote: (e) => this.setProd(a, 'l', e.target.value), foto2: () => { const p = Object.assign({}, s.prods); p[a] = { p: pr.p, l: pr.l.replace(/\d+$/, (n) => String(Number(n) + 7).padStart(n.length, '0')), f: 'etiqueta, hoy' }; this.setState({ prods: p, edit: null }); } }; });
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved, esEmpresa: s.quien === 'Una empresa',
acciones: this.multi(['Limpieza', 'Desinfección', 'Vacío sanitario', 'Desinsectación', 'Desratización', 'Otra'], 'acc'), accOtro, accTxt: this.txt('accT'),
sitios: this.multi(this.sitiosDe(s.esp + '|' + s.tipo), 'sit'), sitOtro, sitTxt: this.txt('sitT'),
productos, hayProductos: productos.length > 0,
quienes: this.one(['Nosotros', 'Una empresa'], 'quien'),
summary: list(s.acc, 'Otra', s.accT) + ' · ' + list(s.sit, 'Otro sitio', s.sitT) + (productos.length ? ' · ' + productos.map((p) => p.prod + ' (lote ' + p.lote + ')').join(', ') : '') + ' · ' + (s.quien === 'Nosotros' ? 'hecho por la granja' : 'hecho por una empresa'),
aviso: 'Se guarda con las fotos de producto y lote.',
guardar: () => { if (ok) this.setState({ saved: true }); }, guardarStyle: this.btn(ok),
again: () => this.setState(this.blank(s.esp, s.tipo))
});
}
'''
w('Limpieza.dc.html', page('Limpieza y plagas', 1500, AC, reg('Limpieza y plagas', 1500, AC, '#e2f0f7', 'Apuntar otra', form), js))

# ---------------- AMBIENTE ----------------
AC = '#0f6e6e'
num = lambda v, menos, mas: ('<div style="display: flex; align-items: center; gap: 12px">\n'
 '<button onClick="{{ ' + menos + ' }}" aria-label="Menos" style="width: 52px; height: 52px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 26px; font-weight: 700">−</button>\n'
 '<div style="{{ ' + v + 'Style }}">{{ ' + v + ' }} ppm</div>\n'
 '<button onClick="{{ ' + mas + ' }}" aria-label="Más" style="width: 52px; height: 52px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 26px; font-weight: 700">+</button>\n</div>\n')
form = (q('¿Dónde?', 'lugares', 5)
 + '<div style="display: flex; flex-direction: column; gap: 8px">\n<div style="font-size: 18px; font-weight: 700">Temperatura</div>\n'
 + '<div style="display: flex; align-items: center; gap: 12px">\n'
 + '<button onClick="{{ tMenos }}" aria-label="Un grado menos" style="width: 56px; height: 56px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 28px; font-weight: 700">−</button>\n'
 + '<div style="min-width: 90px; text-align: center; font-size: 34px; font-weight: 700">{{ temp }} °C</div>\n'
 + '<button onClick="{{ tMas }}" aria-label="Un grado más" style="width: 56px; height: 56px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 28px; font-weight: 700">+</button>\n</div>\n'
 + '<div style="{{ tempNotaStyle }}">{{ tempNota }}</div>\n</div>\n'
 + q('Ventilación', 'ventis', 3)
 + q('{{ calefTitulo }}', 'calefs', 3)
 + q('Alarma de la ventilación', 'alarmas', 4)
 + '<div style="background: #ffffff; border: 2px solid #cfc8b2; border-radius: 16px; padding: 16px; display: flex; flex-direction: column; gap: 14px">\n'
 + '<div style="display: flex; flex-direction: column; gap: 4px">\n<div style="font-size: 18px; font-weight: 700">Gases</div>\n<div style="font-size: 15px; color: #3f4a44; line-height: 1.4">{{ gasesNota }}</div>\n</div>\n'
 + '<sc-if value="{{ midiendo }}" hint-placeholder-val="{{ true }}">\n'
 + '<div style="display: flex; flex-direction: column; gap: 6px">\n<div style="font-size: 16px; font-weight: 700">Amoniaco <span style="font-weight: 400; color: #3f4a44">{{ nh3Lim }}</span></div>\n' + num('nh3', 'nMenos', 'nMas') + '</div>\n'
 + '<div style="display: flex; flex-direction: column; gap: 6px">\n<div style="font-size: 16px; font-weight: 700">CO₂ <span style="font-weight: 400; color: #3f4a44">{{ co2Lim }}</span></div>\n' + num('co2', 'cMenos', 'cMas') + '</div>\n'
 + '</sc-if>\n'
 + '<button onClick="{{ toggleGases }}" style="min-height: 44px; border-radius: 12px; border: none; background: transparent; color: #0f6e6e; font-size: 16px; font-weight: 700; text-decoration: underline">{{ gasesBoton }}</button>\n'
 + '</div>\n'
 + '<sc-if value="{{ fuera }}" hint-placeholder-val="{{ false }}">\n'
 + '<div style="background: #fbeae5; border: 2px solid #a63a1f; border-radius: 16px; padding: 16px; display: flex; flex-direction: column; gap: 10px">\n'
 + '<div style="font-size: 18px; font-weight: 700; color: #8a2a12">Algo está fuera de lo normal. ¿Qué has hecho?</div>\n'
 + chips('medidas', 5)
 + inp('medidaOtro', 'medidaTxt', '¿Qué otra cosa?', '#a63a1f')
 + '</div>\n</sc-if>\n'
 + GUARDAR)
js = r'''
rango(k) { return { 'Porcino|Madres': [18, 22], 'Porcino|Destete': [24, 28], 'Porcino|Cebo': [18, 24], 'Bovino|Leche': [5, 25], 'Bovino|Carne': [0, 30], 'Ovino|Leche': [0, 30], 'Ovino|Carne': [0, 30] }[k]; }
blank(esp, tipo) { const r = this.rango(esp + '|' + tipo), por = esp === 'Porcino'; return { lugar: this.lugaresDe(esp + '|' + tipo)[0], temp: por ? Math.round((r[0] + r[1]) / 2) : 18, venti: 'Funciona bien', calef: por ? 'Funciona bien' : 'No tiene', alarma: por ? 'Hoy no la he probado' : 'No hay alarma', gases: por, nh3: 10, co2: 1500, medida: [], medidaT: '', saved: false }; }
renderVals() {
const s = this.state, k = s.esp + '|' + s.tipo, r = this.rango(k), por = s.esp === 'Porcino';
const tFuera = s.temp < r[0] || s.temp > r[1];
const nAlto = por && s.gases && s.nh3 > 20, cAlto = por && s.gases && s.co2 > 3000;
const fallo = s.venti === 'Falla' || s.calef === 'Falla' || s.alarma === 'No suena';
const fuera = tFuera || nAlto || cAlto || fallo;
const medidaOtro = s.medida.indexOf('Otra') >= 0;
const ok = !fuera || (s.medida.length > 0 && (!medidaOtro || s.medidaT.trim() !== ''));
const num = (alto) => 'min-width: 120px; text-align: center; font-size: 28px; font-weight: 700; color: ' + (alto ? '#a63a1f' : '#1f2a24');
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved, fuera, midiendo: s.gases,
temp: s.temp, nh3: s.nh3, co2: s.co2.toLocaleString('es-ES'),
summary: s.lugar + ' · ' + s.temp + ' °C · ventilación: ' + s.venti.toLowerCase() + ' · calefacción: ' + s.calef.toLowerCase() + (s.gases ? ' · NH₃ ' + s.nh3 + ' ppm · CO₂ ' + s.co2 + ' ppm' : ''),
aviso: fallo ? 'Se ha abierto una incidencia y se ha avisado al encargado.' : 'Queda guardado con fecha y quién lo apuntó.',
tempNota: por ? (tFuera ? 'Fuera del rango de ejemplo para esta fase (' + r[0] + '–' + r[1] + ' °C)' : 'Dentro del rango de ejemplo para esta fase (' + r[0] + '–' + r[1] + ' °C)') : (tFuera ? 'Hace mucho calor: más de ' + r[1] + ' °C (aviso de ejemplo)' : 'Aviso por calor a partir de ' + r[1] + ' °C (ejemplo)'),
tempNotaStyle: 'font-size: 15px; font-weight: 700; color: ' + (tFuera ? '#a63a1f' : '#0f6e6e'),
lugares: this.one(this.lugaresDe(k), 'lugar'),
ventis: this.one(por ? ['Funciona bien', 'Falla'] : ['Funciona bien', 'Falla', 'Natural, sin ventiladores'], 'venti'),
calefTitulo: s.esp === 'Porcino' ? (s.tipo === 'Cebo' ? 'Calefacción' : 'Calefacción (focos y placas)') : (s.esp === 'Bovino' ? 'Calefacción (terneras)' : 'Calefacción (corderos)'),
calefs: this.one(['Funciona bien', 'Falla', 'No tiene'], 'calef'),
alarmas: this.one(por ? ['Probada, suena', 'No suena', 'Hoy no la he probado'] : ['Probada, suena', 'No suena', 'Hoy no la he probado', 'No hay alarma'], 'alarma'),
gasesNota: por ? 'Toca medirlos este mes: el último control fue hace 29 días.' : 'En vacuno y ovino no hay un límite en números como en porcino. Apúntalos solo si los medís.',
nh3Lim: por ? '(máx. 20 ppm)' : '', co2Lim: por ? '(máx. 3.000 ppm)' : '',
nh3Style: num(nAlto), co2Style: num(cAlto),
gasesBoton: s.gases ? 'Hoy no mido gases' : 'Medir gases',
toggleGases: () => this.setState({ gases: !s.gases }),
medidas: this.multi(por ? ['Más ventilación', 'Retirar purín', 'Ajustar calefacción', 'Avisar al encargado', 'Otra'] : ['Más ventilación', 'Encender ventiladores o duchas', 'Más agua y sombra', 'Avisar al encargado', 'Otra'], 'medida'), medidaOtro, medidaTxt: this.txt('medidaT'),
tMenos: () => this.setState({ temp: s.temp - 1 }), tMas: () => this.setState({ temp: s.temp + 1 }),
nMenos: () => this.setState({ nh3: Math.max(0, s.nh3 - 1) }), nMas: () => this.setState({ nh3: s.nh3 + 1 }),
cMenos: () => this.setState({ co2: Math.max(0, s.co2 - 100) }), cMas: () => this.setState({ co2: s.co2 + 100 }),
guardar: () => { if (ok) this.setState({ saved: true }); }, guardarStyle: this.btn(ok),
again: () => this.setState(this.blank(s.esp, s.tipo))
});
}
'''
w('Ambiente.dc.html', page('Ambiente', 1650, AC, reg('Ambiente', 1650, AC, '#def1f0', 'Apuntar otro sitio', form), js))

# ---------------- MANTENIMIENTO ----------------
AC = '#176b3a'
form = ('<sc-if value="{{ hayPendiente }}" hint-placeholder-val="{{ true }}">\n'
 '<div style="background: #fff4cc; border-radius: 14px; padding: 14px 16px; display: flex; flex-direction: column; gap: 10px">\n'
 '<div style="font-size: 15px; font-weight: 700">Pendiente de arreglar</div>\n<div style="font-size: 17px">{{ pendiente }}</div>\n'
 '<button onClick="{{ arreglarPendiente }}" style="min-height: 48px; border-radius: 12px; border: none; background: #176b3a; color: #ffffff; font-size: 17px; font-weight: 700">Ya está arreglado</button>\n</div>\n</sc-if>\n'
 + q('¿Qué equipo?', 'equipos', 8, extra=inp('eqOtro', 'eqTxt', '¿Qué equipo?', AC))
 + q('¿Dónde?', 'lugares', 6)
 + q('¿Cómo ha quedado?', 'estados', 3)
 + PHOTO('+ Nota de voz o foto (opcional)') + GUARDAR)
js = r'''
equiposDe(k) { return { 'Porcino|Madres': ['Bebederos', 'Comederos', 'Ventilación', 'Calefacción', 'Focos y placas de calor', 'Jaulas de parto', 'Luz', 'Silo', 'Fosas de purín', 'Puertas y vallas'], 'Porcino|Destete': ['Bebederos', 'Tolvas', 'Ventilación', 'Calefacción', 'Luz', 'Silo', 'Slat y suelo', 'Fosas de purín'], 'Porcino|Cebo': ['Bebederos', 'Comederos', 'Ventilación', 'Calefacción', 'Luz', 'Silo', 'Slat y suelo', 'Fosas de purín', 'Puertas y vallas'], 'Bovino|Leche': ['Máquina de ordeño', 'Tanque de leche', 'Bebederos', 'Carro mezclador', 'Ventiladores y duchas', 'Cubículos y camas', 'Arrobadera', 'Luz', 'Silo'], 'Bovino|Carne': ['Bebederos', 'Comederos', 'Silo', 'Ventilación', 'Manga de manejo', 'Puertas y vallas', 'Luz'], 'Ovino|Leche': ['Máquina de ordeño', 'Tanque de leche', 'Bebederos', 'Comederos', 'Silo', 'Luz', 'Vallas'], 'Ovino|Carne': ['Bebederos', 'Comederos', 'Tolvas de corderos', 'Silo', 'Vallas', 'Luz'] }[k].concat('Otro'); }
blank(esp, tipo) { return { eq: null, eqT: '', lugar: this.lugaresDe(esp + '|' + tipo)[0], est: null, saved: false, pendiente: true, texto: '' }; }
renderVals() {
const s = this.state, k = s.esp + '|' + s.tipo, lug = this.lugaresDe(k);
const eqOtro = this.otro(s.eq);
const ok = this.filled(s.eq, s.eqT) && !!s.est;
const pend = s.esp === 'Porcino' ? 'Ventilador · ' + lug[1] : (k === 'Bovino|Leche' || k === 'Ovino|Leche' ? 'Máquina de ordeño · pierde vacío' : 'Bebedero · ' + lug[0]);
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved, hayPendiente: s.pendiente, pendiente: pend + ' · desde ayer', eqOtro, eqTxt: this.txt('eqT'),
summary: s.texto || (this.val(s.eq, s.eqT) + ' · ' + s.lugar + ' · ' + (s.est || '').toLowerCase()),
aviso: s.est === 'Hay que avisar' ? 'Queda como pendiente hasta que alguien marque que está arreglado.' : 'Queda guardado con fecha y quién lo hizo.',
equipos: this.one(this.equiposDe(k), 'eq'),
lugares: this.one(lug.concat('Fuera de las naves'), 'lugar'),
estados: this.one(['Revisado, bien', 'Arreglado', 'Hay que avisar'], 'est'),
arreglarPendiente: () => this.setState({ saved: true, pendiente: false, texto: pend + ' · arreglado. La incidencia queda cerrada.' }),
guardar: () => { if (ok) this.setState({ saved: true, texto: '' }); }, guardarStyle: this.btn(ok),
again: () => this.setState({ saved: false, eq: null, eqT: '', est: null, texto: '' })
});
}
'''
w('Mantenimiento.dc.html', page('Mantenimiento', 1250, AC, reg('Mantenimiento', 1250, AC, '#e6f2ea', 'Apuntar otro', form), js))

# ---------------- INCIDENCIAS ----------------
AC = '#8a5a00'
form = (q('¿Qué ha pasado?', 'tipos', 8, extra=inp('tipoOtro', 'tipoTxt', '¿Qué ha pasado?', AC))
 + q('¿Cuándo?', 'cuandos', 4)
 + q('¿Dónde?', 'lugares', 6)
 + q('¿Ha afectado a los animales?', 'afectas', 2, grid=True, extra='<sc-if value="{{ afecta }}" hint-placeholder-val="{{ false }}">\n' + stepper('n', 'menos', 'mas', '¿A cuántos?', big=False) + '</sc-if>\n')
 + q('¿Qué se ha hecho? <span style="font-weight: 400; color: #3f4a44">(varias)</span>', 'acciones', 6, extra=inp('accOtro', 'accTxt', '¿Qué otra cosa?', AC))
 + q('¿Está solucionado?', 'estados', 2, grid=True)
 + PHOTO('+ Cuéntalo con una nota de voz o foto') + GUARDAR)
js = r'''
tiposDeInc(k) { const base = ['Avería', 'Corte de luz', 'Falta de agua', 'Falta de pienso', 'Animal escapado', 'Muchas bajas de golpe']; const extra = { 'Porcino|Madres': ['Partos complicados', 'Mordeduras'], 'Porcino|Destete': ['Mordeduras', 'Peleas'], 'Porcino|Cebo': ['Mordeduras de cola', 'Peleas'], 'Bovino|Leche': ['Fallo en el ordeño', 'Tanque de leche no enfría', 'Leche retirada'], 'Bovino|Carne': ['Peleas', 'Animal atrapado'], 'Ovino|Leche': ['Fallo en el ordeño', 'Tanque de leche no enfría', 'Ataque de perros o lobos'], 'Ovino|Carne': ['Ataque de perros o lobos', 'Animal atrapado'] }[k]; return base.concat(extra, 'Otra'); }
blank(esp, tipo) { return { tipoI: null, tipoT: '', cuando: 'Ahora', lugar: 'Toda la granja', afecta: 'No', n: 1, acc: [], accT: '', est: null, saved: false }; }
renderVals() {
const s = this.state, k = s.esp + '|' + s.tipo;
const tipoOtro = this.otro(s.tipoI), accOtro = s.acc.indexOf('Otra cosa') >= 0;
const ok = this.filled(s.tipoI, s.tipoT) && s.acc.length > 0 && (!accOtro || s.accT.trim() !== '') && !!s.est;
const resuelto = s.est === 'Sí, ya está';
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved, n: s.n, afecta: s.afecta === 'Sí', tipoOtro, accOtro, tipoTxt: this.txt('tipoT'), accTxt: this.txt('accT'),
summary: this.val(s.tipoI, s.tipoT) + ' · ' + s.cuando.toLowerCase() + ' · ' + s.lugar + (s.afecta === 'Sí' ? ' · ' + s.n + ' animales afectados' : '') + ' · ' + s.acc.map((x) => (x === 'Otra cosa' ? s.accT : x)).join(', ').toLowerCase() + ' · ' + (resuelto ? 'solucionado' : 'pendiente'),
aviso: resuelto ? 'Queda cerrada.' : 'Se avisa al encargado y aparece en Mantenimiento hasta que alguien marque que está arreglado.',
tipos: this.one(this.tiposDeInc(k), 'tipoI'),
cuandos: this.one(['Ahora', 'Esta mañana', 'Anoche', 'Ayer'], 'cuando'),
lugares: this.one(['Toda la granja'].concat(this.lugaresDe(k)), 'lugar'),
afectas: this.one(['No', 'Sí'], 'afecta'),
acciones: this.multi(['Avisado al encargado', 'Avisado al veterinario', 'Llamado al técnico', 'Lo he arreglado yo', 'Nada todavía', 'Otra cosa'], 'acc'),
estados: this.one(['Sí, ya está', 'No, sigue igual'], 'est'),
menos: () => this.setState({ n: Math.max(1, s.n - 1) }), mas: () => this.setState({ n: s.n + 1 }),
guardar: () => { if (ok) this.setState({ saved: true }); }, guardarStyle: this.btn(ok),
again: () => this.setState(this.blank(s.esp, s.tipo))
});
}
'''
w('Incidencias.dc.html', page('Incidencias', 1700, AC, reg('Incidencias', 1700, AC, '#fff4cc', 'Apuntar otra', form), js))
print('ok2')
