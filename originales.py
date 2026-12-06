"""
Entrega de los archivos originales (Word, Excel) de la carpeta iso de Google Drive.

Los originales viven en Drive y no se comparten con cada colaborador. La app los
descarga con su cuenta de servicio (la misma de Personal habilitado) y se los
entrega a quien ya pasó la contraseña de ISOtools. Para eso basta compartir la
carpeta iso UNA vez con el correo de la cuenta de servicio, como Lector.
"""
from __future__ import annotations

import io

import streamlit as st

from sgc import DRIVE_FOLDER

CARPETA_ISO = DRIVE_FOLDER.rstrip("/").split("/")[-1]

MIME = {
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
    "html": "text/html",
}


def cuenta_servicio() -> str:
    """Correo de la cuenta de servicio configurada, o cadena vacía si no hay."""
    try:
        return str(st.secrets["gcp_service_account"]["client_email"])
    except Exception:
        return ""


def _drive():
    import nucleo
    return nucleo.conexiones()[1]


@st.cache_data(ttl=600, show_spinner=False)
def estado() -> dict:
    """
    ¿Puede la app leer la carpeta iso?
    Devuelve {"ok": bool, "motivo": "sin_google" | "sin_permiso" | "error" | "", "detalle": str}.
    """
    if not cuenta_servicio():
        return {"ok": False, "motivo": "sin_google", "detalle": ""}
    try:
        import nucleo
        nucleo.reintentar(lambda: _drive().files().get(
            fileId=CARPETA_ISO, fields="id", supportsAllDrives=True).execute())
        return {"ok": True, "motivo": "", "detalle": ""}
    except Exception as e:  # 404/403: la carpeta no está compartida con la cuenta
        texto = str(e)
        motivo = "sin_permiso" if any(c in texto for c in ("404", "403", "notFound", "insufficient")) else "error"
        return {"ok": False, "motivo": motivo, "detalle": texto[:300]}


@st.cache_data(ttl=1800, show_spinner=False, max_entries=60)
def contenido(file_id: str) -> bytes:
    """Bytes del archivo original, descargados por la cuenta de servicio."""
    import nucleo
    from googleapiclient.http import MediaIoBaseDownload

    def bajar():
        buf = io.BytesIO()
        pedido = _drive().files().get_media(fileId=file_id, supportsAllDrives=True)
        descarga = MediaIoBaseDownload(buf, pedido)
        listo = False
        while not listo:
            _, listo = descarga.next_chunk()
        return buf.getvalue()
    return nucleo.reintentar(bajar)


def instrucciones_permiso() -> str:
    correo = cuenta_servicio()
    return (
        "La app todavía no puede leer la carpeta **iso** de Google Drive. Para que cualquiera con la "
        "contraseña de ISOtools pueda descargar los originales, el dueño de la carpeta "
        "(asesor@startec.com.ec) debe compartirla **una sola vez**:\n\n"
        f"1. Abra la [carpeta iso]({DRIVE_FOLDER}) ▸ **Compartir**.\n"
        f"2. Agregue el correo `{correo}` con permiso **Lector** y desmarque «Notificar».\n"
        "3. Vuelva aquí y recargue la página (puede tardar hasta 10 minutos en reflejarse).\n\n"
        "No hace falta compartir nada con los colaboradores: la app les entrega el archivo."
    )


# ==========================================================================================
# VISOR DE CERTIFICADOS (Personal habilitado)
# ==========================================================================================
#  Los certificados los sube la cuenta de servicio a carpetas de Drive que no se comparten
#  con cada usuario. Por eso el enlace «Abrir ↗» de Drive pide «Solicitar acceso» a quien
#  no tiene permiso. Aquí la app trae el archivo con su propia cuenta y lo muestra.
import re as _re

_PATRON_ID = _re.compile(r"(?:/d/|[?&]id=)([A-Za-z0-9_-]{20,})")


def id_desde_enlace(enlace: str) -> str:
    """Extrae el ID de archivo de un enlace de Drive. Cadena vacía si no hay."""
    m = _PATRON_ID.search(str(enlace or ""))
    return m.group(1) if m else ""


@st.cache_data(ttl=1800, show_spinner=False, max_entries=40)
def _meta(file_id: str) -> dict:
    import nucleo
    return nucleo.reintentar(lambda: _drive().files().get(
        fileId=file_id, fields="name,mimeType", supportsAllDrives=True).execute())


