/**
 * Registros de granja · envío de correos (versión de prueba).
 * Se publica como aplicación web desde el Gmail de la app:
 *   Ejecutar como: yo · Quién tiene acceso: cualquier usuario.
 * La app le manda el PDF o el Excel y este script lo envía desde el Gmail de la app,
 * con el nombre de la granja como remitente y «Responder a» el correo de quien lo envía.
 *
 * Límites para que nadie lo use para otra cosa mientras no haya inicio de sesión:
 * solo PDF o Excel, texto corto sin enlaces, pocos envíos al día y por destinatario.
 */
const LIMITE_DIA = 60;           // envíos al día en total
const LIMITE_DESTINATARIO = 10;  // envíos al día al mismo correo
const MAX_BYTES = 18 * 1024 * 1024;
const TIPOS = {
  pdf: 'application/pdf',
  xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
};

function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    const para = limpiar(d.para, 120).toLowerCase();
    const responder = limpiar(d.responder, 120).toLowerCase();
    const granja = limpiar(d.granja, 80) || 'Una granja';
    const asunto = limpiar(d.asunto, 150) || 'Registros de la granja';
    const cuerpo = String(d.cuerpo || '').slice(0, 1500);
    const ext = String(d.ext || '').toLowerCase();
    if (!esCorreo(para)) return salida({ ok: false, error: 'El correo del destinatario no es válido.' });
    if (responder && !esCorreo(responder)) return salida({ ok: false, error: 'Tu correo no es válido.' });
    if (!TIPOS[ext]) return salida({ ok: false, error: 'Solo se pueden enviar PDF o Excel.' });
    if (/https?:|www\./i.test(cuerpo + asunto + granja)) return salida({ ok: false, error: 'El mensaje no puede llevar enlaces.' });
    const bytes = Utilities.base64Decode(String(d.archivo || ''));
    if (!bytes.length || bytes.length > MAX_BYTES) return salida({ ok: false, error: 'El archivo pesa demasiado. Prueba a exportarlo sin fotos o con menos fechas.' });
    const cabecera = String.fromCharCode.apply(null, bytes.slice(0, 4).map(function (b) { return b & 255; }));
    if ((ext === 'pdf' && cabecera.indexOf('%PDF') !== 0) || (ext === 'xlsx' && cabecera.indexOf('PK') !== 0)) return salida({ ok: false, error: 'El archivo no es un PDF o Excel válido.' });

    const lock = LockService.getScriptLock(); lock.waitLock(10000);
    try {
      const props = PropertiesService.getScriptProperties();
      const hoy = Utilities.formatDate(new Date(), 'Europe/Madrid', 'yyyyMMdd');
      const total = Number(props.getProperty('t' + hoy) || 0);
      const alMismo = Number(props.getProperty('d' + hoy + para) || 0);
      if (total >= LIMITE_DIA || MailApp.getRemainingDailyQuota() < 1) return salida({ ok: false, error: 'Hoy ya se han enviado demasiados correos. Prueba mañana o mándalo por WhatsApp.' });
      if (alMismo >= LIMITE_DESTINATARIO) return salida({ ok: false, error: 'Hoy ya se han enviado muchos correos a esa dirección.' });
      const opciones = {
        to: para,
        subject: asunto,
        body: cuerpo,
        name: granja + ' (vía Registros de granja)',
        attachments: [Utilities.newBlob(bytes, TIPOS[ext], 'registros-granja.' + ext)]
      };
      if (responder) opciones.replyTo = responder;
      MailApp.sendEmail(opciones);
      props.setProperty('t' + hoy, String(total + 1));
      props.setProperty('d' + hoy + para, String(alMismo + 1));
    } finally { lock.releaseLock(); }
    return salida({ ok: true });
  } catch (err) {
    return salida({ ok: false, error: 'No se ha podido enviar: ' + err.message });
  }
}

function doGet() { return salida({ ok: true, servicio: 'Registros de granja · correo' }); }

function limpiar(x, n) { return String(x || '').replace(/[\r\n<>]/g, ' ').trim().slice(0, n); }
function esCorreo(x) { return /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(x); }
function salida(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

/** Ejecutar una vez a mano para dar permiso de envío y borrar contadores viejos. */
function prepararPermisos() {
  const props = PropertiesService.getScriptProperties();
  const hoy = Utilities.formatDate(new Date(), 'Europe/Madrid', 'yyyyMMdd');
  Object.keys(props.getProperties()).forEach(function (k) { if (k.slice(1, 9) < hoy) props.deleteProperty(k); });
  Logger.log('Correos que quedan hoy: ' + MailApp.getRemainingDailyQuota());
}
