"""
Socialización de la política, persona por persona.

Gestión y Control asigna a cada usuario su cargo del sistema (EST-SGC-MAN-001) y le envía
un correo propio con: la política en breve, su rol, lo que le toca según los documentos,
los documentos que lo vinculan y el enlace a la evaluación de comprensión. La persona
responde las preguntas de EST-SGC-DIF-REG-001 en la app; con 4 de 5 aprueba. Cada envío y
cada evaluación quedan en la hoja «Difusión política»: es la evidencia de comunicación y
toma de conciencia (ISO 9001 5.2.2, 7.3 y 7.4; BASC, difusión de la política).
"""
from __future__ import annotations

import html
import re

import pandas as pd
import streamlit as st

import usuarios as us

POLITICA = "EST-SGC-POL-001"
REGISTRO = "EST-SGC-DIF-REG-001"
APRUEBA = 4

HOJA_CARGOS = "Cargos usuarios"
COLUMNAS_CARGOS = ["Usuario", "Nombre", "Cargo", "Actualizado"]
HOJA_EVENTOS = "Difusión política"
COLUMNAS_EVENTOS = ["Marca_Temporal", "Usuario", "Nombre", "Cargo", "Evento", "Respuestas", "Correctas",
                    "Aprobado", "Version_Politica"]

#  Respaldo por si el registro EST-SGC-DIF-REG-001 no se pudiera leer
_PREGUNTAS_RESPALDO = [
    ("Si su certificado de trabajo en alturas está vencido, ¿qué pasa?",
     ["Puede trabajar si tiene experiencia", "No se le asignan tareas en altura hasta renovarlo",
      "Lo renueva al terminar el servicio"], 1),
    ("Un proveedor le ofrece un regalo para que lo recomienden. ¿Qué hace?",
     ["Lo acepta si es pequeño", "Lo rechaza y lo reporta por el canal de denuncias", "Lo comparte con el equipo"], 1),
    ("¿Qué debe hacer antes de iniciar un servicio en campo?",
     ["Llenar el checklist previo en Iristrace", "Empezar y llenar todo al final", "Esperar a que el cliente lo pida"], 0),
    ("Ve a una persona sin identificación sacando material de un sitio de trabajo. ¿Qué hace?",
     ["Nada, no es su responsabilidad", "Lo reporta de inmediato a su supervisor o a la Gerencia General",
      "Lo comenta en el grupo de chat"], 1),
    ("¿Puede denunciar sin dar su nombre?",
     ["Sí, y STARTEC protege a quien denuncia", "No, siempre debe identificarse", "Solo si es jefe"], 0),
]


# ------------------------------------------------------------------ contenido (sin Streamlit)
def preguntas(repo) -> list[tuple[str, list[str], int]]:
    """Las preguntas de comprensión tal como están en EST-SGC-DIF-REG-001."""
    d = repo.docs.get(REGISTRO)
    if not d:
        return _PREGUNTAS_RESPALDO
    texto = d.body
    m = re.search(r"Respuestas correctas[^:]*:\s*(.+)", texto)
    claves = dict(re.findall(r"(\d)\s*([abc])", m.group(1))) if m else {}
    salida = []
    for num, enunciado, opciones in re.findall(r"^(\d)\.\s+\*\*(.+?)\*\*\s*\n\s+(a\).+)$", texto, flags=re.M):
        partes = [p.strip() for p in re.split(r"\s*·\s*(?=[abc]\))", opciones)]
        ops = [re.sub(r"^[abc]\)\s*", "", p) for p in partes]
        if len(ops) < 2 or num not in claves:
            return _PREGUNTAS_RESPALDO
        salida.append((enunciado.strip(), ops, "abc".index(claves[num])))
    return salida or _PREGUNTAS_RESPALDO


def politica_en_breve(repo) -> str:
    d = repo.docs.get(POLITICA)
    if not d:
        return ""
    m = re.search(r"## Política en breve\s*\n+>\s*(.+)", d.body)
    return m.group(1).strip() if m else d.resumen


