"""
Recordatorio de certificados por renovar.

Se ejecuta desde GitHub Actions, NO desde la aplicación web: Streamlit solo
corre código cuando alguien abre la página, así que un aviso programado no
puede vivir ahí dentro.

Reparto del correo
    · Cada supervisor recibe solo lo de los colaboradores a su cargo.
    · El administrador recibe el consolidado completo.
    · Los colaboradores inactivos quedan fuera de los avisos de vencimiento,
      pero se listan aparte cuando cumplen el plazo de retención.

Uso local:  python notificar.py --prueba     (calcula y muestra, sin enviar)
"""

import os
import sys
import json
import smtplib
from email.message import EmailMessage
from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials

import ajustes as cfg
import reglas as r

ALCANCES = ["https://www.googleapis.com/auth/spreadsheets"]


# ==========================================================================================
# ENTORNO
# ==========================================================================================
def _secretos_streamlit():
    """
    Lee el secreto STREAMLIT_SECRETS: una copia exacta de los secretos de la app en
    Streamlit (formato TOML). Así se configura un solo secreto en GitHub en lugar de siete.
    """
    texto = os.environ.get("STREAMLIT_SECRETS", "").strip()
    if not texto:
        return {}
    try:
        import tomllib
        return tomllib.loads(texto)
    except Exception as e:
        print(f"[ERROR] El secreto STREAMLIT_SECRETS no se pudo leer como TOML: {e}")
        sys.exit(1)


SECRETOS = _secretos_streamlit()
CORREO = SECRETOS.get("correo", {})
#  Equivalencias entre las variables antiguas y el bloque [correo] de los secretos
CLAVES_CORREO = {"SMTP_USER": "usuario", "SMTP_PASSWORD": "clave", "SMTP_HOST": "servidor",
                 "SMTP_PORT": "puerto", "CORREO_ADMIN": "administrador"}


def variable(nombre, obligatoria=True, defecto=""):
    valor = os.environ.get(nombre, "") or str(CORREO.get(CLAVES_CORREO.get(nombre, ""), "") or "") or defecto
    if obligatoria and not valor:
        print(f"[ERROR] Falta el dato {nombre}. Agregue el secreto STREAMLIT_SECRETS en GitHub "
              f"(Settings → Secrets and variables → Actions) con el bloque [correo] completo.")
        sys.exit(1)
    return valor


def credencial_google():
    """La cuenta de servicio: del bloque [gcp_service_account] o del JSON antiguo."""
    if "gcp_service_account" in SECRETOS:
        return dict(SECRETOS["gcp_service_account"])
    texto = os.environ.get("GCP_SERVICE_ACCOUNT", "").strip()
    if not texto:
        #  Sin configurar no es un fallo: se avisa en GitHub y se termina en verde,
        #  para no llenar el correo de «All jobs have failed».
        print("::warning title=Recordatorios sin configurar::Falta el secreto STREAMLIT_SECRETS en GitHub "
              "(Settings → Secrets and variables → Actions). No se enviaron recordatorios.")
        sys.exit(0)
    return json.loads(texto)


def libro():
    """Abre la hoja con la credencial de la cuenta de servicio."""
    cliente = gspread.authorize(
        Credentials.from_service_account_info(credencial_google(), scopes=ALCANCES))
    return cliente.open_by_key(os.environ.get("SHEET_ID") or SECRETOS.get("sheet_id") or cfg.SHEET_ID)


def leer(hoja):
    """Filas de una pestaña como lista de diccionarios, sin filas vacías."""
    valores = hoja.get_all_values()
    if len(valores) < 2:
        return []
    cabecera = valores[0]
    ancho = len(cabecera)
    filas = []
    for fila in valores[1:]:
        fila = (fila + [""] * ancho)[:ancho]
        if any(str(v).strip() for v in fila):
            filas.append(dict(zip(cabecera, fila)))
    return filas


# ==========================================================================================
# CÁLCULO
# ==========================================================================================
def _norm(texto):
    """Nombre comparable: sin tildes, sin mayúsculas y sin importar el orden de las palabras."""
    import unicodedata
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(sorted(t.split()))


