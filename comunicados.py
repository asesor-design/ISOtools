"""
Comunicados del Sistema de Gestión Integrado.

Gestión y Control publica comunicados (cambios en la política, en documentos o avisos
generales del sistema); cada destinatario los lee en la app y confirma «Leí y entendí».
Esa confirmación queda con fecha y usuario: es la evidencia de comunicación y toma de
conciencia que piden ISO 9001 (7.3 y 7.4) y BASC (difusión de la política y de los cambios).

Hojas: «Comunicados» (lo publicado) y «Lecturas comunicados» (las confirmaciones).
"""
from __future__ import annotations

import html
import json
import secrets
import urllib.request

import pandas as pd
import streamlit as st

import usuarios as us

HOJA = "Comunicados"
COLUMNAS = ["ID", "Fecha", "Titulo", "Tipo", "Mensaje", "Documento", "Version", "Destinatarios",
            "Requiere_Confirmacion", "Publicado_Por", "Estado", "Correo_Enviado"]
HOJA_LECTURAS = "Lecturas comunicados"
COLUMNAS_LECTURAS = ["Marca_Temporal", "ID_Comunicado", "Usuario", "Nombre", "Rol"]

TIPOS = ["Actualización de la política", "Cambio en un documento", "Cambio en el sistema de gestión",
         "Aviso general"]
ICONOS = {"Actualización de la política": "📜", "Cambio en un documento": "📄",
          "Cambio en el sistema de gestión": "⚙️", "Aviso general": "📣"}
DESTINOS = {"Todo el personal": [us.ADMIN, us.SUPERVISOR, us.COLABORADOR],
            "Supervisores y administradores": [us.ADMIN, us.SUPERVISOR],
            "Solo administradores": [us.ADMIN]}


# ------------------------------------------------------------------ datos
@st.cache_resource(show_spinner=False)
def _hoja():
    return us._hoja(HOJA, COLUMNAS)


@st.cache_resource(show_spinner=False)
def _hoja_lecturas():
    return us._hoja(HOJA_LECTURAS, COLUMNAS_LECTURAS)


def _leer(hoja_y_cab, columnas) -> pd.DataFrame:
    hoja, _ = hoja_y_cab
    import nucleo
    valores = nucleo.reintentar(lambda: hoja.get_all_values())
    if len(valores) < 2:
        return pd.DataFrame(columns=columnas)
    cab = valores[0]
    df = pd.DataFrame([(f + [""] * len(cab))[:len(cab)] for f in valores[1:]], columns=cab)
    for c in columnas:
        if c not in df.columns:
            df[c] = ""
    return df[df["ID" if "ID" in df.columns else columnas[0]].astype(str).str.strip() != ""]


@st.cache_data(ttl=60, show_spinner=False)
def comunicados() -> pd.DataFrame:
    df = _leer(_hoja(), COLUMNAS)
    if df.empty:
        return df
    df["_fecha"] = pd.to_datetime(df["Fecha"], format="%d-%m-%Y %H:%M:%S", errors="coerce")
    return df.sort_values("_fecha", ascending=False).reset_index(drop=True)


@st.cache_data(ttl=60, show_spinner=False)
def lecturas() -> pd.DataFrame:
    return _leer(_hoja_lecturas(), COLUMNAS_LECTURAS)


def _limpiar_cache():
    comunicados.clear()
    lecturas.clear()


def para_mi(df: pd.DataFrame, rol: str) -> pd.DataFrame:
    if df.empty:
        return df
    ok = df["Destinatarios"].map(lambda d: rol in DESTINOS.get(d, DESTINOS["Todo el personal"]))
    return df[ok & (df["Estado"].astype(str).str.upper() != "ARCHIVADO")]


def leidos_por(usuario: str) -> set[str]:
    lec = lecturas()
    if lec.empty:
        return set()
    return set(lec.loc[lec["Usuario"].str.lower() == usuario.lower(), "ID_Comunicado"])


def pendientes_mios() -> pd.DataFrame:
    """Comunicados que el usuario actual debe confirmar y aún no confirma."""
    u = us.actual()
    if not u.get("Usuario") or u.get("Usuario") == "acceso-general":
        return pd.DataFrame(columns=COLUMNAS)
    try:
        df = para_mi(comunicados(), u.get("Rol", ""))
    except Exception:
        return pd.DataFrame(columns=COLUMNAS)
    if df.empty:
        return df
    leidos = leidos_por(u["Usuario"])
    return df[(df["Requiere_Confirmacion"].str.upper() == "SI") & (~df["ID"].isin(leidos))]