def compromisos(repo) -> list[str]:
    """Primer renglón de cada compromiso de la política (para el correo)."""
    d = repo.docs.get(POLITICA)
    if not d:
        return []
    salida = []
    for seccion in ("Compromisos de calidad", "Compromisos de control y seguridad"):
        m = re.search(rf"## {seccion}\s*\n(.*?)(?=\n## )", d.body, flags=re.S)
        if m:
            salida += [x.strip()[2:] for x in m.group(1).splitlines() if x.strip().startswith("- ")]
    return salida


MACRO = {"EST": "Estratégico", "MIS": "Misional (operaciones)", "APO": "Apoyo"}


def cargos_organigrama(repo) -> list[str]:
    """Cargos en el orden del organigrama del Manual (EST-SGC-MAN-001)."""
    import sgc
    lista = [f["Cargo"] for f in sgc.organigrama(repo) if f.get("Cargo")]
    return lista or [c for c in sgc.CARGOS if c != "Representante Legal"]


def posicion(repo, cargo: str) -> dict:
    """Lugar del cargo en el organigrama: a quién reporta, quién le reporta, proceso y función."""
    import sgc
    filas = sgc.organigrama(repo)
    f = next((x for x in filas if sgc.norm(x["Cargo"]) == sgc.norm(cargo)), None)
    if not f:
        return {}
    return {"Reporta a": f.get("Reporta a", "—"),
            "Le reportan": ", ".join(x["Cargo"] for x in filas if sgc.norm(x.get("Reporta a", "")) == sgc.norm(cargo)),
            "Proceso": MACRO.get(f.get("Macroproceso", ""), f.get("Macroproceso", "")),
            "Función principal": f.get("Función principal", "")}


def contenido(repo, cargo: str) -> dict:
    """Lo que el sistema le asigna al cargo, con los documentos que lo vinculan."""
    import sgc
    x = sgc.responsabilidades(repo, cargo)
    if not x["rol"]:
        man = repo.docs.get("EST-SGC-MAN-001")
        claves = sgc.CARGOS.get(cargo, [sgc.norm(cargo)])
        for _, _, head, filas in (sgc.tablas_con_seccion(man) if man else []):
            if head and head[0] == "Cargo real":
                for f in filas:
                    if any(k in sgc.norm(f["Cargo real"]) for k in claves):
                        x["rol"] = f["Rol dentro del SGC"]
    transv = sgc.transversales(repo).get(cargo, {})
    tareas = x["politicas"] + x["tareas"]
    codigos = []
    for f in tareas:
        if f["Documento"] not in codigos:
            codigos.append(f["Documento"])
    for g in x["registros"]:
        for o in g.origen:
            if o not in codigos:
                codigos.append(o)
    for c in (POLITICA, "EST-DIR-GOB-POL-001"):
        if c not in codigos:
            codigos.insert(0, c)
    documentos = [(c, repo.docs[c].titulo) for c in codigos if c in repo.docs]
    return {"rol": x["rol"], "posicion": posicion(repo, cargo), "transversales": {k: v for k, v in transv.items() if v and v != "—"},
            "tareas": tareas, "registros": x["registros"], "documentos": documentos,
            "habilitantes": {k: v for k, v in x["habilitantes"].items()
                             if v and v not in ("No", "—") and "criticidad" not in k.lower()},
            "criticidad": next((v for k, v in x["habilitantes"].items() if "criticidad" in k.lower()), "")}


def _mayus(t: str) -> str:
    t = str(t).strip()
    return t[:1].upper() + t[1:]