def cadena_superiores(supervisor, fichas_por_nombre, correos, niveles=3):
    """
    Correos de los jefes del supervisor (escalamiento por jerarquía): si el supervisor
    de un técnico tiene a su vez un supervisor en su ficha (p. ej. la Jefa de
    Operaciones), ese jefe también recibe el aviso de ese equipo.
    """
    correos_norm = {_norm(k): v for k, v in correos.items()}
    salida, actual, vistos = [], supervisor, {_norm(supervisor)}
    for _ in range(niveles):
        ficha = fichas_por_nombre.get(_norm(actual))
        jefe = str((ficha or {}).get("Supervisor", "")).strip()
        if not jefe or _norm(jefe) in vistos:
            break
        vistos.add(_norm(jefe))
        correo = correos_norm.get(_norm(jefe), "")
        if correo:
            salida.append(correo)
        actual = jefe
    return salida


def recopilar():
    """
    Devuelve (avisos, purgas).

    `avisos` son los documentos vigentes de colaboradores activos cuyo plazo
    entra en el umbral configurado, ya vencidos incluidos. Se descartan los
    registros reemplazados: solo importa el documento actual de cada persona.
    """
    lb = libro()

    try:
        #  La cédula se indexa normalizada: Google Sheets guarda «0104567890»
        #  como número y le quita el cero, de modo que la ficha y el documento
        #  pueden no coincidir carácter a carácter.
        fichas = {r.clave_cedula(f.get("Cedula")): f
                  for f in leer(lb.worksheet(cfg.HOJA_COLABORADORES))}
    except gspread.WorksheetNotFound:
        fichas = {}
    correos, admins = {}, []
    try:
        for s in leer(lb.worksheet(cfg.HOJA_SUPERVISORES)):
            nombre = str(s.get("Nombre", "")).strip()
            correo = str(s.get("Correo", "")).strip()
            perfil = str(s.get("Rol", "")).strip().upper()
            #  Ante un nombre repetido gana la entrada que sí tiene correo.
            if nombre and (nombre not in correos or (not correos[nombre] and correo)):
                correos[nombre] = correo
            if correo and perfil == cfg.PERFIL_ADMIN.upper():
                admins.append(correo)
    except gspread.WorksheetNotFound:
        pass

    fichas_por_nombre = {_norm(f.get("Nombre")): f for f in fichas.values()}

    try:
        documentos = leer(lb.get_worksheet_by_id(int(cfg.SHEET_GID)))
    except Exception:
        documentos = leer(lb.worksheet(cfg.NOMBRE_HOJA))

    umbral = max(cfg.DIAS_AVISO)
    avisos = []
    conteo = {"total": len(documentos), "reemplazados": 0, "inactivos": 0,
              "sin_fecha": 0, "lejanos": 0}

    for doc in documentos:
        if str(doc.get("Vigencia_Registro", "ACTUAL")).strip().upper() == "REEMPLAZADO":
            conteo["reemplazados"] += 1
            continue

        cedula = str(doc.get("Cedula", "")).strip()
        ficha = fichas.get(r.clave_cedula(cedula), {})
        if str(ficha.get("Estado", cfg.ACTIVO)).strip().upper() == cfg.INACTIVO:
            conteo["inactivos"] += 1
            continue

        caducidad = r.caducidad_efectiva(doc.get("Tipo_Documento"), doc.get("Fecha_Emision"),
                                         doc.get("Fecha_Caducidad"))
        tipo_doc = str(doc.get("Tipo_Documento", "")).strip()
        dias, estado = r.calcular_estado(caducidad, doc.get("Fecha_Revision"), tipo=tipo_doc)
        if dias is None:
            conteo["sin_fecha"] += 1
            continue
        if dias > getattr(cfg, "DIAS_AVISO_POR_TIPO", {}).get(tipo_doc, umbral):
            conteo["lejanos"] += 1
            continue

        supervisor = str(ficha.get("Supervisor", "")).strip()
        superiores = cadena_superiores(supervisor, fichas_por_nombre, correos)
        avisos.append({
            "cedula": r.cedula_visible(cedula),
            "nombre": ficha.get("Nombre") or doc.get("Nombre", ""),
            "rol": ficha.get("Rol") or doc.get("Rol", ""),
            "etiqueta": str(ficha.get("Etiqueta", "")).strip(),
            "supervisor": supervisor,
            "correo_supervisor": correos.get(supervisor, ""),
            "correos_superiores": superiores,
            "tipo": doc.get("Tipo_Documento", ""),
            "caducidad": caducidad,
            "revision": doc.get("Fecha_Revision", ""),
            "dias": dias,
            "estado": estado,
            "enlace": doc.get("Enlace_Drive", ""),
        })

    avisos.sort(key=lambda a: a["dias"])

    #  Resumen explícito: si no sale ningún correo, el registro debe decir por qué
    #  en lugar de dejar a alguien adivinando.
    print(f"Documentos leídos: {conteo['total']}")
    print(f"  descartados por ser versión reemplazada : {conteo['reemplazados']}")
    print(f"  descartados por colaborador inactivo    : {conteo['inactivos']}")
    print(f"  descartados por no tener fecha          : {conteo['sin_fecha']}")
    print(f"  vigentes más allá de {umbral} días          : {conteo['lejanos']}")
    print(f"  dentro del umbral de aviso              : {len(avisos)}")
    print(f"Fichas de colaboradores: {len(fichas)} · supervisores con correo: "
          f"{len([c for c in correos.values() if c])} · administradores: {len(admins)}")
    sin_sup = [a["nombre"] for a in avisos if not a["correo_supervisor"]]
    if sin_sup:
        print(f"  sin supervisor con correo: {', '.join(sorted(set(sin_sup)))}")

    purgas = [f for f in fichas.values()
              if str(f.get("Estado", "")).strip().upper() == cfg.INACTIVO
              and r.requiere_purga(f.get("Fecha_Inactivacion"))]

    return avisos, purgas, sorted(set(admins))