def publicar(titulo, tipo, mensaje, documento, version, destinatarios, confirmar) -> str:
    hoja, cab = _hoja()
    import nucleo
    ident = "COM-" + us._ahora()[6:10] + "-" + secrets.token_hex(2).upper()
    fila = {"ID": ident, "Fecha": us._ahora(), "Titulo": titulo.strip(), "Tipo": tipo, "Mensaje": mensaje.strip(),
            "Documento": documento or "", "Version": version or "", "Destinatarios": destinatarios,
            "Requiere_Confirmacion": "SI" if confirmar else "NO",
            "Publicado_Por": us.actual().get("Nombre") or us.actual().get("Usuario", ""),
            "Estado": "PUBLICADO", "Correo_Enviado": ""}
    nucleo.reintentar(lambda: hoja.append_row([fila.get(c, "") for c in cab], value_input_option="RAW"))
    _limpiar_cache()
    us.auditar("COMUNICADO_PUBLICADO", "Comunicados", f"{ident} · {titulo[:80]}")
    return ident


def confirmar_lectura(id_com: str) -> None:
    hoja, cab = _hoja_lecturas()
    import nucleo
    u = us.actual()
    fila = {"Marca_Temporal": us._ahora(), "ID_Comunicado": id_com, "Usuario": u.get("Usuario", ""),
            "Nombre": u.get("Nombre", ""), "Rol": u.get("Rol", "")}
    nucleo.reintentar(lambda: hoja.append_row([fila.get(c, "") for c in cab], value_input_option="RAW"))
    lecturas.clear()
    us.auditar("COMUNICADO_LEIDO", "Comunicados", id_com)


def archivar(id_com: str) -> None:
    hoja, cab = _hoja()
    import nucleo
    df = _leer((hoja, cab), COLUMNAS)
    idx = df.index[df["ID"] == id_com]
    if len(idx):
        fila = int(idx[0]) + 2
        col = cab.index("Estado") + 1
        nucleo.reintentar(lambda: hoja.update_cell(fila, col, "ARCHIVADO"))
        _limpiar_cache()


def destinatarios_de(destino: str) -> pd.DataFrame:
    u = us.tabla_usuarios()
    return u[(u["Estado"].str.upper() == "ACTIVO") & (u["Rol"].isin(DESTINOS.get(destino, [])))]


# ------------------------------------------------------------------ correo
def _correo_cfg():
    import correo
    return correo.configuracion()


def correo_disponible() -> bool:
    return bool(_correo_cfg()[0])


def _html_correo(c: dict) -> str:
    import correo
    url_app = correo.url_app()
    boton = (f'<p><a href="{url_app}/comunicados" style="background:#2F6DAA;color:#fff;padding:10px 16px;'
             f'border-radius:6px;text-decoration:none">Leer y confirmar en ISOtools</a></p>' if url_app else
             "<p>Entre a ISOtools → <b>Comunicados</b> para leerlo y confirmar.</p>")
    doc = ""
    if c.get("Documento"):
        try:
            import paginas as pg
            titulo_doc = pg.repo().docs[c["Documento"]].titulo
        except Exception:
            titulo_doc = ""
        nombre = html.escape(f"{c['Documento']} · {titulo_doc}" if titulo_doc else c["Documento"])
        version = f" · versión {html.escape(c['Version'])}" if c.get("Version") else ""
        enlace = (f'<a href="{url_app}/documentos?doc={html.escape(c["Documento"])}">{nombre}</a>'
                  if url_app else nombre)
        doc = (f'<p style="margin:14px 0;padding:10px 14px;border:1px solid #D9DEE3;border-radius:6px">'
               f'📄 <b>Documento:</b> {enlace}{version}</p>')
    cuerpo = correo.markdown_a_html(c["Mensaje"])
    return (f'<div style="font-family:Arial,sans-serif;max-width:620px;color:#25292D">'
            f'<div style="border-bottom:3px solid #E8820C;padding-bottom:6px;margin-bottom:12px">'
            f'<span style="font-size:11px;letter-spacing:.12em;color:#2F6DAA">SISTEMA DE GESTIÓN INTEGRADO · '
            f'ISO 9001 · BASC</span><h2 style="margin:4px 0">{html.escape(c["Titulo"])}</h2>'
            f'<span style="color:#5B6470">{html.escape(c["Tipo"])} · {html.escape(c["Fecha"][:10])}</span></div>'
            f'{cuerpo}{doc}{boton}'
            f'<p style="font-size:12px;color:#5B6470">STARTEC S.A. · Gestión y Control</p></div>')