def html_personal(repo, nombre: str, cargo: str, url_app: str, max_tareas: int = 10) -> str:
    """Correo propio de una persona: política, su rol, lo que le toca y sus documentos."""
    import correo
    e = html.escape
    c = contenido(repo, cargo)
    pol = repo.docs.get(POLITICA)
    version = pol.version if pol else ""

    def enlace(codigo, texto):
        return (f'<a href="{url_app}/documentos?doc={codigo}" style="color:#2F6DAA">{e(texto)}</a>'
                if url_app else e(texto))

    h = [f"<p>Hola, {e(nombre)}.</p>",
         "<p>STARTEC tiene un Sistema de Gestión Integrado de calidad (ISO 9001) y de control y seguridad (BASC). "
         "Todo parte de una sola política, que el Gerente General aprobó y que nos obliga a todos. "
         "En este correo está lo que a usted le toca, según su cargo.</p>",
         f"<h3 style='margin:16px 0 6px;color:#2F6DAA'>1. La política en breve</h3>"
         f"<blockquote style='margin:8px 0;padding:10px 14px;background:#F3F5F7;border-left:4px solid #E8820C'>"
         f"{e(politica_en_breve(repo))}</blockquote>"]
    comp = compromisos(repo)
    if comp:
        h.append("<ul style='margin:6px 0 12px 18px;padding:0'>" + "".join(
            f"<li style='margin:3px 0'>{e(x)}</li>" for x in comp) + "</ul>")
    h.append(f"<p>Léala completa: {enlace(POLITICA, f'{POLITICA} · versión {version}')}.</p>")

    h.append(f"<h3 style='margin:16px 0 6px;color:#2F6DAA'>2. Su cargo: {e(cargo)}</h3>")
    if c["posicion"]:
        pos = {k: v for k, v in c["posicion"].items() if v and v != "—"}
        h.append("<p style='margin:6px 0 2px'><b>Su lugar en el organigrama</b></p>"
                 "<table style='border-collapse:collapse;margin:4px 0 8px;font-size:13px'>" + "".join(
                     f"<tr><td style='padding:4px 10px;background:#F3F5F7'><b>{e(k)}</b></td>"
                     f"<td style='padding:4px 10px'>{e(v)}</td></tr>" for k, v in pos.items()) + "</table>")
    if c["rol"]:
        h.append(f"<p><b>Su rol en el sistema:</b> {e(c['rol'])}</p>")
    if c["transversales"]:
        h.append("<table style='border-collapse:collapse;margin:6px 0;font-size:13px'>" + "".join(
            f"<tr><td style='padding:5px 10px;background:#F3F5F7;vertical-align:top'><b>{e(k)}</b></td>"
            f"<td style='padding:5px 10px'>{e(v)}</td></tr>" for k, v in c["transversales"].items()) + "</table>")

    if c["tareas"]:
        h.append("<h3 style='margin:16px 0 6px;color:#2F6DAA'>3. Lo que le toca hacer</h3>"
                 "<ul style='margin:6px 0 8px 18px;padding:0'>" + "".join(
                     f"<li style='margin:4px 0'>{e(_mayus(f['Qué']))} <span style='color:#77818B'>({e(f['Documento'])})"
                     f"</span></li>" for f in c["tareas"][:max_tareas]) + "</ul>")
        if len(c["tareas"]) > max_tareas:
            resto = len(c["tareas"]) - max_tareas
            ver = (f'<a href="{url_app}/mi-cargo?cargo={e(cargo)}">Mi cargo</a>' if url_app else "Mi cargo")
            h.append(f"<p style='font-size:13px'>Y {resto} responsabilidades más: véalas todas en {ver}.</p>")
    if c["registros"]:
        h.append("<p><b>Registros que usted llena o archiva:</b> " + ", ".join(
            e(f"{g.codigo} ({g.nombre})") for g in c["registros"][:8])
            + ("…" if len(c["registros"]) > 8 else "") + "</p>")
    if c.get("criticidad"):
        h.append(f"<p><b>Nivel de criticidad del cargo (BASC):</b> {e(c['criticidad'])}</p>")
    if c["habilitantes"]:
        h.append("<p><b>Certificados que necesita vigentes:</b> " + ", ".join(
            e(f"{k}: {v}" if v not in ("Sí", "Si") else k) for k, v in c["habilitantes"].items()) + "</p>")

    h.append("<h3 style='margin:16px 0 6px;color:#2F6DAA'>4. Documentos que lo vinculan</h3>"
             "<table style='border-collapse:collapse;font-size:13px'>" + "".join(
                 f"<tr><td style='padding:3px 10px 3px 0;font-family:monospace;white-space:nowrap'>{enlace(cod, cod)}</td>"
                 f"<td style='padding:3px 0'>{e(tit)}</td></tr>" for cod, tit in c["documentos"]) + "</table>")

    h.append("<h3 style='margin:16px 0 6px;color:#2F6DAA'>5. Confirme que lo entendió</h3>"
             "<p>Responda 5 preguntas cortas en ISOtools (2 minutos). Con 4 respuestas correctas queda registrada "
             "su difusión. Si tiene una duda, escríbale a Gestión y Control.</p>"
             "<p style='font-size:13px'>Para reportar una desviación o una actividad sospechosa use el canal de "
             "denuncias de la política: puede hacerlo sin dar su nombre y sin represalias.</p>")
    boton = ("Responder la evaluación", f"{url_app}/difusion") if url_app else None
    return correo.plantilla("La política del Sistema Integrado y su cargo", "".join(h), boton)


