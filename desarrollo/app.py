import re, json, sys, os, time
D = 'C:/Users/quiqu/AppData/Local/Temp/claude/s/425550053111/scratchpad/canvas/project/'
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
VER = time.strftime('%Y%m%d%H%M')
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

def rep(n, a, b, count=1):
    assert a in tpls[n], (n, a)
    tpls[n] = tpls[n].replace(a, b, count)

# Textos que en la versión de prueba no son verdad todavía
rep('Movimientos', 'O haz una foto a los crotales y la app los lee.', 'Más adelante, la app leerá los crotales de la foto de la guía.')
rep('Bajas', 'O haz una foto al crotal y la app lo lee.', 'Escríbelo tal como viene en el crotal.')
rep('Mantenimiento', '+ Nota de voz o foto (opcional)', '+ Foto (opcional)')
rep('Incidencias', '+ Cuéntalo con una nota de voz o foto', '+ Foto (opcional)')
rep('Main', 'La fecha y quién lo apunta se ponen solos. Casi todo es tocar botones; solo se escribe si eliges «Otro».',
    'Versión de prueba: lo que apuntes se guarda solo en este móvil. La fecha y la hora se ponen solas.')
rep('Exportar', '✓ Apuntado', '✓ Listo')
# Historial en el inicio
hist_card = ('<a href="Historial.dc.html" style="display: flex; align-items: center; gap: 14px; background: #1f2a24; border-radius: 16px; padding: 14px 16px; min-height: 68px; box-sizing: border-box; color: #ffffff">\n'
 '<span style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 19px; font-weight: 700">Lo apuntado</span><span style="font-size: 15px">{{ subHist }}</span></span>\n</a>\n')
rep('Main', '<a href="Bajas.dc.html"', hist_card + '<a href="Bajas.dc.html"')
# Exportar: botón para enviar el archivo ya preparado
rep('Exportar', '<button onClick="{{ again }}"', '<sc-if value="{{ listoEnviar }}" hint-placeholder-val="{{ false }}">\n<button onClick="{{ enviar }}" style="min-height: 60px; border-radius: 16px; border: none; background: #176b3a; color: #ffffff; font-size: 20px; font-weight: 700">{{ enviarTxt }}</button>\n</sc-if>\n<button onClick="{{ again }}"')