# ==========================================================================================
# CORREO
# ==========================================================================================
ESTILO = """
  body{font-family:Inter,Arial,sans-serif;color:#0E2733;background:#EEF1F3;margin:0;padding:24px}
  .caja{background:#fff;border:1px solid #DAE1E6;max-width:760px;margin:0 auto}
  .cab{background:#0E2733;border-left:5px solid #A8802B;padding:20px 24px}
  .cab h1{color:#fff;font-size:19px;margin:0}
  .cab span{color:#A8802B;font-size:10px;letter-spacing:.2em;text-transform:uppercase}
  .cuerpo{padding:20px 24px}
  table{border-collapse:collapse;width:100%;font-size:13px}
  th{background:#274B5C;color:#fff;text-align:left;padding:8px;font-size:11px;
     text-transform:uppercase;letter-spacing:.05em}
  td{padding:8px;border-bottom:1px solid #E4EBEF}
  .v{color:#9C2B24;font-weight:600}.e{color:#B4770B;font-weight:600}
  .pie{font-size:11px;color:#6B818D;padding:0 24px 20px}
"""


def tabla_html(avisos, con_confidenciales=True):
    filas = []
    for a in avisos:
        clase = "v" if a["dias"] <= 0 else "e"
        plazo = "Vencido" if a["dias"] <= 0 else f'{a["dias"]} días'
        marca = f' <small>({cfg.ETIQUETA_ESPECIAL})</small>' if a["etiqueta"] else ""
        fecha = a["revision"] if (a["revision"] and a["estado"] == cfg.ESTADO_REVISION) \
            else a["caducidad"]
        if not con_confidenciales and a["tipo"] in cfg.TIPOS_CONFIDENCIALES:
            enlace = "Restringido"          # solo los administradores abren estos documentos
        else:
            enlace = (f'<a href="{a["enlace"]}">Abrir</a>' if a["enlace"].startswith("http")
                      else "—")
        filas.append(
            f'<tr><td>{a["nombre"]}{marca}<br><small>{a["cedula"]}</small></td>'
            f'<td>{a["tipo"]}</td><td>{fecha}</td>'
            f'<td class="{clase}">{plazo}</td><td>{a["estado"]}</td><td>{enlace}</td></tr>')
    return ("<table><tr><th>Colaborador</th><th>Documento</th><th>Fecha límite</th>"
            "<th>Plazo</th><th>Estado</th><th>Archivo</th></tr>"
            + "".join(filas) + "</table>")


def url_app():
    """Dirección de ISOtools (app_url en los secretos), para el botón de los correos."""
    url = SECRETOS.get("app_url", "") or os.environ.get("APP_URL", "")
    if not url:   # quedó dentro de un bloque, p. ej. debajo de [correo]
        url = next((v.get("app_url") for v in SECRETOS.values() if isinstance(v, dict) and v.get("app_url")), "")
    url = str(url).strip().rstrip("/")
    return url if not url or url.startswith("http") else "https://" + url


def boton_app():
    url = url_app()
    if not url:
        return ""
    return (f'<div class="cuerpo"><p><a href="{url}/personal" style="background:#2F6DAA;color:#fff;'
            f'padding:10px 16px;border-radius:6px;text-decoration:none">Abrir ISOtools y cargar los '
            f'documentos</a></p></div>')


