from common import *
OUT = __import__('os').environ.get('CANVAS', 'maqueta/')
def w(name, s): open(OUT + name, 'w', encoding='utf-8').write(s)

# ---------------- GRANJA (primera vez) ----------------
AC = '#1f2a24'
body = (wrap_open(844)
 + '<div style="background: #1f2a24; color: #ffffff; padding: 28px 20px 22px; display: flex; flex-direction: column; gap: 6px">\n'
 + '<div style="font-size: 15px">Se hace una vez y se puede cambiar</div>\n<h1 style="margin: 0; font-size: 32px; line-height: 1.1; font-weight: 700">¿Qué granja es?</h1>\n</div>\n'
 + '<div style="padding: 20px 16px 24px; display: flex; flex-direction: column; gap: 22px">\n'
 + '<div style="display: flex; flex-direction: column; gap: 10px">\n<div style="font-size: 19px; font-weight: 700">¿Qué animales?</div>\n'
 + '<sc-for list="{{ especiesG }}" as="c" hint-placeholder-count="3"><button onClick="{{ c.pick }}" style="{{ c.style }}"><span style="font-size: 22px; font-weight: 700">{{ c.label }}</span><span style="font-size: 15px; font-weight: 400">{{ c.sub }}</span></button></sc-for>\n</div>\n'
 + '<sc-if value="{{ hayEsp }}" hint-placeholder-val="{{ true }}">\n<div style="display: flex; flex-direction: column; gap: 10px">\n<div style="font-size: 19px; font-weight: 700">{{ tipoPregunta }}</div>\n'
 + chips('tiposG', 3) + '</div>\n</sc-if>\n'
 + '<sc-if value="{{ listo }}" hint-placeholder-val="{{ false }}">\n<div style="display: flex; flex-direction: column; gap: 10px">\n<div style="font-size: 19px; font-weight: 700">¿Cuántas naves o salas tiene cada zona?</div>\n<div style="font-size: 15px; color: #3f4a44; line-height: 1.4">Así, al apuntar, se elige la nave exacta (por ejemplo, Cubrición 2). Pon 0 si no la tienes.</div>\n<sc-for list="{{ navesG }}" as="c" hint-placeholder-count="4"><div style="display: flex; align-items: center; justify-content: space-between; gap: 10px; background: #ffffff; border: 2px solid #d8d2bf; border-radius: 14px; padding: 8px 10px 8px 14px"><span style="font-size: 17px; font-weight: 700">{{ c.label }}</span><span style="display: flex; align-items: center; gap: 8px"><button onClick="{{ c.menos }}" aria-label="Una menos" style="width: 48px; height: 48px; border-radius: 12px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 26px; font-weight: 700">−</button><span style="min-width: 36px; text-align: center; font-size: 24px; font-weight: 700">{{ c.n }}</span><button onClick="{{ c.mas }}" aria-label="Una más" style="width: 48px; height: 48px; border-radius: 12px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 26px; font-weight: 700">+</button></span></div></sc-for>\n</div>\n</sc-if>\n'
 + '<sc-if value="{{ listo }}" hint-placeholder-val="{{ false }}">\n<a href="Main.dc.html" style="min-height: 60px; border-radius: 16px; background: #176b3a; color: #ffffff; font-size: 20px; font-weight: 700; display: flex; align-items: center; justify-content: center">Empezar</a>\n</sc-if>\n'
 + '<sc-if value="{{ noListo }}" hint-placeholder-val="{{ true }}">\n<div style="min-height: 60px; border-radius: 16px; background: #d8d2bf; color: #4a4a4a; font-size: 20px; font-weight: 700; display: flex; align-items: center; justify-content: center">Empezar</div>\n</sc-if>\n'
 + '<div style="background: #fff4cc; border-radius: 14px; padding: 14px 16px; font-size: 16px; line-height: 1.4">Con esto, cada registro enseña solo lo que pasa en tu granja. Se puede cambiar después desde «cambiar», en el inicio.</div>\n'
 + '</div>\n</div>\n')
js = r'''
blank() { return {}; }
renderVals() {
const s = this.state, T = this.tiposDe();
const big = (sel) => 'min-height: 72px; border-radius: 16px; padding: 10px 18px; text-align: left; display: flex; flex-direction: column; justify-content: center; gap: 2px; border: 2px solid ' + (sel ? '#176b3a; background: #176b3a; color: #ffffff' : '#cfc8b2; background: #ffffff; color: #1f2a24');
const sub = { Porcino: 'Madres, destete o cebo', Bovino: 'Carne o leche', Ovino: 'Carne o leche' };
return {
hayEsp: !!s.g, listo: !!s.g && !!s.gt, noListo: !(s.g && s.gt),
navesG: (s.g && s.gt ? this.navesDe(s.g + '|' + s.gt) : []).map((z) => { const k = s.g + '|' + s.gt; const put = (v) => { let g = {}; try { g = JSON.parse(window.localStorage.getItem('granja-naves') || '{}') || {}; } catch (e) {} g[k] = Object.assign({}, g[k] || {}, { [z[0]]: Math.max(0, Math.min(30, v)) }); try { window.localStorage.setItem('granja-naves', JSON.stringify(g)); } catch (e) {} this.setState({ t: Date.now() }); }; return { label: z[0], n: z[1], menos: () => put(z[1] - 1), mas: () => put(z[1] + 1) }; }),
tipoPregunta: s.g === 'Porcino' ? '¿Qué fase?' : '¿Carne o leche?',
especiesG: Object.keys(T).map((e) => ({ label: e, sub: sub[e], style: big(s.g === e), pick: () => this.setState({ g: e, gt: null }) })),
tiposG: (T[s.g] || T.Porcino).map((t) => ({ label: t, style: 'min-height: 56px; padding: 0 22px; border-radius: 28px; font-size: 19px; font-weight: 700; border: 2px solid ' + (s.gt === t ? '#176b3a; background: #176b3a; color: #ffffff' : '#cfc8b2; background: #ffffff; color: #1f2a24'), pick: () => { try { window.localStorage.setItem('granja-perfil', JSON.stringify({ esp: s.g, tipo: t })); } catch (e) {} this.setState({ gt: t }); } }))
};
}
'''
s = page('Qué granja es', 844, '#176b3a', body, js).replace("this.state = this.initProf();", "let pr = null; try { pr = JSON.parse(window.localStorage.getItem('granja-perfil') || 'null'); } catch (e) {} this.state = pr && pr.esp ? { g: pr.esp, gt: pr.tipo } : { g: null, gt: null };")
w('Granja.dc.html', s)

