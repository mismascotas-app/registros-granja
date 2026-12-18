from common import *
OUT = __import__('os').environ.get('CANVAS', 'maqueta/')
def w(name, s): open(OUT + name, 'w', encoding='utf-8').write(s)

# ---------------- BAJAS ----------------
AC = '#a63a1f'
form = (q('¿Dónde?', 'lugares', 5)
 + q('¿Qué animal?', 'cats', 5, extra=inp('catOtro', 'catTxt', '¿Cuál?', AC))
 + '<sc-if value="{{ indiv }}" hint-placeholder-val="{{ false }}">\n<div style="display: flex; flex-direction: column; gap: 8px">\n'
 + inp(None, 'crotalTxt', '<span style="font-size: 18px; font-weight: 700">Número del crotal</span>', AC, 'ES…')
 + '<div style="font-size: 15px; color: #3f4a44">O haz una foto al crotal y la app lo lee.</div>\n</div>\n</sc-if>\n'
 + '<sc-if value="{{ cuenta }}" hint-placeholder-val="{{ true }}">\n<div style="display: flex; flex-direction: column; gap: 8px">\n<div style="font-size: 18px; font-weight: 700">¿Cuántos?</div>\n'
 + stepper('n', 'menos', 'mas') + '</div>\n</sc-if>\n'
 + q('¿Cómo ha sido?', 'comos', 2, grid=True)
 + '<sc-if value="{{ muerto }}" hint-placeholder-val="{{ true }}">\n'
 + q('¿Por qué ha muerto?', 'causas', 8, extra=inp('causaOtro', 'causaTxt', '¿De qué?', AC))
 + '</sc-if>\n'
 + '<sc-if value="{{ sacrificado }}" hint-placeholder-val="{{ false }}">\n'
 + '<div style="background: #fbeae5; border: 2px solid #a63a1f; border-radius: 16px; padding: 16px; display: flex; flex-direction: column; gap: 18px">\n'
 + '<div style="font-size: 19px; font-weight: 700; color: #8a2a12">Datos del sacrificio</div>\n'
 + q('¿Por qué se sacrifica?', 'motivos', 5, extra=inp('motivoOtro', 'motivoTxt', '¿Por qué?', AC))
 + q('¿Cómo se ha aturdido?', 'aturdes', 3, extra=inp('aturdeOtro', 'aturdeTxt', '¿Con qué?', AC))
 + '<sc-if value="{{ necesitaRemate }}" hint-placeholder-val="{{ true }}">\n'
 + q('¿Cómo se ha rematado?', 'rematas', 3, extra=inp('remataOtro', 'remataTxt', '¿Cómo?', AC))
 + '</sc-if>\n'
 + q('¿Quién lo ha hecho?', 'quienes', 3)
 + '</div>\n</sc-if>\n'
 + PHOTO('+ Foto (opcional)') + GUARDAR)