@st.cache_data(ttl=1800, show_spinner=False, max_entries=20)
def _paginas_pdf(datos: bytes, maximo: int = 6) -> tuple[list[bytes], int]:
    """Convierte las primeras páginas del PDF en PNG. Devuelve (imágenes, total de páginas)."""
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(datos)
    total = len(pdf)
    imagenes = []
    for i in range(min(total, maximo)):
        buf = io.BytesIO()
        pdf[i].render(scale=1.6).to_pil().save(buf, format="PNG")
        imagenes.append(buf.getvalue())
    pdf.close()
    return imagenes, total


def puede_ver_confidenciales() -> bool:
    """Solo el Administrador abre antecedentes, Fiscalía y demás documentos de confiabilidad."""
    try:
        import usuarios
        return usuarios.es_admin()
    except Exception:
        return False


def ocultar_confidenciales(tabla, columna_enlace: str = "Documento"):
    """Quita el enlace de los documentos confidenciales a quien no es Administrador (se ve el estado)."""
    import ajustes as cfg
    if tabla is None or tabla.empty or puede_ver_confidenciales():
        return tabla
    col_tipo = next((c for c in ("Tipo de Documento", "Tipo_Documento") if c in tabla), None)
    if not col_tipo or columna_enlace not in tabla:
        return tabla
    tabla = tabla.copy()
    tabla.loc[tabla[col_tipo].isin(cfg.TIPOS_CONFIDENCIALES), columna_enlace] = ""
    return tabla


def visor(tabla, clave: str, columna_enlace: str = "Documento") -> None:
    """
    Selector «Ver archivo» bajo una tabla de certificados: descarga el archivo con la
    cuenta de servicio, lo muestra (PDF página a página o imagen) y ofrece descargarlo.
    """
    if tabla is None or tabla.empty or columna_enlace not in tabla:
        return
    tabla = ocultar_confidenciales(tabla, columna_enlace)
    filas = tabla[tabla[columna_enlace].astype(str).str.len() > 0]
    if filas.empty:
        return

    def rotulo(i):
        f = filas.loc[i]
        partes = [str(f.get(c, "")) for c in ("Colaborador", "Tipo de Documento", "Emisión") if c in f]
        return " · ".join(p for p in partes if p) or f"Registro {i}"

    elegido = st.selectbox("Ver archivo", list(filas.index), index=None, key=f"visor_{clave}",
                           format_func=rotulo, placeholder="Elija un registro para verlo aquí mismo",
                           help="La app trae el archivo desde Drive con su cuenta: no necesita permiso en Drive.")
    if elegido is None:
        return
    enlace = filas.loc[elegido, columna_enlace]
    file_id = id_desde_enlace(enlace)
    if not file_id:
        st.warning("Este registro no tiene un enlace de Drive válido.")
        return
    try:
        with st.spinner("Trayendo el archivo desde Drive…"):
            meta = _meta(file_id)
            datos = contenido(file_id)
    except Exception as e:
        st.error("No se pudo traer el archivo con la cuenta de la app. Verifique que la carpeta de "
                 f"certificados esté compartida con `{cuenta_servicio()}` ({str(e)[:120]}).")
        st.link_button("Intentar abrir en Drive", str(enlace), icon=":material/open_in_new:")
        return

    nombre, mime = meta.get("name", "archivo"), meta.get("mimeType", "")
    st.download_button(f"Descargar {nombre}", data=datos, file_name=nombre,
                       mime=mime or "application/octet-stream", icon=":material/download:",
                       on_click="ignore", key=f"bajar_{clave}_{file_id}")
    if mime == "application/pdf" or nombre.lower().endswith(".pdf"):
        try:
            imagenes, total = _paginas_pdf(datos)
        except Exception:
            st.info("No se pudo mostrar la vista previa; descargue el archivo para verlo.")
            return
        for img in imagenes:
            st.image(img, width="stretch")
        if total > len(imagenes):
            st.caption(f"Se muestran {len(imagenes)} de {total} páginas. Descargue el archivo para verlo completo.")
    elif mime.startswith("image/"):
        st.image(datos, width="stretch")
    else:
        st.info("Vista previa no disponible para este tipo de archivo; use «Descargar».")
