# Piezas comunes de las pantallas de la maqueta
def head(title):
    return '''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>''' + title + '''</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#ffffff;text-decoration:none}a:hover{color:#ffd21f}
button,input{font-family:inherit;cursor:pointer}
</style>
</helmet>
'''

def wrap_open(h):
    return '<div style="width: 390px; min-height: %dpx; box-sizing: border-box; background: #f4f1e8; font-family: \'Atkinson Hyperlegible\', system-ui, sans-serif; color: #1f2a24; display: flex; flex-direction: column">\n' % h

def header(title, ac):
    return ('<div style="background: AC; color: #ffffff; padding: 16px 20px 18px; display: flex; flex-direction: column; gap: 8px">\n'
    '<a href="Main.dc.html" style="font-size: 16px; font-weight: 700; min-height: 32px; display: flex; align-items: center">← Inicio</a>\n'
    '<h1 style="margin: 0; font-size: 30px; line-height: 1.1; font-weight: 700">' + title + '</h1>\n'
    '<button onClick="{{ togglePerfil }}" style="align-self: flex-start; min-height: 40px; padding: 0 14px; border-radius: 20px; border: 2px solid rgba(255,255,255,0.7); background: rgba(255,255,255,0.14); color: #ffffff; font-size: 16px; font-weight: 700">{{ perfil }} · cambiar</button>\n'
    '</div>\n'
    '<sc-if value="{{ perfilAbierto }}" hint-placeholder-val="{{ false }}">\n'
    '<div style="background: #ffffff; border-bottom: 2px solid #d8d2bf; padding: 16px; display: flex; flex-direction: column; gap: 10px">\n'
    '<div style="font-size: 17px; font-weight: 700">¿Qué animales tiene la granja?</div>\n'
    + chips('especies', 3) +
    '<div style="font-size: 17px; font-weight: 700">{{ tipoPregunta }}</div>\n'
    + chips('tiposPerfil', 3) +
    '<button onClick="{{ togglePerfil }}" style="min-height: 48px; border-radius: 12px; border: none; background: AC; color: #ffffff; font-size: 17px; font-weight: 700">Listo</button>\n'
    '</div>\n</sc-if>\n').replace('AC', ac)

def chips(lst, n, grid=False):
    box = 'display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px' if grid else 'display: flex; flex-wrap: wrap; gap: 8px'
    return ('<div style="' + box + '">\n<sc-for list="{{ ' + lst + ' }}" as="c" hint-placeholder-count="' + str(n) + '"><button onClick="{{ c.pick }}" style="{{ c.style }}">{{ c.label }}</button></sc-for>\n</div>\n')

def q(title, lst, n, grid=False, extra=''):
    return ('<div style="display: flex; flex-direction: column; gap: 8px">\n<div style="font-size: 18px; font-weight: 700">' + title + '</div>\n'
            + chips(lst, n, grid) + extra + '</div>\n')

def inp(flag, txt, label, ac, placeholder='Escríbelo'):
    s = ('<label style="display: flex; flex-direction: column; gap: 6px; font-size: 16px">' + label + '<input value="{{ ' + txt + '.value }}" onChange="{{ ' + txt + '.onChange }}" placeholder="' + placeholder + '" style="min-height: 52px; border-radius: 12px; border: 2px solid ' + ac + '; padding: 0 14px; font-size: 17px; cursor: text"></label>\n')
    if flag:
        return '<sc-if value="{{ ' + flag + ' }}" hint-placeholder-val="{{ false }}">\n' + s + '</sc-if>\n'
    return s