def calificar(respuestas: list[int], claves: list[int]) -> int:
    return sum(1 for r, k in zip(respuestas, claves) if r == k)


PALABRAS_CARGO = [("asistente contable", "Asistente contable"), ("contab", "Contabilidad"),
                  ("jefe de operaciones", "Jefa de Operaciones"), ("jefa de operaciones", "Jefa de Operaciones"),
                  ("gerente general", "Gerencia General"), ("gerencia", "Gerencia General"),
                  ("supervisor", "Supervisor de campo"), ("tecnic", "Técnicos de campo"),
                  ("ayudante", "Técnicos de campo"), ("operativo", "Técnicos de campo"),
                  ("gestion y control", "Gestión y Control"), ("cumplimiento", "Gestión y Control")]


def cargo_desde_texto(texto: str) -> str:
    import sgc
    t = sgc.norm(texto)
    return next((c for k, c in PALABRAS_CARGO if k in t), "")


@st.cache_data(ttl=300, show_spinner=False)
def _cargos_fichas() -> dict[str, str]:
    """Nombre normalizado → cargo del organigrama, según el campo Rol de la ficha del colaborador."""
    import personas
    import sgc
    try:
        df = personas.colaboradores()
    except Exception:
        return {}
    out = {}
    for _, f in df.iterrows():
        cargo = cargo_desde_texto(f.get("Rol", ""))
        if cargo and str(f.get("Estado", "")).upper() != "INACTIVO":
            out[" ".join(sorted(sgc.norm(f.get("Nombre", "")).split()))] = cargo
    return out


def cargo_sugerido(fila: dict) -> str:
    """Cargo probable de un usuario, para no empezar en blanco."""
    import sgc
    nombre, usuario = sgc.norm(fila.get("Nombre", "")), str(fila.get("Usuario", "")).lower()
    if "zapatier" in nombre or usuario.startswith("fzapatier"):
        return "Gerencia General"
    if usuario.startswith("asesor@") or "vega castro" in nombre:
        return "Gestión y Control"
    tokens = set(nombre.split())
    if len(tokens) >= 2:
        for clave, cargo in _cargos_fichas().items():
            if tokens <= set(clave.split()) or (len(tokens & set(clave.split())) >= 3):
                return cargo
    if fila.get("Rol") == us.SUPERVISOR:
        return "Supervisor de campo"
    return ""


# ------------------------------------------------------------------ hojas
@st.cache_resource(show_spinner=False)
def _hoja_cargos():
    import personas
    return personas._abrir(HOJA_CARGOS, COLUMNAS_CARGOS)


