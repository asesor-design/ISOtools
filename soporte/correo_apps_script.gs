/**
 * ISOtools · envío de recordatorios de STARTEC.
 * El robot de GitHub envía aquí el correo ya armado y Google lo despacha con MailApp.
 * Publicar: Implementar → Nueva implementación → Aplicación web →
 *           Ejecutar como: Yo · Quién tiene acceso: Cualquier persona.
 * Cambiar el código sin cambiar la dirección: Implementar → Administrar implementaciones →
 *           lápiz (editar) → Versión: Nueva versión → Implementar.
 */
const TOKEN = 'ESCRIBA-AQUI-SU-TOKEN';      // el mismo valor que «token» en los secretos
const DOMINIOS = ['startec.com.ec'];        // se envía a cualquier correo de estos dominios
// Correos de fuera de STARTEC que también pueden recibir (uno por línea, en minúsculas).
// Solo estas direcciones: así, aunque alguien obtuviera el token, no podría usar este
// envío para escribirle a cualquier persona.
const EXTERNOS = [
  'correo.de.la.contadora@ejemplo.com',
];

function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.token !== TOKEN) return salida_({ok: false, error: 'token incorrecto'});
    const destinos = String(d.to).split(',').map(x => x.trim()).filter(Boolean);
    const permitido = x => {
      const c = x.toLowerCase();
      return DOMINIOS.some(dom => c.endsWith('@' + dom)) || EXTERNOS.includes(c);
    };
    const ajenos = destinos.filter(x => !permitido(x));
    if (!destinos.length || ajenos.length) return salida_({ok: false, error: 'destino no permitido: ' + ajenos.join(', ')});
    MailApp.sendEmail({to: destinos.join(','), subject: d.subject, htmlBody: d.html, name: d.name || 'STARTEC S.A.'});
    return salida_({ok: true, restantes: MailApp.getRemainingDailyQuota()});
  } catch (err) {
    return salida_({ok: false, error: String(err)});
  }
}

/** Ejecútela una vez desde el editor para autorizar el envío de correos. */
function probar() {
  MailApp.sendEmail(Session.getActiveUser().getEmail(), 'ISOtools · prueba de Apps Script', 'Funciona.');
}

function salida_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