def saved_block(ac, tint, again_label):
    return ('<sc-if value="{{ saved }}" hint-placeholder-val="{{ false }}">\n'
    '<div style="padding: 24px 16px; display: flex; flex-direction: column; gap: 16px">\n'
    '<div style="background: ' + tint + '; border: 2px solid ' + ac + '; border-radius: 16px; padding: 20px; display: flex; flex-direction: column; gap: 8px">\n'
    '<div style="font-size: 22px; font-weight: 700">✓ Apuntado</div>\n'
    '<div style="font-size: 17px; line-height: 1.4">{{ summary }}</div>\n'
    '<div style="font-size: 15px; color: #3f4a44; line-height: 1.4">{{ aviso }}</div>\n'
    '</div>\n'
    '<button onClick="{{ again }}" style="min-height: 56px; border-radius: 14px; border: 2px solid ' + ac + '; background: #ffffff; color: ' + ac + '; font-size: 18px; font-weight: 700">' + again_label + '</button>\n'
    '</div>\n</sc-if>\n')

def stepper(val, menos, mas, label=None, big=True):
    sz = 56 if big else 52
    s = '<div style="display: flex; align-items: center; gap: 12px">\n'
    if label: s += '<span style="font-size: 16px">' + label + '</span>\n'
    s += ('<button onClick="{{ ' + menos + ' }}" aria-label="Menos" style="width: %dpx; height: %dpx; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 28px; font-weight: 700">−</button>\n' % (sz, sz)
          + '<div style="min-width: 64px; text-align: center; font-size: 32px; font-weight: 700">{{ ' + val + ' }}</div>\n'
          + '<button onClick="{{ ' + mas + ' }}" aria-label="Más" style="width: %dpx; height: %dpx; border-radius: 14px; border: 2px solid #cfc8b2; background: #ffffff; color: #1f2a24; font-size: 28px; font-weight: 700">+</button>\n</div>\n' % (sz, sz))
    return s

PHOTO = lambda t: '<button style="min-height: 52px; border-radius: 14px; border: 2px dashed #9aa79d; background: transparent; color: #1f2a24; font-size: 16px; font-weight: 700">' + t + '</button>\n'
GUARDAR = '<button onClick="{{ guardar }}" style="{{ guardarStyle }}">Guardar</button>\n'