@st.cache_resource(show_spinner=False)
def _hoja_eventos():
    import personas
    return personas._abrir(HOJA_EVENTOS, COLUMNAS_EVENTOS)


def _leer(hoja_cab, columnas) -> pd.DataFrame:
    import nucleo
    hoja, _ = hoja_cab
    valores = nucleo.reintentar(lambda: hoja.get_all_values())
    if len(valores) < 2:
        return pd.DataFrame(columns=columnas)
    cab = valores[0]
    df = pd.DataFrame([dict(zip(cab, (f + [""] * len(cab))[:len(cab)])) for f in valores[1:] if any(f)])
    for c in columnas:
        if c not in df.columns:
            df[c] = ""
    return df


def cargos() -> dict[str, str]:
    """Cargo del organigrama de cada usuario: el de la pestaña Usuarios (Administración) y, si falta, el de la
    hoja «Cargos usuarios» de la primera versión de esta pantalla."""
    out = dict(_cargos_hoja_antigua())
    try:
        u = us.tabla_usuarios()
        for _, f in u.iterrows():
            if str(f.get("Cargo", "")).strip():
                out[us.normalizar_usuario(f["Usuario"])] = str(f["Cargo"]).strip()
    except Exception:
        pass
    return out


@st.cache_data(ttl=60, show_spinner=False)
def _cargos_hoja_antigua() -> dict[str, str]:
    try:
        df = _leer(_hoja_cargos(), COLUMNAS_CARGOS)
    except Exception:
        return {}
    out = {}
    for _, f in df.iterrows():          # la última fila de cada usuario manda
        if str(f["Usuario"]).strip():
            out[us.normalizar_usuario(f["Usuario"])] = str(f["Cargo"]).strip()
    return out


@st.cache_data(ttl=60, show_spinner=False)
def eventos() -> pd.DataFrame:
    df = _leer(_hoja_eventos(), COLUMNAS_EVENTOS)
    if not df.empty:
        df["Usuario"] = df["Usuario"].map(us.normalizar_usuario)
    return df


def guardar_cargos(cambios: list[tuple[str, str, str]]) -> None:
    """Guarda el cargo en la pestaña Usuarios (columna Cargo)."""
    for u, _, c in cambios:
        us.editar(u, Cargo=c)
    if cambios:
        us.auditar("DIFUSION_CARGOS", "Comunicados", f"{len(cambios)} cargo(s) asignado(s)")


def enviar_personal(usuario: str, nombre: str, cargo: str) -> None:
    """Envía a una persona su comunicado de cargo y deja la evidencia del envío."""
    import correo
    r = _repo()
    pol = r.docs.get(POLITICA)
    version = pol.version if pol else ""
    cuerpo = html_personal(r, nombre or usuario, cargo, correo.url_app())
    correo.enviar([usuario], f"STARTEC · La política del Sistema Integrado y su cargo ({cargo})", cuerpo)
    registrar(usuario, nombre, cargo, "ENVIADO", version=version)


def registrar(usuario: str, nombre: str, cargo: str, evento: str, respuestas: str = "", correctas="",
              aprobado: str = "", version: str = "") -> None:
    import nucleo
    hoja, cab = _hoja_eventos()
    fila = {"Marca_Temporal": us._ahora(), "Usuario": usuario, "Nombre": nombre, "Cargo": cargo, "Evento": evento,
            "Respuestas": respuestas, "Correctas": correctas, "Aprobado": aprobado, "Version_Politica": version}
    nucleo.reintentar(lambda: hoja.append_row([fila.get(c, "") for c in cab], value_input_option="RAW"))
    eventos.clear()