tpls['Historial'] = '''<div style="width: 100%; max-width: 480px; margin: 0 auto; min-height: 100vh; box-sizing: border-box; background: #f4f1e8; font-family: 'Atkinson Hyperlegible', system-ui, sans-serif; color: #1f2a24; display: flex; flex-direction: column">
<div style="background: #1f2a24; color: #ffffff; padding: 16px 20px 18px; display: flex; flex-direction: column; gap: 6px">
<a href="Main.dc.html" style="font-size: 16px; font-weight: 700; min-height: 32px; display: flex; align-items: center">← Inicio</a>
<h1 style="margin: 0; font-size: 30px; line-height: 1.1; font-weight: 700">Lo apuntado</h1>
<div style="font-size: 15px">{{ total }}</div>
</div>
<div style="padding: 16px 16px 24px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-wrap: wrap; gap: 8px">
<sc-for list="{{ filtros }}" as="c" hint-placeholder-count="7"><button onClick="{{ c.pick }}" style="{{ c.style }}">{{ c.label }}</button></sc-for>
</div>
<sc-if value="{{ vacio }}" hint-placeholder-val="{{ false }}">
<div style="background: #ffffff; border-radius: 14px; padding: 18px; font-size: 17px; line-height: 1.4">Todavía no hay nada apuntado aquí.</div>
</sc-if>
<sc-for list="{{ items }}" as="c" hint-placeholder-count="3">
<div style="{{ c.cardStyle }}">
<div style="display: flex; justify-content: space-between; gap: 10px; font-size: 15px; color: #3f4a44"><span style="font-weight: 700; color: #1f2a24">{{ c.reg }}</span><span>{{ c.cuando }}</span></div>
<div style="font-size: 17px; line-height: 1.4">{{ c.resumen }}</div>
<div style="font-size: 14px; color: #3f4a44">{{ c.extra }}</div>
<button onClick="{{ c.borrar }}" style="{{ c.borrarStyle }}">{{ c.borrarTxt }}</button>
</div>
</sc-for>
</div>
</div>'''
HIST_JS = r'''"Historial": (function (DCLogic) {
class Component extends DCLogic {
constructor(p) { super(p); this.state = { f: 'Todos', borrando: null, n: 0 }; }
renderVals() {
const s = this.state, recs = DB.recs().slice().reverse();
const regs = ['Todos'].concat(Object.keys(NOMBRES));
const lista = recs.filter((r) => s.f === 'Todos' || r.reg === s.f);
const chip = (sel) => 'min-height: 44px; padding: 0 14px; border-radius: 22px; font-size: 16px; font-weight: 700; border: 2px solid ' + (sel ? '#1f2a24; background: #1f2a24; color: #ffffff' : '#cfc8b2; background: #ffffff; color: #1f2a24');
return {
total: recs.length === 1 ? '1 apunte en este móvil' : recs.length + ' apuntes en este móvil',
filtros: regs.map((r) => ({ label: r === 'Todos' ? 'Todos' : NOMBRES[r], style: chip(s.f === r), pick: () => this.setState({ f: r }) })),
vacio: lista.length === 0,
items: lista.slice(0, 200).map((r) => { const b = s.borrando === r.id; return {
reg: NOMBRES[r.reg], cuando: fechaCorta(r.fecha), resumen: r.resumen,
extra: [r.esp + ' · ' + r.tipo, r.fotos ? r.fotos + (r.fotos === 1 ? ' foto' : ' fotos') : '', r.abierto ? 'Pendiente' : (r.cerrado ? 'Arreglado ' + fechaCorta(r.cerrado) : '')].filter(Boolean).join(' · '),
cardStyle: 'background: #ffffff; border-radius: 14px; padding: 14px 16px; display: flex; flex-direction: column; gap: 6px; border-left: 6px solid ' + (COLORES[r.reg] || '#1f2a24'),
borrarTxt: b ? 'Sí, borrar para siempre' : 'Borrar',
borrarStyle: 'align-self: flex-start; min-height: 40px; padding: 0 12px; border-radius: 10px; font-size: 15px; font-weight: 700; ' + (b ? 'border: none; background: #a63a1f; color: #ffffff' : 'border: 2px solid #cfc8b2; background: transparent; color: #3f4a44'),
borrar: () => { if (!b) return this.setState({ borrando: r.id }); borrarRegistro(r); this.setState({ borrando: null, n: s.n + 1 }); }
}; })
};
}
}
return Component;
})(DCLogic)'''

CORREO_URL = open('correo-url.txt').read().strip() if os.path.exists('correo-url.txt') else ''
RUNTIME = open('runtime.js', encoding='utf-8').read().replace('__CORREO_URL__', CORREO_URL)
html = ('''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#1f2a24">
<title>Registros de granja</title>
<meta name="description" content="Registros diarios de la granja: bajas, entradas y salidas, limpieza, ambiente, mantenimiento e incidencias.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.8.2/jspdf.plugin.autotable.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>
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
const VERSION = "''' + VER + '''";
const TPL = ''' + json.dumps(tpls, ensure_ascii=False).replace('</', '<\\/') + ''';
''' + RUNTIME.split('/*SCREENS*/')[0] + '''
const SCREENS = {
''' + ',\n'.join(comps) + ',\n' + HIST_JS + '''
};
''' + RUNTIME.split('/*SCREENS*/')[1] + '''
</script>
</body>
</html>
''')
open(OUT + '/index.html', 'w', encoding='utf-8').write(html)
open(OUT + '/sw.js', 'w', encoding='utf-8').write(open('sw.js', encoding='utf-8').read().replace('__VER__', VER))
json.dump({"name": "Registros de granja", "short_name": "Registros", "start_url": "./", "scope": "./", "display": "standalone",
           "background_color": "#f4f1e8", "theme_color": "#1f2a24", "lang": "es",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(OUT + '/manifest.webmanifest', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from PIL import Image, ImageDraw
for sz in (192, 512):
    im = Image.new('RGB', (sz, sz), '#176b3a'); d = ImageDraw.Draw(im); u = sz / 24
    # libreta con renglones
    d.rounded_rectangle([6.5*u, 4.5*u, 17.5*u, 19.5*u], radius=1.6*u, fill='#f4f1e8')
    for y in (8.5, 11.5, 14.5):
        d.rounded_rectangle([9*u, y*u, 15*u, (y+1.1)*u], radius=0.5*u, fill='#176b3a')
    d.rounded_rectangle([9*u, 17*u, 12.5*u, 18.1*u], radius=0.5*u, fill='#a63a1f')
    im.save(OUT + '/icon-%d.png' % sz)
print('ok', VER)