js = r'''
datos(esp, tipo) {
const k = esp + '|' + tipo;
const ovA = [['Oveja', 'a'], ['Cordero', 'j'], ['Borrega', 'a'], ['Carnero', 'a']];
const ovC = { a: ['Enterotoxemia (basquilla)', 'Neumonía', 'Toxemia de gestación', 'Mamitis', 'Parto complicado', 'Parásitos', 'Cojera', 'No se sabe', 'Otra'], j: ['Diarrea', 'Neumonía', 'Débil al nacer', 'Enterotoxemia', 'No se sabe', 'Otra'] };
const ovM = { a: ['Muy delgada', 'Cojera grave', 'Mamitis grave', 'No se recupera', 'Otro'], j: ['Débil, no sale adelante', 'Fractura', 'Otro'] };
const bvJ = ['Diarrea', 'Neumonía', 'Al nacer', 'Infección de ombligo', 'No se sabe', 'Otra'];
const bvMJ = ['No se recupera', 'Fractura', 'Malformación', 'Otro'];
const D = {
'Porcino|Madres': { an: [['Cerda', 'a'], ['Lechón', 'j'], ['Verraco', 'a'], ['Reposición', 'a']], c: { a: ['Parto complicado', 'Prolapso', 'Torsión de estómago', 'Cojera', 'Muerte de repente', 'No se sabe', 'Otra'], j: ['Aplastado', 'Débil al nacer', 'No mama', 'Diarrea', 'Malformación', 'No se sabe', 'Otra'] }, m: { a: ['No se recupera', 'Cojera grave', 'Prolapso', 'Muy delgada', 'Otro'], j: ['Débil, no sale adelante', 'Malformación', 'Hernia grande', 'Otro'] } },
'Porcino|Destete': { an: [['Lechón', 'j']], c: { j: ['Diarrea', 'Respiratorio', 'Nervioso (meningitis)', 'Edema', 'Desmedrado', 'Mordedura', 'No se sabe', 'Otra'] }, m: { j: ['Desmedrado, no crece', 'Nervioso, no se levanta', 'Hernia grande', 'Cojera grave', 'Otro'] } },
'Porcino|Cebo': { an: [['Cebo', 'j']], c: { j: ['Respiratorio', 'Úlcera de estómago', 'Torsión intestinal', 'Diarrea con sangre', 'Mordedura de cola', 'Hernia', 'Cojera', 'Muerte de repente', 'No se sabe', 'Otra'] }, m: { j: ['No se recupera', 'Cojera grave', 'Hernia grande', 'Mordedura grave', 'Muy delgado', 'Otro'] } },
'Bovino|Leche': { an: [['Vaca', 'a'], ['Novilla', 'a'], ['Ternero', 'j'], ['Toro', 'a']], c: { a: ['Fiebre de la leche', 'Mamitis', 'Cetosis', 'Desplazamiento de cuajar', 'Parto complicado', 'Cojera', 'Neumonía', 'Muerte de repente', 'No se sabe', 'Otra'], j: bvJ }, m: { a: ['Vaca caída, no se levanta', 'Cojera grave', 'Fractura', 'Mamitis grave', 'No se recupera', 'Otro'], j: bvMJ } },
'Bovino|Carne': { an: [['Ternero', 'j'], ['Añojo', 'a'], ['Vaca', 'a'], ['Toro', 'a']], c: { a: ['Neumonía', 'Timpanismo', 'Acidosis', 'Cojera', 'Muerte de repente', 'No se sabe', 'Otra'], j: bvJ }, m: { a: ['No se levanta', 'Cojera grave', 'Fractura', 'No se recupera', 'Otro'], j: bvMJ } },
'Ovino|Leche': { an: ovA, c: ovC, m: ovM },
'Ovino|Carne': { an: ovA, c: ovC, m: ovM }
};
return D[k];
}
enZona(esp, tipo, lugar) { const d = this.datos(esp, tipo), todos = d.an.map((x) => x[0]); const Z = { 'Porcino|Madres': { 'Cubrición': ['Cerda', 'Reposición'], 'Gestación': ['Cerda', 'Reposición'], 'Maternidad': ['Cerda', 'Lechón'] }, 'Bovino|Leche': { 'Vacas en ordeño': ['Vaca'], 'Secas': ['Vaca'], 'Recría': ['Novilla', 'Ternero'], 'Terneros lactantes': ['Ternero'] }, 'Bovino|Carne': { 'Patio': ['Ternero'] }, 'Ovino|Leche': { 'Ordeño': ['Oveja'], 'Paridera': ['Oveja'], 'Corderos': ['Cordero'], 'Recría': ['Borrega'] } }[esp + '|' + tipo] || {}; return Z[this.zonaDe(lugar)] || todos; }
grupo(s) { const d = this.datos(s.esp, s.tipo); const f = d.an.filter((x) => x[0] === s.cat)[0]; const g = f ? f[1] : (d.c.a ? 'a' : 'j'); return { d, g }; }
blank(esp, tipo) { const l0 = this.lugaresDe(esp + '|' + tipo)[0]; return { lugar: l0, n: 1, cat: this.enZona(esp, tipo, l0)[0], catT: '', crotal: '', como: 'Muerto', causa: null, causaT: '', motivo: null, motivoT: '', aturde: 'Pistola de perno cautivo', aturdeT: '', remata: null, remataT: '', quien: 'Yo', saved: false }; }
renderVals() {
const s = this.state;
const { d, g } = this.grupo(s);
const indiv = s.esp === 'Bovino' || (g === 'a' && s.cat !== 'Otro');
const por = s.esp === 'Porcino';
const necesitaRemate = s.aturde !== 'Inyección del veterinario';
const sac = s.como === 'Sacrificado';
const ok = this.filled(s.cat, s.catT) && (!indiv || s.crotal.trim() !== '') && (sac ? (this.filled(s.motivo, s.motivoT) && this.filled(s.aturde, s.aturdeT) && (!necesitaRemate || this.filled(s.remata, s.remataT)) && !!s.quien) : this.filled(s.causa, s.causaT));
const quien = indiv ? this.val(s.cat, s.catT) + ' ' + s.crotal : s.n + ' × ' + this.val(s.cat, s.catT).toLowerCase();
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved, n: s.n, indiv, cuenta: !indiv, muerto: !sac, sacrificado: sac, necesitaRemate,
summary: quien + ' · ' + s.lugar + ' · ' + (sac ? 'sacrificado por ' + this.val(s.motivo, s.motivoT).toLowerCase() + ' · ' + this.val(s.aturde, s.aturdeT).toLowerCase() + (necesitaRemate ? ' + ' + this.val(s.remata, s.remataT).toLowerCase() : '') + ' · lo hizo: ' + s.quien.toLowerCase() : 'muerto · ' + this.val(s.causa, s.causaT).toLowerCase()),
aviso: s.esp === 'Bovino' ? 'Recuerda: la baja de un bovino se comunica también al registro oficial (en la app real, se prepararía sola).' : 'Queda en el libro de registro con fecha y quién lo apuntó.',
lugares: this.lugaresDe(s.esp + '|' + s.tipo).map((x) => ({ label: x, style: this.chip(s.lugar === x), pick: () => { const ok = this.enZona(s.esp, s.tipo, x); this.setState(ok.indexOf(s.cat) >= 0 || this.otro(s.cat) ? { lugar: x } : { lugar: x, cat: ok[0], causa: null, motivo: null }); } })),
cats: this.one(this.enZona(s.esp, s.tipo, s.lugar).concat('Otro'), 'cat', { causa: null, motivo: null }), catOtro: this.otro(s.cat), catTxt: this.txt('catT'),
crotalTxt: this.txt('crotal'),
comos: this.one(['Muerto', 'Sacrificado'], 'como'),
causas: this.one(d.c[g] || d.c.a || d.c.j, 'causa'), causaOtro: this.otro(s.causa), causaTxt: this.txt('causaT'),
motivos: this.one(d.m[g] || d.m.a || d.m.j, 'motivo'), motivoOtro: this.otro(s.motivo), motivoTxt: this.txt('motivoT'),
aturdes: this.one(por ? ['Pistola de perno cautivo', 'Otro'] : ['Pistola de perno cautivo', 'Inyección del veterinario', 'Otro'], 'aturde'), aturdeOtro: this.otro(s.aturde), aturdeTxt: this.txt('aturdeT'),
rematas: this.one(['Desangrado', 'Varilla', 'Otro'], 'remata'), remataOtro: this.otro(s.remata), remataTxt: this.txt('remataT'),
quienes: this.one(['Yo', 'Encargado', 'Veterinario'], 'quien'),
menos: () => this.setState({ n: Math.max(1, s.n - 1) }), mas: () => this.setState({ n: s.n + 1 }),
guardar: () => { if (ok) this.setState({ saved: true }); }, guardarStyle: this.btn(ok),
again: () => this.setState(this.blank(s.esp, s.tipo))
});
}
'''
w('Bajas.dc.html', page('Bajas', 1900, AC, reg('Bajas', 1900, AC, '#fbeae5', 'Apuntar otra baja', form), js))

