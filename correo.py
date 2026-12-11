"""Envío de correos desde la app con el Apps Script de Google (bloque [correo] de los secretos)."""
from __future__ import annotations

import html as _html
import json
import urllib.request

import streamlit as st


def configuracion() -> tuple[str, str]:
    try:
        c = dict(st.secrets["correo"])
        return str(c.get("apps_script_url", "")).strip(), str(c.get("token", "")).strip()
    except Exception:
        return "", ""


def disponible() -> bool:
    return bool(configuracion()[0])


def _buscar_url(secretos) -> str:
    """app_url donde sea que haya quedado en los secretos (arriba o dentro de un bloque)."""
    try:
        valor = secretos.get("app_url", "")
        if valor:
            return str(valor)
        for clave in list(secretos.keys()):
            bloque = secretos.get(clave)
            if hasattr(bloque, "get") and bloque.get("app_url", ""):
                return str(bloque.get("app_url"))
    except Exception:
        pass
    return ""


def url_app() -> str:
    """
    Dirección de ISOtools para los botones de los correos: la de los secretos (app_url,
    aunque haya quedado dentro de un bloque) o, si no, la de la propia página abierta.
    """
    url = _buscar_url(st.secrets) if hasattr(st, "secrets") else ""
    if not url:
        try:
            from urllib.parse import urlsplit
            partes = urlsplit(str(st.context.url or ""))
            if partes.scheme.startswith("http") and partes.netloc and "localhost" not in partes.netloc:
                url = f"{partes.scheme}://{partes.netloc}"
        except Exception:
            pass
    url = url.strip().rstrip("/")
    if url and not url.startswith("http"):
        url = "https://" + url
    return url


def enviar(destinos: list[str], asunto: str, cuerpo_html: str) -> int:
    """Envía un correo (un solo mensaje con todos los destinatarios). Devuelve cuántos."""
    url, token = configuracion()
    destinos = [d for d in destinos if d]
    if not url:
        raise RuntimeError("Falta el bloque [correo] con apps_script_url en los secretos de la app.")
    if not destinos:
        return 0
    datos = json.dumps({"token": token, "to": ",".join(destinos), "subject": asunto,
                        "html": cuerpo_html, "name": "STARTEC S.A."}).encode()
    pedido = urllib.request.Request(url, data=datos, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=60) as resp:
        r = json.loads(resp.read().decode("utf-8", "replace"))
    if not r.get("ok"):
        error = str(r.get("error", "el Apps Script rechazó el envío"))
        if "no permitido" in error:
            error += (" · Es un correo de fuera de STARTEC: agréguelo a la lista EXTERNOS del Apps Script "
                      "(soporte/correo_apps_script.gs) y publique una versión nueva.")
        raise RuntimeError(error)
    return len(destinos)


def plantilla(titulo: str, parrafos_html: str, boton: tuple[str, str] | None = None) -> str:
    b = (f'<p style="margin:18px 0"><a href="{boton[1]}" style="background:#2F6DAA;color:#fff;padding:10px 18px;'
         f'border-radius:6px;text-decoration:none">{_html.escape(boton[0])}</a></p>' if boton else "")
    return (f'<div style="font-family:Arial,sans-serif;max-width:620px;color:#25292D">'
            f'<div style="border-bottom:3px solid #E8820C;padding-bottom:6px;margin-bottom:14px">'
            f'<span style="font-size:11px;letter-spacing:.12em;color:#2F6DAA">SISTEMA DE GESTIÓN INTEGRADO · '
            f'ISO 9001 · BASC</span><h2 style="margin:4px 0">{_html.escape(titulo)}</h2></div>'
            f'{parrafos_html}{b}<p style="font-size:12px;color:#5B6470">STARTEC S.A. · Gestión y Control · '
            f'Mensaje automático de ISOtools.</p></div>')


def correo_acceso(nombre: str, usuario: str, temporal: str, rol: str, nuevo: bool = True) -> str:
    app = url_app()
    e = _html.escape
    intro = ("Se creó su usuario en <b>ISOtools</b>, la plataforma del Sistema de Gestión Integrado de STARTEC "
             "(ISO 9001 y BASC)." if nuevo else "Se restableció su contraseña de <b>ISOtools</b>.")
    cuerpo = (f"<p>Hola, {e(nombre or usuario)}.</p><p>{intro}</p>"
              f'<table style="border-collapse:collapse;margin:8px 0">'
              f'<tr><td style="padding:6px 12px;background:#F3F5F7"><b>Usuario</b></td>'
              f'<td style="padding:6px 12px">{e(usuario)}</td></tr>'
              f'<tr><td style="padding:6px 12px;background:#F3F5F7"><b>Contraseña temporal</b></td>'
              f'<td style="padding:6px 12px;font-family:monospace;font-size:15px">{e(temporal)}</td></tr>'
              f'<tr><td style="padding:6px 12px;background:#F3F5F7"><b>Rol</b></td>'
              f'<td style="padding:6px 12px">{e(rol)}</td></tr></table>'
              f"<p>Al entrar por primera vez la app le pedirá elegir una contraseña propia (mínimo 8 caracteres, "
              f"con letras y números). La temporal deja de servir en ese momento.</p>"
              + ("" if app else "<p>Ingrese a ISOtools con el enlace que le compartió Gestión y Control.</p>")
              + "<p>No reenvíe este correo ni comparta su contraseña: cada ingreso queda registrado a su nombre.</p>")
    return plantilla("Su acceso a ISOtools", cuerpo, ("Entrar a ISOtools", app) if app else None)


def markdown_a_html(texto: str) -> str:
    """Markdown sencillo (negrita, cursiva, listas, citas, enlaces) a HTML para el correo."""
    import re
    e = _html.escape

    def linea(t):
        t = e(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<i>\1</i>", t)
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
        return t

    salida, lista, tipo = [], [], ""

    def cerrar():
        nonlocal lista, tipo
        if lista:
            salida.append(f"<{tipo} style='margin:6px 0 12px 18px;padding:0'>"
                          + "".join(f"<li style='margin:4px 0'>{x}</li>" for x in lista) + f"</{tipo}>")
        lista, tipo = [], ""

    for bruto in str(texto or "").split("\n"):
        t = bruto.rstrip()
        m_ul, m_ol = re.match(r"^\s*[-*•]\s+(.*)", t), re.match(r"^\s*\d+[.)]\s+(.*)", t)
        if m_ul or m_ol:
            nuevo = "ul" if m_ul else "ol"
            if tipo and tipo != nuevo:
                cerrar()
            tipo = nuevo
            lista.append(linea((m_ul or m_ol).group(1)))
            continue
        cerrar()
        if not t.strip():
            continue
        if t.startswith(">"):
            salida.append("<blockquote style='margin:10px 0;padding:10px 14px;background:#F3F5F7;"
                          f"border-left:4px solid #E8820C'>{linea(t.lstrip('> '))}</blockquote>")
        elif re.match(r"^#{1,4}\s", t):
            salida.append(f"<h3 style='margin:16px 0 6px;color:#2F6DAA'>{linea(t.lstrip('# '))}</h3>")
        else:
            salida.append(f"<p style='margin:8px 0'>{linea(t)}</p>")
    cerrar()
    return "".join(salida)