COMMON_JS = r'''
tiposDe() { return { Porcino: ['Madres', 'Destete', 'Cebo'], Bovino: ['Leche', 'Carne'], Ovino: ['Leche', 'Carne'] }; }
loadProf() { const T = this.tiposDe(); try { const v = JSON.parse(window.localStorage.getItem('granja-perfil') || 'null'); if (v && T[v.esp] && T[v.esp].indexOf(v.tipo) >= 0) return v; } catch (e) {} return { esp: 'Porcino', tipo: 'Cebo' }; }
initProf() { const pr = this.loadProf(); try { window.addEventListener('storage', (e) => { if (e.key === 'granja-perfil') { const v = this.loadProf(); this.setState(Object.assign({ esp: v.esp, tipo: v.tipo }, this.blank(v.esp, v.tipo))); } }); } catch (e) {} return Object.assign({ esp: pr.esp, tipo: pr.tipo, perfilAbierto: false }, this.blank(pr.esp, pr.tipo)); }
setProf(esp, tipo) { try { window.localStorage.setItem('granja-perfil', JSON.stringify({ esp, tipo })); } catch (e) {} this.setState(Object.assign({ esp, tipo }, this.blank(esp, tipo))); }
chip(sel) { return 'min-height: 48px; padding: 0 16px; border-radius: 24px; font-size: 17px; font-weight: 700; border: 2px solid ' + (sel ? this.ac + '; background: ' + this.ac + '; color: #ffffff' : '#cfc8b2; background: #ffffff; color: #1f2a24'); }
one(xs, key, extra) { return xs.map((x) => ({ label: x, style: this.chip(this.state[key] === x), pick: () => this.setState(Object.assign({ [key]: x }, extra || {})) })); }
multi(xs, key) { const cur = this.state[key]; return xs.map((x) => ({ label: x, style: this.chip(cur.indexOf(x) >= 0), pick: () => this.setState({ [key]: cur.indexOf(x) >= 0 ? cur.filter((y) => y !== x) : cur.concat(x) }) })); }
txt(key) { return { value: this.state[key], onChange: (e) => this.setState({ [key]: e.target.value }) }; }
otro(v) { return v === 'Otro' || v === 'Otra' || v === 'Otro sitio' || v === 'Otra cosa'; }
filled(v, t) { return !!v && (!this.otro(v) || (t || '').trim() !== ''); }
val(v, t) { return (this.otro(v) ? t : v) || ''; }
zonasDe(k) { return { 'Porcino|Madres': [['Cubrición', 1], ['Gestación', 1], ['Maternidad', 1], ['Enfermería', 1]], 'Porcino|Destete': [['Sala', 3], ['Enfermería', 1]], 'Porcino|Cebo': [['Nave', 4], ['Enfermería', 1]], 'Bovino|Leche': [['Vacas en ordeño', 1], ['Secas', 1], ['Recría', 1], ['Terneros lactantes', 1], ['Enfermería', 1]], 'Bovino|Carne': [['Patio', 3], ['Enfermería', 1]], 'Ovino|Leche': [['Ordeño', 1], ['Paridera', 1], ['Corderos', 1], ['Recría', 1], ['Enfermería', 1]], 'Ovino|Carne': [['Aprisco', 1], ['Paridera', 1], ['Cebadero de corderos', 1], ['Enfermería', 1]] }[k]; }
navesDe(k) { let g = {}; try { g = JSON.parse(window.localStorage.getItem('granja-naves') || '{}') || {}; } catch (e) {} const m = g[k] || {}; return (this.zonasDe(k) || []).map((z) => [z[0], typeof m[z[0]] === 'number' ? m[z[0]] : z[1]]); }
lugaresDe(k) { const out = []; this.navesDe(k).forEach((z) => { const gen = z[0] === 'Nave' || z[0] === 'Sala' || z[0] === 'Patio'; if (z[1] === 1 && !gen) out.push(z[0]); else for (let i = 1; i <= z[1]; i++) out.push(z[0] + ' ' + i); }); return out.length ? out : this.zonasDe(k).map((z) => z[0]); }
zonaDe(lugar) { return String(lugar || '').replace(/ \d+$/, ''); }
perfilVals() { const s = this.state, T = this.tiposDe(); return { perfil: s.esp + ' · ' + s.tipo, perfilAbierto: s.perfilAbierto, togglePerfil: () => this.setState({ perfilAbierto: !s.perfilAbierto }), especies: Object.keys(T).map((e) => ({ label: e, style: this.chip(s.esp === e), pick: () => this.setProf(e, T[e].indexOf(s.tipo) >= 0 ? s.tipo : T[e][0]) })), tipoPregunta: s.esp === 'Porcino' ? '¿Qué fase?' : '¿Carne o leche?', tiposPerfil: T[s.esp].map((t) => ({ label: t, style: this.chip(s.tipo === t), pick: () => this.setProf(s.esp, t) })) }; }
btn(ok) { return 'min-height: 60px; border-radius: 16px; border: none; font-size: 20px; font-weight: 700; ' + (ok ? 'background: ' + this.ac + '; color: #ffffff' : 'background: #d8d2bf; color: #4a4a4a'); }
'''

def page(title, h, ac, body, js):
    return (head(title) + body + '</x-dc>\n<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":390,"height":%d}}\'>\n' % h
            + 'class Component extends DCLogic {\nconstructor(p) { super(p); this.ac = \'' + ac + '\'; this.state = this.initProf(); }\n'
            + COMMON_JS.strip() + '\n' + js.strip() + '\n}\n</script>\n</body>\n</html>\n')

def reg(title, h, ac, tint, again, form):
    body = (wrap_open(h) + header(title, ac) + saved_block(ac, tint, again)
            + '<sc-if value="{{ editing }}" hint-placeholder-val="{{ true }}">\n<div style="padding: 16px 16px 24px; display: flex; flex-direction: column; gap: 20px">\n'
            + form + '</div>\n</sc-if>\n</div>\n')
    return body
