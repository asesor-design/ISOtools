"""
Registro de firmas de los documentos del Sistema de Gestión Integrado.

La firma se registra en la pestaña «Firmas documentos» de la hoja de Google que ya usa
Personal habilitado, y la copia escaneada se guarda en Drive. Así, cuando se firma un
documento, la app lo muestra como 🟢 Firmado sin tocar el repositorio.

La firma vale solo para la versión firmada: si el documento cambia de versión,
vuelve a aparecer como pendiente (EST-SGC-DOC-PRO-001).
"""
from __future__ import annotations

from datetime import datetime

import streamlit as st

import ajustes as cfg
import nucleo

HOJA_FIRMAS = "Firmas documentos"
COLUMNAS = ["Código", "Versión", "Fecha de firma", "Elaboró", "Revisó", "Aprobó",
            "ID archivo firmado", "Enlace archivo firmado", "Registrado el", "Observación"]
NOMBRE_CARPETA = "SGI - Documentos firmados"


def _pestana():
    cliente, _ = nucleo.conexiones()
    libro = cliente.open_by_key(nucleo.ident("sheet_id", cfg.SHEET_ID))
    try:
        hoja = libro.worksheet(HOJA_FIRMAS)
    except Exception:
        hoja = libro.add_worksheet(title=HOJA_FIRMAS, rows=500, cols=len(COLUMNAS))
        hoja.append_row(COLUMNAS, value_input_option="USER_ENTERED")
        hoja.freeze(rows=1)
    return hoja


@st.cache_data(ttl=300, show_spinner=False)
def leer() -> dict[str, dict]:
    """Último registro de firma por código. Vacío si Google no está configurado."""
    try:
        valores = nucleo.reintentar(lambda: _pestana().get_all_values())
    except Exception:
        return {}
    if len(valores) < 2:
        return {}
    cab = valores[0]
    salida: dict[str, dict] = {}
    for fila in valores[1:]:
        fila = (fila + [""] * len(cab))[:len(cab)]
        reg = dict(zip(cab, fila))
        codigo = reg.get("Código", "").strip()
        if codigo and reg.get("Fecha de firma", "").strip():
            salida[codigo] = reg     # la última fila manda
    return salida


def aplicar(repo) -> None:
    """Pone en cada documento la firma registrada en la hoja (prevalece sobre el archivo)."""
    for codigo, reg in leer().items():
        d = repo.docs.get(codigo)
        if not d:
            continue
        d.firma_fecha = reg.get("Fecha de firma", "").strip()
        d.firma_version = reg.get("Versión", "").strip()
        d.firma_drive = reg.get("ID archivo firmado", "").strip() or d.firma_drive
        d.firma_elaboro = reg.get("Elaboró", "").strip()
        d.firma_reviso = reg.get("Revisó", "").strip()
        d.firma_aprobo = reg.get("Aprobó", "").strip()


@st.cache_data(ttl=3600, show_spinner=False)
def carpeta_firmados() -> str:
    """Carpeta de Drive para las copias firmadas (se crea la primera vez)."""
    propia = str(nucleo.ident("carpeta_firmados_id", "") or "").strip()
    if propia:
        return propia
    raiz = nucleo.ident("carpeta_raiz_id", cfg.CARPETA_RAIZ_ID)
    hallada = nucleo._buscar_carpeta(raiz, nombre=NOMBRE_CARPETA)
    if hallada:
        return hallada["id"]
    return nucleo._crear_carpeta(NOMBRE_CARPETA, raiz)["id"]


def registrar(docs, fecha: str, elaboro: str, reviso: str, aprobo: str,
              archivos: dict[str, tuple[bytes, str]] | None = None,
              comun: tuple[bytes, str] | None = None, observacion: str = "") -> int:
    """
    Registra la firma de varios documentos.
    archivos: {código: (bytes, nombre)} con el PDF propio de cada documento.
    comun: un PDF con todo el paquete firmado, que se enlaza a los documentos sin PDF propio.
    """
    archivos = archivos or {}
    id_comun = enlace_comun = ""
    if comun:
        carpeta = carpeta_firmados()
        id_comun, enlace_comun = nucleo.subir_archivo(
            comun[0], f"{fecha} - Paquete firmado - {comun[1]}", "application/pdf", carpeta)
    filas = []
    try:
        import reglas
        ahora = reglas.ahora()
    except Exception:
        ahora = datetime.now()
    for d in docs:
        fid, enlace = id_comun, enlace_comun
        if d.codigo in archivos:
            contenido, _ = archivos[d.codigo]
            fid, enlace = nucleo.subir_archivo(
                contenido, f"{d.codigo}_v{d.version}_firmado_{fecha}.pdf", "application/pdf", carpeta_firmados())
        filas.append([d.codigo, d.version, fecha, elaboro, reviso, aprobo, fid, enlace,
                      ahora.strftime("%d/%m/%Y %H:%M"), observacion])
    if filas:
        hoja = _pestana()
        nucleo.reintentar(lambda: hoja.append_rows(filas, value_input_option="RAW"))
        leer.clear()
    return len(filas)