def cuerpo_html(titulo, intro, avisos, purgas=None, con_confidenciales=True):
    partes = [f'<div class="cuerpo"><p>{intro}</p>{tabla_html(avisos, con_confidenciales)}</div>']
    if purgas:
        filas = "".join(
            f'<tr><td>{p.get("Nombre","")}</td><td>{p.get("Cedula","")}</td>'
            f'<td>{p.get("Fecha_Inactivacion","")}</td></tr>' for p in purgas)
        partes.append(
            '<div class="cuerpo"><p><strong>Colaboradores inactivos con más de un año.'
            '</strong> Revisa si corresponde depurar su expediente. El sistema no borra '
            'nada por su cuenta.</p><table><tr><th>Nombre</th><th>Cédula</th>'
            f'<th>Inactivo desde</th></tr>{filas}</table></div>')

    return (f'<html><head><meta charset="utf-8"><style>{ESTILO}</style></head><body>'
            f'<div class="caja"><div class="cab"><span>{cfg.UNIDAD}</span>'
            f'<h1>{titulo}</h1></div>{"".join(partes)}{boton_app()}'
            f'<p class="pie">{cfg.NOMBRE_EMPRESA} · Generado el '
            f'{r.ahora().strftime("%d-%m-%Y %H:%M")}. Mensaje automático.</p>'
            f'</div></body></html>')


def enviar_por_apps_script(url, token, destino, asunto, html):
    """Envía con MailApp de Google mediante un Apps Script publicado como aplicación web."""
    import urllib.request
    datos = json.dumps({"token": token, "to": destino, "subject": asunto, "html": html,
                        "name": cfg.NOMBRE_EMPRESA}).encode()
    pedido = urllib.request.Request(url, data=datos, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=60) as resp:
        texto = resp.read().decode("utf-8", "replace")
    try:
        respuesta = json.loads(texto)
    except Exception:
        raise RuntimeError("El Apps Script no devolvió una respuesta válida. Revise que esté publicado como "
                           "aplicación web con acceso «Cualquier persona».")
    if not respuesta.get("ok"):
        raise RuntimeError(f"El Apps Script rechazó el envío: {respuesta.get('error')}")
    print("    (enviado por Apps Script de Google)")


def enviar(destino, asunto, html):
    """Envía por SMTP. Con Gmail o Workspace hace falta una contraseña de aplicación."""
    #  GitHub Actions entrega como texto VACÍO los secretos que no existen, así que
    #  el valor por defecto de os.environ.get() nunca se aplicaba e int("") fallaba
    #  en cada envío. Con «or» el respaldo funciona aunque el secreto no esté creado.
    url = str(CORREO.get("apps_script_url", "") or "").strip()
    if url:   # vía recomendada: Google envía el correo; no hay inicio de sesión SMTP
        return enviar_por_apps_script(url, str(CORREO.get("token", "")).strip(), destino, asunto, html)
    servidor = variable("SMTP_HOST", False).strip() or "smtp.gmail.com"
    puerto = int(str(variable("SMTP_PORT", False)).strip() or "587")
    usuario = variable("SMTP_USER").strip()
    clave = variable("SMTP_PASSWORD").replace(" ", "")   # la contraseña de aplicación se copia con espacios

    mensaje = EmailMessage()
    mensaje["Subject"] = asunto
    mensaje["From"] = f"{cfg.NOMBRE_EMPRESA} <{usuario}>"
    mensaje["To"] = destino
    mensaje.set_content("Este recordatorio requiere un lector de correo con HTML.")
    mensaje.add_alternative(html, subtype="html")

    etapa = {"x": ""}

    def por_ssl(host, port):
        etapa["x"] = "conexión SSL"
        with smtplib.SMTP_SSL(host, port, timeout=30) as smtp:
            etapa["x"] = "inicio de sesión"; smtp.login(usuario, clave)
            etapa["x"] = "envío del mensaje"; smtp.send_message(mensaje)

    def por_starttls(host, port):
        etapa["x"] = "conexión"
        with smtplib.SMTP(host, port, timeout=30) as smtp:
            etapa["x"] = "saludo"; smtp.ehlo()
            etapa["x"] = "cifrado STARTTLS"; smtp.starttls()
            smtp.ehlo()
            etapa["x"] = "inicio de sesión"; smtp.login(usuario, clave)
            etapa["x"] = "envío del mensaje"; smtp.send_message(mensaje)

    raras = sorted({hex(ord(c)) for c in clave if not (c.isascii() and c.isalnum())})
    print(f"    usuario: {usuario[:3]}…@{usuario.split('@')[-1]} · clave: {len(clave)} caracteres"
          + (f" · caracteres no alfanuméricos: {', '.join(raras)}" if raras else ""))

    #  Primero lo configurado; si la conexión se cae, la otra modalidad de Google.
    intentos = [(por_ssl if puerto == 465 else por_starttls, servidor, puerto)]
    for alterna in [(por_starttls, "smtp.gmail.com", 587), (por_ssl, "smtp.gmail.com", 465)]:
        if alterna[1:] != (servidor, puerto):
            intentos.append(alterna)
    ultimo = None
    for funcion, host, port in intentos:
        try:
            funcion(host, port)
            print(f"    (enviado por {host}:{port})")
            return
        except smtplib.SMTPAuthenticationError as e:
            raise RuntimeError(f"{host}:{port} rechazó el usuario o la clave ({e.smtp_code}). Use una "
                               f"contraseña de aplicación de Google, no la contraseña normal.") from e
        except Exception as e:
            print(f"    [aviso] {host}:{port} falló en {etapa['x']}: {type(e).__name__}: {e}")
            ultimo = e
    raise RuntimeError(f"No se pudo enviar por ningún servidor: {ultimo}")