def estado_personas(version: str) -> pd.DataFrame:
    """Una fila por usuario activo: cargo, envío y resultado de la versión vigente de la política."""
    u = us.tabla_usuarios()
    u = u[u["Estado"].str.upper() == "ACTIVO"]
    asign = cargos()
    ev = eventos()
    filas = []
    for _, x in u.iterrows():
        usr = x["Usuario"]
        if not usr or "@" not in usr:
            continue
        propios = ev[(ev["Usuario"] == usr) & (ev["Version_Politica"] == version)] if not ev.empty else ev
        env = propios[propios["Evento"] == "ENVIADO"] if not propios.empty else propios
        evs = propios[propios["Evento"] == "EVALUADO"] if not propios.empty else propios
        aprob = evs[evs["Aprobado"] == "SI"] if not evs.empty else evs
        ultimo = evs.iloc[-1] if len(evs) else None
        filas.append({
            "Usuario": usr, "Nombre": x["Nombre"], "Rol app": x["Rol"],
            "Cargo": asign.get(usr) or cargo_sugerido(x.to_dict()),
            "Cargo guardado": bool(asign.get(usr)),
            "Enviado": env.iloc[-1]["Marca_Temporal"] if len(env) else "",
            "Intentos": len(evs),
            "Correctas": f"{ultimo['Correctas']}/5" if ultimo is not None else "",
            "Estado": ("Aprobó" if len(aprob) else "No aprobó, repetir" if len(evs) else
                       "Enviado, sin responder" if len(env) else "Sin enviar"),
            "Aprobó el": aprob.iloc[0]["Marca_Temporal"] if len(aprob) else "",
        })
    return pd.DataFrame(filas)


# ------------------------------------------------------------------ interfaz
def _repo():
    import paginas as pg
    return pg.repo()