# ---------------- MOVIMIENTOS ----------------
AC = '#5b3a86'
form = ('<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); background: #e4dfcf; border-radius: 14px; padding: 4px; gap: 4px">\n'
 '<sc-for list="{{ movs }}" as="c" hint-placeholder-count="2"><button onClick="{{ c.pick }}" style="{{ c.style }}">{{ c.label }}</button></sc-for>\n</div>\n'
 + '<sc-if value="{{ pideGuia }}" hint-placeholder-val="{{ true }}">\n'
 + '<sc-if value="{{ sinFoto }}" hint-placeholder-val="{{ true }}">\n<button onClick="{{ leerGuia }}" style="min-height: 64px; border-radius: 16px; border: 2px solid #5b3a86; background: #efe7f6; color: #3d2560; font-size: 18px; font-weight: 700; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; padding: 8px"><span>📷 Foto de la guía</span><span style="font-size: 14px; font-weight: 400">y se rellena sola</span></button>\n</sc-if>\n'
 + '<sc-if value="{{ leida }}" hint-placeholder-val="{{ false }}">\n<div style="background: #e6f2ea; border-radius: 12px; padding: 12px 14px; font-size: 16px; line-height: 1.4">✓ {{ fotosTxt }}. Comprueba los datos y guarda.</div>\n<button onClick="{{ leerGuia }}" style="min-height: 52px; border-radius: 14px; border: 2px dashed #5b3a86; background: transparent; color: #3d2560; font-size: 16px; font-weight: 700">📷 Añadir otra página o la parte de atrás</button>\n</sc-if>\n'
 + '<sc-if value="{{ leyendo }}" hint-placeholder-val="{{ false }}">\n<div style="background: #fff4cc; border-radius: 12px; padding: 12px 14px; font-size: 16px; line-height: 1.4">⏳ Leyendo la guía… puede tardar unos segundos.</div>\n</sc-if>\n'
 + '<sc-if value="{{ hayLeido }}" hint-placeholder-val="{{ false }}">\n<div style="background: #ffffff; border: 2px solid #cfc8b2; border-radius: 12px; padding: 12px 14px; font-size: 15px; line-height: 1.4">{{ leidoTxt }}</div>\n</sc-if>\n'
 + inp(None, 'guiaNumTxt', 'Nº de guía', AC, 'Se rellena con la foto')
 + inp(None, 'regaTxt', '{{ regaLabel }}', AC, 'ES…')
 + '</sc-if>\n'
 + q('{{ sitioPregunta }}', 'sitios', 4, extra=inp('sitioOtro', 'sitioTxt', '¿Cuál?', AC))
 + q('¿Qué animales?', 'cats', 5, extra=inp('catOtro', 'catTxt', '¿Cuáles?', AC))
 + '<sc-if value="{{ pideCrotales }}" hint-placeholder-val="{{ false }}">\n<div style="display: flex; flex-direction: column; gap: 6px">\n'
 + inp(None, 'crotalTxt', '<span style="font-size: 18px; font-weight: 700">Números de crotal</span>', AC, 'Uno o varios, separados por comas')
 + '<div style="font-size: 15px; color: #3f4a44">O haz una foto a los crotales y la app los lee.</div>\n</div>\n</sc-if>\n'
 + '<sc-if value="{{ pideMadre }}" hint-placeholder-val="{{ false }}">\n'
 + inp(None, 'madreTxt', '<span style="font-size: 18px; font-weight: 700">Crotal de la madre</span>', AC, 'ES…')
 + '</sc-if>\n'
 + '<sc-if value="{{ cuenta }}" hint-placeholder-val="{{ true }}">\n<div style="display: flex; flex-direction: column; gap: 8px">\n<div style="font-size: 18px; font-weight: 700">¿Cuántos?</div>\n'
 + '<div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap">\n'
 + '<button onClick="{{ menos10 }}" style="min-width: 56px; height: 56px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 18px; font-weight: 700">−10</button>\n'
 + '<button onClick="{{ menos }}" aria-label="Uno menos" style="width: 56px; height: 56px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 28px; font-weight: 700">−</button>\n'
 + '<div style="min-width: 64px; text-align: center; font-size: 32px; font-weight: 700">{{ n }}</div>\n'
 + '<button onClick="{{ mas }}" aria-label="Uno más" style="width: 56px; height: 56px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 28px; font-weight: 700">+</button>\n'
 + '<button onClick="{{ mas10 }}" style="min-width: 56px; height: 56px; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 18px; font-weight: 700">+10</button>\n'
 + '</div>\n</div>\n</sc-if>\n'
 + q('{{ lugarPregunta }}', 'lugares', 5)
 + GUARDAR)