# ---------------- MAIN ----------------
def card(href, color, icon, title, subkey):
    return ('<a href="' + href + '" style="display: flex; align-items: center; gap: 14px; background: #ffffff; border: 2px solid #d8d2bf; border-radius: 16px; padding: 14px 16px; min-height: 76px; box-sizing: border-box; color: #1f2a24">\n'
     '<span style="width: 48px; height: 48px; border-radius: 12px; background: ' + color + '; display: flex; align-items: center; justify-content: center; flex-shrink: 0"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" aria-hidden="true">' + icon + '</svg></span>\n'
     '<span style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 20px; font-weight: 700">' + title + '</span><span style="font-size: 15px; color: #3f4a44">{{ ' + subkey + ' }}</span></span>\n</a>\n')
body = (wrap_open(1040)
 + '<div style="background: #1f2a24; color: #ffffff; padding: 24px 20px 20px; display: flex; flex-direction: column; gap: 8px">\n'
 + '<div style="font-size: 15px">Hoy, 18 de diciembre</div>\n<h1 style="margin: 0; font-size: 32px; line-height: 1.1; font-weight: 700">¿Qué vas a apuntar?</h1>\n'
 + '<a href="Granja.dc.html" style="align-self: flex-start; min-height: 40px; padding: 0 14px; border-radius: 20px; border: 2px solid rgba(255,255,255,0.7); background: rgba(255,255,255,0.14); color: #ffffff; font-size: 16px; font-weight: 700; display: flex; align-items: center">{{ perfil }} · cambiar</a>\n'
 + '</div>\n<div style="padding: 18px 16px 24px; display: flex; flex-direction: column; gap: 12px">\n'
 + card('Bajas.dc.html', '#a63a1f', '<path d="M12 4v16M4 12h16" transform="rotate(45 12 12)"/>', 'Bajas', 'subBajas')
 + card('Movimientos.dc.html', '#5b3a86', '<path d="M4 8h14l-3-3M20 16H6l3 3"/>', 'Entradas y salidas', 'subMov')
 + card('Limpieza.dc.html', '#1d5f86', '<path d="M12 3c3 4 6 7 6 11a6 6 0 0 1-12 0c0-4 3-7 6-11z"/>', 'Limpieza y plagas', 'subLim')
 + card('Ambiente.dc.html', '#0f6e6e', '<path d="M10 14V5a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0z"/>', 'Ambiente', 'subAmb')
 + card('Mantenimiento.dc.html', '#176b3a', '<path d="M14 6a4 4 0 0 0 5 5l-9 9a2 2 0 0 1-3-3l9-9a4 4 0 0 0-2-2z"/>', 'Mantenimiento', 'subMan')
 + card('Incidencias.dc.html', '#8a5a00', '<path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17v.5"/>', 'Incidencias', 'subInc')
 + '<a href="Exportar.dc.html" style="margin-top: 6px; min-height: 56px; border-radius: 14px; border: 2px solid #1f2a24; background: transparent; color: #1f2a24; font-size: 18px; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 10px"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#1f2a24" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>Exportar registros</a>\n'
 + '<div style="margin-top: 6px; background: #fff4cc; border-radius: 14px; padding: 14px 16px; font-size: 16px; line-height: 1.4">La fecha y quién lo apunta se ponen solos. Casi todo es tocar botones; solo se escribe si eliges «Otro».</div>\n'
 + '</div>\n</div>\n')
js = r'''
blank() { return {}; }
renderVals() {
const s = this.state, por = s.esp === 'Porcino', leche = s.tipo === 'Leche';
return {
perfil: s.esp + ' · ' + s.tipo,
subBajas: 'Muertos y sacrificados',
subMov: por ? 'Animales que llegan o se van · con foto de la guía' : 'Nacimientos, compras y ventas',
subLim: leche ? 'Sala de ordeño, naves, insectos y ratas' : 'Lavar, desinfectar, insectos y ratas',
subAmb: por ? 'Temperatura, ventilación, calefacción y gases' : 'Temperatura, calor y ventilación',
subMan: leche ? 'Ordeño, tanque y demás equipos' : 'Revisiones y arreglos de equipos',
subInc: 'Algo ha fallado o ha pasado algo raro'
};
}
'''
w('Main.dc.html', page('Qué vas a apuntar', 1040, '#176b3a', body, js))
print('ok3')