def panel_admin() -> None:
    """Pestaña de Comunicados: asignar cargos, ver el correo de cada persona, enviar y hacer seguimiento."""
    import correo
    import sgc
    r = _repo()
    pol = r.docs.get(POLITICA)
    version = pol.version if pol else ""
    st.caption(f"Cada persona recibe un correo propio con la política (versión {version}), su rol, lo que le toca "
               "según los documentos y los documentos que la vinculan. Luego responde 5 preguntas en la app; con "
               f"{APRUEBA} correctas queda registrada su difusión ({REGISTRO}). El personal de campo sin usuario "
               "recibe la charla presencial con la hoja de asistencia del mismo registro.")
    try:
        df = estado_personas(version)
    except Exception as e:
        st.error(f"No se pudo leer la hoja: {str(e)[:200]}")
        return
    if df.empty:
        st.info("No hay usuarios activos con correo.")
        return

    total = len(df)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Personas con usuario", total)
    m2.metric("Correo enviado", int((df["Enviado"] != "").sum()))
    m3.metric("Aprobaron", int((df["Estado"] == "Aprobó").sum()))
    m4.metric("Cobertura", f"{(df['Estado'] == 'Aprobó').mean():.0%}")

    st.markdown("##### 1. Cargo de cada persona")
    st.caption("Los cargos son los del organigrama del Manual (EST-SGC-MAN-001) y se guardan en el usuario: también "
               "se eligen en Usuarios y auditoría. La sugerencia sale de la ficha del colaborador y del rol en la app: "
               "revísela y guárdela. El cargo decide qué responsabilidades, documentos y lugar en el organigrama "
               "recibe cada persona.")
    with st.expander("Ver el organigrama"):
        filas_org = [{"Cargo": c, **posicion(r, c)} for c in cargos_organigrama(r)]
        st.dataframe(pd.DataFrame(filas_org), hide_index=True, width="stretch")
    editado = st.data_editor(
        df[["Usuario", "Nombre", "Rol app", "Cargo", "Estado", "Correctas", "Aprobó el"]],
        hide_index=True, width="stretch", key="dif_cargos",
        disabled=["Usuario", "Nombre", "Rol app", "Estado", "Correctas", "Aprobó el"],
        column_config={"Cargo": st.column_config.SelectboxColumn(
            "Cargo (organigrama)", options=cargos_organigrama(r), required=False,
            help="Cargos del organigrama del Manual del Sistema (EST-SGC-MAN-001).")})
    cambios = []
    for (_, a), (_, b) in zip(df.iterrows(), editado.iterrows()):
        nuevo = b["Cargo"] if isinstance(b["Cargo"], str) else ""
        if nuevo and (nuevo != a["Cargo"] or not a["Cargo guardado"]):
            cambios.append((a["Usuario"], a["Nombre"], nuevo))
    if st.button(f"Guardar cargos ({len(cambios)})", disabled=not cambios, icon=":material/save:"):
        guardar_cargos(cambios)
        st.rerun()

    st.markdown("##### 2. Vista previa del correo")
    con_cargo = df[df["Cargo"] != ""]
    elegido = st.selectbox("Persona", list(con_cargo["Usuario"]), index=None, placeholder="Elija una persona",
                           format_func=lambda x: f"{df.loc[df['Usuario'] == x, 'Nombre'].iloc[0]} · "
                                                 f"{df.loc[df['Usuario'] == x, 'Cargo'].iloc[0]}")
    url = correo.url_app()
    if elegido:
        f = df[df["Usuario"] == elegido].iloc[0]
        with st.container(border=True, height=520):
            st.html(html_personal(r, f["Nombre"] or f["Usuario"], f["Cargo"], url))

    st.markdown("##### 3. Enviar")
    pendientes = con_cargo[con_cargo["Estado"] != "Aprobó"]
    sin_enviar = con_cargo[con_cargo["Estado"] == "Sin enviar"]
    sin_cargo = total - len(con_cargo)
    if sin_cargo:
        st.warning(f"{sin_cargo} persona(s) sin cargo asignado no recibirán el correo hasta que se lo asigne.")
    if not correo.disponible():
        st.info("Falta configurar el envío de correos (bloque [correo] de los secretos).")
    c1, c2 = st.columns(2)
    a_quien = None
    if c1.button(f"Enviar a quienes no lo han recibido ({len(sin_enviar)})", type="primary",
                 disabled=sin_enviar.empty or not correo.disponible(), icon=":material/send:", width="stretch"):
        a_quien = sin_enviar
    if c2.button(f"Recordar a quienes no han aprobado ({len(pendientes)})",
                 disabled=pendientes.empty or not correo.disponible(), icon=":material/forward_to_inbox:",
                 width="stretch"):
        a_quien = pendientes
    if a_quien is not None:
        ok, errores = 0, []
        barra = st.progress(0.0)
        for i, (_, f) in enumerate(a_quien.iterrows(), 1):
            try:
                enviar_personal(f["Usuario"], f["Nombre"], f["Cargo"])
                ok += 1
            except Exception as e:
                errores.append(f"{f['Usuario']}: {str(e)[:120]}")
            barra.progress(i / len(a_quien))
        us.auditar("DIFUSION_ENVIO", "Comunicados", f"{ok} correo(s) personal(es) de la política v{version}")
        if ok:
            st.success(f"Correo enviado a {ok} persona(s).")
        for x in errores:
            st.error(x)

    st.markdown("##### 4. Evidencia")
    ev = eventos()
    st.download_button("Descargar evidencia de difusión (CSV)",
                       df.drop(columns=["Cargo guardado"]).to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"difusion_politica_v{version}.csv", mime="text/csv", icon=":material/download:")
    if not ev.empty:
        with st.expander(f"Historial de envíos y evaluaciones ({len(ev)})"):
            st.dataframe(ev.iloc[::-1], hide_index=True, width="stretch")


def pendiente_mio() -> bool:
    """¿El usuario actual todavía no aprueba la evaluación de la política vigente?"""
    u = us.actual()
    usr = us.normalizar_usuario(u.get("Usuario", ""))
    if not usr or usr == "acceso-general":
        return False
    try:
        pol = _repo().docs.get(POLITICA)
        ev = eventos()
        if ev.empty:
            return usr in cargos()
        mios = ev[(ev["Usuario"] == usr) & (ev["Version_Politica"] == (pol.version if pol else ""))]
        enviados = not mios[mios["Evento"] == "ENVIADO"].empty or usr in cargos()
        return enviados and mios[(mios["Evento"] == "EVALUADO") & (mios["Aprobado"] == "SI")].empty
    except Exception:
        return False