# ==========================================================================================
# EJECUCIÓN
# ==========================================================================================
def main():
    prueba = "--prueba" in sys.argv
    avisos, purgas, admins = recopilar()

    print(f"Documentos por renovar: {len(avisos)} · "
          f"Inactivos para depurar: {len(purgas)}")

    if not avisos and not purgas:
        print("Sin novedades. No se envía correo.")
        return

    # Un correo por supervisor, solo con su gente
    destinos_admin_previos = {c.lower() for c in admins} | {variable("CORREO_ADMIN", False).strip().lower()}
    por_supervisor = {}
    for a in avisos:
        destinos = [a["correo_supervisor"]] + a.get("correos_superiores", [])
        for correo in dict.fromkeys(c for c in destinos if c):
            #  El administrador ya recibe el consolidado: no se le duplica el aviso por equipo,
            #  salvo que sea el supervisor directo.
            if correo.lower() in destinos_admin_previos and correo != a["correo_supervisor"]:
                continue
            por_supervisor.setdefault(correo, []).append(a)

    if prueba:
        for a in avisos:
            print(f"  {a['dias']:>5}d  {a['nombre']:<22} {a['tipo']:<34} "
                  f"{a['estado']}  → {a['supervisor'] or 'sin supervisor'}")
        for correo, lista in por_supervisor.items():
            print(f"  [correo] {correo}: {len(lista)} documento(s)")
        for a in (admins or ["(sin administrador en la hoja)"]):
            print(f"  [correo] administrador {a}: {len(avisos)} documento(s), "
                  f"{len(purgas)} purga(s)")
        return

    asunto = cfg.ASUNTO_RECORDATORIO.format(empresa=cfg.NOMBRE_EMPRESA)
    enviados = 0

    for correo, lista in por_supervisor.items():
        try:
            enviar(correo, asunto, cuerpo_html(
                "Certificados por renovar",
                f"Tienes {len(lista)} documento(s) que requieren gestión en tu equipo.",
                lista, con_confidenciales=correo.lower() in destinos_admin_previos))
            enviados += 1
            print(f"  Enviado a {correo} ({len(lista)} documentos)")
        except Exception as e:
            print(f"  [ERROR] {correo}: {e}")

    #  Los administradores se definen en la hoja; la variable de entorno queda
    #  como respaldo para no depender de que alguien la haya configurado.
    destinos_admin = admins or [variable("CORREO_ADMIN")]
    respaldo = variable("CORREO_ADMIN", False).strip()
    if respaldo and respaldo not in destinos_admin:
        destinos_admin.append(respaldo)
    sin_supervisor = [a for a in avisos if not a["correo_supervisor"]]
    intro = f"Consolidado general: {len(avisos)} documento(s) por gestionar."
    if sin_supervisor:
        intro += (f" {len(sin_supervisor)} sin supervisor asignado: solo aparecen "
                  f"en este correo.")
    cuerpo = cuerpo_html("Consolidado de cumplimiento documental", intro, avisos, purgas)
    fallos = 0
    for destino in destinos_admin:
        try:
            enviar(destino, asunto, cuerpo)
            enviados += 1
            print(f"  Enviado al administrador {destino}")
        except Exception as e:
            fallos += 1
            print(f"  [ERROR] administrador {destino}: {e}")
    if fallos == len(destinos_admin):
        sys.exit(1)

    print(f"Correos enviados: {enviados}")


if __name__ == "__main__":
    main()