def enviar_correo(c: dict, correos: list[str]) -> int:
    url, token = _correo_cfg()
    if not url or not correos:
        return 0
    datos = json.dumps({"token": token, "to": ",".join(correos), "subject": f"Comunicado STARTEC: {c['Titulo']}",
                        "html": _html_correo(c), "name": "STARTEC S.A."}).encode()
    pedido = urllib.request.Request(url, data=datos, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=60) as resp:
        r = json.loads(resp.read().decode("utf-8", "replace"))
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "el Apps Script rechazó el envío"))
    us.auditar("COMUNICADO_CORREO", "Comunicados", f"{c['ID']} · {len(correos)} destinatario(s)")
    return len(correos)


# ------------------------------------------------------------------ interfaz
def aviso_inicio() -> None:
    """Franja en Inicio cuando el usuario tiene comunicados por confirmar."""
    pend = pendientes_mios()
    if pend.empty:
        return
    import paginas as pg
    with st.container(border=True):
        st.markdown(f"📣 Tiene **{len(pend)} comunicado(s)** del Sistema de Gestión por leer y confirmar.")
        if "comunicados" in pg.P:
            st.page_link(pg.P["comunicados"], label="Leer y confirmar →", icon=":material/campaign:")


def _tarjeta(c, leido: bool, clave: str) -> None:
    with st.container(border=True):
        st.markdown(f"**{ICONOS.get(c['Tipo'], '📣')} {html.escape(c['Titulo'])}**")
        st.caption(f"{c['Tipo']} · {c['Fecha'][:10]} · {c['Publicado_Por']} · para: {c['Destinatarios']}")
        st.markdown(c["Mensaje"])
        if c.get("Documento"):
            st.markdown(f"Documento: [{c['Documento']}](documentos?doc={c['Documento']})"
                        + (f" · versión {c['Version']}" if c.get("Version") else ""))
        if str(c["Requiere_Confirmacion"]).upper() == "SI":
            if leido:
                st.success("Usted confirmó la lectura.", icon=":material/task_alt:")
            elif us.actual().get("Usuario") not in ("", None, "acceso-general"):
                if st.button("Leí y entendí", key=f"leer_{clave}", type="primary", icon=":material/done_all:"):
                    confirmar_lectura(c["ID"])
                    st.rerun()


def pagina() -> None:
    try:
        todos = comunicados()
    except Exception as e:
        st.error(f"No se pudo leer la hoja de comunicados: {e}")
        return
    u = us.actual()
    mios = para_mi(todos, u.get("Rol", ""))
    leidos = leidos_por(u.get("Usuario", "")) if u.get("Usuario") else set()

    pestañas = ["Mis comunicados"] + (["Nuevo comunicado", "Seguimiento", "Socialización de la política"]
                                      if us.es_admin() else [])
    tabs = st.tabs(pestañas)
    with tabs[0]:
        if mios.empty:
            st.info("No hay comunicados publicados para usted.")
        pend = mios[(mios["Requiere_Confirmacion"].str.upper() == "SI") & (~mios["ID"].isin(leidos))] \
            if not mios.empty else mios
        if not pend.empty:
            st.markdown(f"#### Por confirmar ({len(pend)})")
            for i, c in pend.iterrows():
                _tarjeta(c, False, f"p{i}")
        resto = mios.drop(pend.index) if not mios.empty else mios
        if not resto.empty:
            st.markdown("#### Anteriores")
            for i, c in resto.iterrows():
                _tarjeta(c, c["ID"] in leidos, f"r{i}")
    if us.es_admin():
        with tabs[1]:
            _nuevo()
        with tabs[2]:
            _seguimiento(todos)
        with tabs[3]:
            import difusion
            difusion.panel_admin()