def aviso_inicio() -> None:
    if not pendiente_mio():
        return
    import paginas as pg
    with st.container(border=True):
        st.markdown("📜 Tiene pendiente la **evaluación de la política** del Sistema Integrado (5 preguntas).")
        if "difusion" in pg.P:
            st.page_link(pg.P["difusion"], label="Responder ahora →", icon=":material/quiz:")


def pagina() -> None:
    """Página para cada persona: su política, su cargo y la evaluación."""
    import paginas as pg
    r = _repo()
    pol = r.docs.get(POLITICA)
    version = pol.version if pol else ""
    u = us.actual()
    usr = us.normalizar_usuario(u.get("Usuario", ""))
    cargo = cargos().get(usr, "") if usr else ""
    if not cargo:
        cargo = cargo_sugerido(u)
    pg.encabezado(f"{REGISTRO} · ISO 9001 5.2.2 y 7.3 · BASC", "La política y su cargo",
                  "Lea la política en breve, revise lo que le toca según su cargo y responda 5 preguntas. "
                  f"Con {APRUEBA} respuestas correctas queda registrada su difusión.")
    st.markdown(f"> {politica_en_breve(r)}")
    st.markdown(f"Política completa: [{POLITICA} · versión {version}](documentos?doc={POLITICA})")
    if cargo:
        st.page_link(pg.P["cargo"], label=f"Ver todo lo que le toca como {cargo}", icon=":material/badge:",
                     query_params={"cargo": cargo})

    ev = eventos()
    mios = ev[(ev["Usuario"] == usr) & (ev["Version_Politica"] == version)] if usr and not ev.empty else ev.iloc[0:0]
    aprobados = mios[(mios["Evento"] == "EVALUADO") & (mios["Aprobado"] == "SI")]
    if not aprobados.empty:
        st.success(f"Usted aprobó la evaluación de la política versión {version} el "
                   f"{aprobados.iloc[0]['Marca_Temporal']} ({aprobados.iloc[0]['Correctas']}/5).",
                   icon=":material/task_alt:")
        return
    if not usr or usr == "acceso-general":
        st.info("Ingrese con su usuario para responder la evaluación.")
        return

    qs = preguntas(r)
    st.markdown("#### Evaluación de comprensión")
    with st.form("evaluacion_politica"):
        elegidas = []
        for i, (enunciado, ops, _) in enumerate(qs):
            elegidas.append(st.radio(f"**{i + 1}. {enunciado}**", ops, index=None, key=f"dif_q{i}"))
        enviar = st.form_submit_button("Enviar respuestas", type="primary", icon=":material/send:")
    if not enviar:
        return
    if any(x is None for x in elegidas):
        st.error("Responda las 5 preguntas.")
        return
    idx = [ops.index(x) for x, (_, ops, _) in zip(elegidas, qs)]
    claves = [k for _, _, k in qs]
    nota = calificar(idx, claves)
    aprobo = nota >= APRUEBA
    registrar(usr, u.get("Nombre", ""), cargo, "EVALUADO", " ".join("abc"[i] for i in idx), str(nota),
              "SI" if aprobo else "NO", version)
    us.auditar("DIFUSION_EVALUACION", "Difusión", f"{nota}/5 · {'aprobó' if aprobo else 'no aprobó'}")
    if aprobo:
        st.success(f"Aprobó con {nota} de 5. Gracias: su difusión de la política quedó registrada.",
                   icon=":material/task_alt:")
        st.balloons()
    else:
        st.warning(f"Obtuvo {nota} de 5. Revise las respuestas correctas y vuelva a intentarlo.")
    for i, ((enunciado, ops, k), x) in enumerate(zip(qs, idx)):
        if x != k:
            st.markdown(f"- **{i + 1}.** La respuesta correcta es: *{ops[k]}*")