js = r'''
datos(esp, tipo) {
const ov = { an: ['Oveja', 'Cordero', 'Borrega', 'Carnero'], de: ['Nacimiento', 'Otra explotación', 'Otro'], a: ['Matadero', 'Cebadero', 'Otra explotación', 'Mercado', 'Otro'] };
return {
'Porcino|Madres': { an: ['Cerda', 'Reposición', 'Verraco', 'Lechón'], de: ['Otra granja', 'Otra nave', 'Otro'], a: ['Matadero', 'Granja de destete', 'Granja de cebo', 'Otra nave', 'Otro'] },
'Porcino|Destete': { an: ['Lechón'], de: ['Granja de madres', 'Otra nave', 'Otro'], a: ['Granja de cebo', 'Matadero', 'Otra nave', 'Otro'] },
'Porcino|Cebo': { an: ['Cebo'], de: ['Granja de destete', 'Granja de madres', 'Otra nave', 'Otro'], a: ['Matadero', 'Otra granja', 'Otra nave', 'Otro'] },
'Bovino|Leche': { an: ['Vaca', 'Novilla', 'Ternero', 'Toro'], de: ['Nacimiento', 'Otra explotación', 'Otro'], a: ['Matadero', 'Otra explotación', 'Cebadero', 'Mercado', 'Otro'] },
'Bovino|Carne': { an: ['Ternero', 'Añojo', 'Vaca', 'Toro'], de: ['Nacimiento', 'Otra explotación', 'Mercado', 'Otro'], a: ['Matadero', 'Otra explotación', 'Mercado', 'Otro'] },
'Ovino|Leche': ov, 'Ovino|Carne': ov
}[esp + '|' + tipo];
}
blank(esp, tipo) { const d = this.datos(esp, tipo); return { mov: (this.state && this.state.mov) || 'Entrada', lugar: this.lugaresDe(esp + '|' + tipo)[0], n: 1, cat: d.an[0], catT: '', sitio: null, sitioT: '', crotal: '', madre: '', guia: '', guiaNum: '', rega: '', leyendo: false, leidoTxt: '', fotos: 0, saved: false }; }
renderVals() {
const s = this.state, d = this.datos(s.esp, s.tipo), ent = s.mov === 'Entrada';
const bov = s.esp === 'Bovino', nac = ent && s.sitio === 'Nacimiento';
const pideCrotales = bov && !nac, pideMadre = bov && nac;
const ok = this.filled(s.cat, s.catT) && this.filled(s.sitio, s.sitioT) && (!pideCrotales || s.crotal.trim() !== '') && (!pideMadre || s.madre.trim() !== '');
const cuanto = pideCrotales ? this.val(s.cat, s.catT) + ' ' + s.crotal : s.n + ' × ' + this.val(s.cat, s.catT).toLowerCase();
return Object.assign(this.perfilVals(), {
saved: s.saved, editing: !s.saved, n: s.n, pideCrotales, pideMadre, cuenta: !pideCrotales,
pideGuia: !nac && s.sitio !== 'Otra nave', leida: s.guia !== '' && !s.leyendo, guia: s.guia, leyendo: s.leyendo, hayLeido: s.leidoTxt !== '' && !s.leyendo, leidoTxt: s.leidoTxt,
guiaNumTxt: this.txt('guiaNum'), regaTxt: this.txt('rega'), regaLabel: ent ? 'Explotación de origen (código REGA)' : 'Explotación de destino (código REGA)',
leerGuia: () => { if (s.fotos === 0) { const sit = (ent ? d.de : d.a).filter((x) => x !== 'Nacimiento' && x !== 'Otra nave' && !this.otro(x))[0]; this.setState({ fotos: 1, guia: 'foto', guiaNum: '30/2026/041871', rega: 'ES300300000123', leidoTxt: 'Leído de la foto: guía 30/2026/041871 · REGA ES300300000123 · ' + (bov ? '2 crotales' : '25 animales') + '. Compruébalo.', sitio: sit, cat: d.an[d.an.length > 1 && !bov ? 1 : 0], n: bov ? 1 : 25, crotal: bov ? 'ES0123456789, ES0123456790' : s.crotal }); } else { const f = s.fotos + 1; this.setState({ fotos: f, n: bov ? s.n : s.n + 15, crotal: bov ? s.crotal + ', ES01234567' + (90 + f) + ', ES01234567' + (96 + f) : s.crotal }); } },
sinFoto: s.fotos === 0, fotosTxt: s.fotos === 1 ? 'Leída 1 foto de la guía' : 'Leídas ' + s.fotos + ' fotos de la guía',
summary: s.mov + ': ' + cuanto + (pideMadre ? ' (madre ' + s.madre + ')' : '') + ' · ' + (ent ? 'de ' : 'a ') + this.val(s.sitio, s.sitioT).toLowerCase() + ' · ' + s.lugar + (s.guiaNum ? ' · guía ' + s.guiaNum : '') + (s.rega ? ' · REGA ' + s.rega : '') + (s.fotos ? ' · ' + s.fotos + (s.fotos === 1 ? ' foto' : ' fotos') : ''),
aviso: bov ? 'En bovino, cada movimiento y nacimiento se comunica al registro oficial; en la app real se prepararía solo.' : 'Queda en el libro de registro con fecha y quién lo apuntó.',
movs: ['Entrada', 'Salida'].map((x) => ({ label: x, pick: () => this.setState({ mov: x, sitio: null }), style: 'min-height: 48px; border-radius: 10px; border: none; font-size: 18px; font-weight: 700; ' + (s.mov === x ? 'background: #ffffff; color: ' + this.ac + '; box-shadow: 0 1px 3px rgba(0,0,0,.15)' : 'background: transparent; color: #3f4a44') })),
sitioPregunta: ent ? '¿De dónde vienen?' : '¿A dónde van?',
sitios: this.one(ent ? d.de : d.a, 'sitio'), sitioOtro: this.otro(s.sitio), sitioTxt: this.txt('sitioT'),
cats: this.one(d.an.concat('Otro'), 'cat'), catOtro: this.otro(s.cat), catTxt: this.txt('catT'),
crotalTxt: this.txt('crotal'), madreTxt: this.txt('madre'),
lugarPregunta: ent ? '¿A dónde van dentro de la granja?' : '¿De dónde salen?',
lugares: this.one(this.lugaresDe(s.esp + '|' + s.tipo), 'lugar'),
menos: () => this.setState({ n: Math.max(1, s.n - 1) }), mas: () => this.setState({ n: s.n + 1 }),
menos10: () => this.setState({ n: Math.max(1, s.n - 10) }), mas10: () => this.setState({ n: s.n + 10 }),
guardar: () => { if (ok) this.setState({ saved: true }); }, guardarStyle: this.btn(ok),
again: () => this.setState(this.blank(s.esp, s.tipo))
});
}
'''
w('Movimientos.dc.html', page('Entradas y salidas', 1400, AC, reg('Entradas y salidas', 1400, AC, '#efe7f6', 'Apuntar otro', form), js))
print('ok1')