def _nuevo() -> None:
    import paginas as pg
    st.caption("Use un comunicado para difundir una política nueva o cambiada, un documento actualizado o un "
               "cambio en el sistema. Cada destinatario confirma «Leí y entendí» y la app guarda la evidencia.")
    docs = [""] + [d.codigo for d in pg.repo().ordenados()]
    with st.form("nuevo_comunicado", clear_on_submit=True):
        a, b = st.columns([2, 1])
        titulo = a.text_input("Título", placeholder="Nueva versión de la Política del Sistema Integrado")
        tipo = b.selectbox("Tipo", TIPOS)
        mensaje = st.text_area("Mensaje", height=180, help="Admite formato Markdown (negrita, listas).",
                               placeholder="Qué cambió, desde cuándo aplica y qué debe hacer cada persona.")
        c1, c2, c3 = st.columns([2, 1, 2])
        documento = c1.selectbox("Documento relacionado (opcional)", docs,
                                 format_func=lambda x: x or "— ninguno —")
        version = c2.text_input("Versión", placeholder="3.0")
        destino = c3.selectbox("Para", list(DESTINOS))
        confirmar = st.checkbox("Pedir confirmación de lectura («Leí y entendí»)", value=True)
        correo = st.checkbox("Avisar también por correo", value=correo_disponible(), disabled=not correo_disponible(),
                             help="Usa el mismo envío de los recordatorios (Apps Script de Google).")
        enviar = st.form_submit_button("Publicar comunicado", type="primary", icon=":material/campaign:")
    if enviar:
        if not titulo.strip() or not mensaje.strip():
            st.error("Escriba el título y el mensaje.")
            return
        ident = publicar(titulo, tipo, mensaje, documento, version, destino, confirmar)
        msg = f"Comunicado {ident} publicado."
        if correo:
            try:
                c = comunicados()
                fila = c[c["ID"] == ident].iloc[0].to_dict()
                n = enviar_correo(fila, list(destinatarios_de(destino)["Usuario"]))
                msg += f" Correo enviado a {n} persona(s)."
            except Exception as e:
                msg += f" No se pudo enviar el correo: {str(e)[:150]}"
        st.success(msg)


def _seguimiento(todos: pd.DataFrame) -> None:
    if todos.empty:
        st.info("Aún no hay comunicados.")
        return
    lec = lecturas()
    filas = []
    for _, c in todos.iterrows():
        dest = destinatarios_de(c["Destinatarios"])
        leyeron = set(lec.loc[lec["ID_Comunicado"] == c["ID"], "Usuario"].str.lower()) if not lec.empty else set()
        total = len(dest)
        hechos = sum(1 for x in dest["Usuario"] if x.lower() in leyeron)
        filas.append({"ID": c["ID"], "Fecha": c["Fecha"][:10], "Título": c["Titulo"], "Para": c["Destinatarios"],
                      "Confirmaron": f"{hechos}/{total}", "Cobertura": (hechos / total) if total else 0.0,
                      "Estado": c["Estado"]})
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch",
                 column_config={"Cobertura": st.column_config.ProgressColumn("Cobertura", format="percent",
                                                                             min_value=0, max_value=1)})
    elegido = st.selectbox("Ver detalle", list(todos["ID"]), index=None, placeholder="Elija un comunicado",
                           format_func=lambda i: f"{i} · {todos.loc[todos['ID'] == i, 'Titulo'].iloc[0]}")
    if not elegido:
        return
    c = todos[todos["ID"] == elegido].iloc[0].to_dict()
    dest = destinatarios_de(c["Destinatarios"])
    sel = lec[lec["ID_Comunicado"] == elegido] if not lec.empty else lec
    leido = {r["Usuario"].lower(): r["Marca_Temporal"] for _, r in sel.iterrows()}
    detalle = pd.DataFrame([{"Usuario": x["Usuario"], "Nombre": x["Nombre"], "Rol": x["Rol"],
                             "Confirmó": leido.get(x["Usuario"].lower(), "— pendiente —")}
                            for _, x in dest.iterrows()])
    st.dataframe(detalle, hide_index=True, width="stretch")
    pendientes = [x for x in dest["Usuario"] if x.lower() not in leido]
    b1, b2, b3 = st.columns(3)
    if b1.button(f"Recordar por correo a {len(pendientes)} pendiente(s)", disabled=not (pendientes and correo_disponible()),
                 icon=":material/forward_to_inbox:", width="stretch"):
        try:
            n = enviar_correo(c, pendientes)
            st.success(f"Recordatorio enviado a {n} persona(s).")
        except Exception as e:
            st.error(f"No se pudo enviar: {str(e)[:150]}")
    b2.download_button("Descargar evidencia (CSV)", detalle.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{elegido}_confirmaciones.csv", mime="text/csv", width="stretch",
                       icon=":material/download:")
    if c["Estado"] != "ARCHIVADO" and b3.button("Archivar", icon=":material/archive:", width="stretch"):
        archivar(elegido)
        st.rerun()
