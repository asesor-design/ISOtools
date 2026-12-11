"""Administración: usuarios, auditoría de uso y movimientos (solo Administrador)."""
from __future__ import annotations

from datetime import timedelta

import pandas as pd
import streamlit as st

import usuarios as us

EVENTOS = {
    "INICIO_SESION": "Inicio de sesión", "FALLO_INICIO": "Intento fallido", "CIERRE_SESION": "Cierre de sesión",
    "VISITA": "Visita de página", "CAMBIO_CLAVE": "Cambio de contraseña", "FIRMA_REGISTRADA": "Firma registrada",
    "USUARIO_CREADO": "Usuario creado", "ACCESO_ENVIADO": "Acceso enviado por correo", "USUARIO_EDITADO": "Usuario editado", "CLAVE_RESTABLECIDA": "Contraseña restablecida",
}


def pagina() -> None:
    if not us.es_admin():
        st.error("Solo el administrador puede ver esta página.")
        st.stop()
    t_us, t_au, t_mo = st.tabs(["Usuarios", "Auditoría de uso", "Movimientos de datos"])
    with t_us:
        _usuarios()
    with t_au:
        _auditoria()
    with t_mo:
        _movimientos()


# ------------------------------------------------------------------ usuarios
def _mostrar_temporal(usuario: str, temporal: str, enviado: str = "") -> None:
    st.success(f"Contraseña temporal de **{usuario}** (se muestra una sola vez; al entrar deberá cambiarla):")
    st.code(temporal, language=None)
    if enviado:
        (st.info if enviado.startswith("Enviado") else st.warning)(enviado)


def _enviar_acceso(usuario: str, temporal: str, nuevo: bool) -> str:
    """Envía al usuario su acceso por correo. Devuelve el texto del resultado."""
    import correo
    if not correo.disponible():
        return "No se envió correo: falta configurar el envío ([correo] en los secretos)."
    u = us.buscar(usuario) or {}
    try:
        correo.enviar([usuario], "Su acceso a ISOtools · STARTEC",
                      correo.correo_acceso(u.get("Nombre", ""), usuario, temporal, u.get("Rol", ""), nuevo))
        us.auditar("ACCESO_ENVIADO", "Administración", usuario)
        return f"Enviado por correo a {usuario}."
    except Exception as e:
        return f"No se pudo enviar el correo a {usuario}: {str(e)[:150]}. Entréguele la contraseña en persona."


def _cargos() -> list[str]:
    """Cargos del organigrama del Manual (EST-SGC-MAN-001)."""
    try:
        import difusion
        import paginas as pg
        return difusion.cargos_organigrama(pg.repo())
    except Exception:
        return []


def _enviar_cargo(usuario: str, nombre: str, cargo: str) -> str:
    try:
        import difusion
        difusion.enviar_personal(usuario, nombre, cargo)
        us.auditar("DIFUSION_ENVIO", "Administración", f"{usuario} · {cargo}")
        return f"Comunicado de cargo ({cargo}) enviado a {usuario}."
    except Exception as e:
        return f"No se pudo enviar el comunicado de cargo: {str(e)[:150]}"


def _usuarios() -> None:
    try:
        df = us.tabla_usuarios()
    except Exception as e:
        st.error(f"No se pudo leer la pestaña «Usuarios» de la hoja: {e}")
        return
    actual = us.actual()
    if actual.get("Usuario") == "acceso-general":
        st.warning("Está usando la **contraseña general**. Cree primero su propio usuario como Administrador: "
                   "en cuanto exista un usuario, la contraseña general deja de abrir la app.")

    temp = st.session_state.pop("adm_temporal", None)
    if temp:
        _mostrar_temporal(*temp)

    with st.expander("Roles y lo que puede ver cada uno"):
        for rol, desc in us.DESCRIPCION_ROLES.items():
            st.markdown(f"- **{rol}:** {desc}")

    with st.container(border=True):
        st.markdown("**Nuevo usuario**")
        with st.form("nuevo_usuario", clear_on_submit=True):
            a, b = st.columns(2)
            usuario = a.text_input("Usuario (correo)", placeholder="nombre@startec.com.ec")
            nombre = b.text_input("Nombre completo")
            c, d = st.columns(2)
            rol = c.selectbox("Rol en la app", us.ROLES, index=2, help="Qué puede ver y hacer en ISOtools.")
            cargo = d.selectbox("Cargo (organigrama)", _cargos(), index=None, placeholder="Elija el cargo",
                                help="El papel que desempeña según el organigrama: decide qué comunicado de "
                                     "cargo recibe y qué responsabilidades y documentos le corresponden.")
            import correo as _c
            avisar = st.checkbox("Enviarle por correo su usuario y contraseña temporal", value=_c.disponible(),
                                 disabled=not _c.disponible())
            avisar_cargo = st.checkbox("Enviarle también su comunicado de cargo (política, rol y documentos)",
                                       value=_c.disponible(), disabled=not _c.disponible())
            crear = st.form_submit_button("Crear usuario", type="primary", icon=":material/person_add:")
        if crear:
            if "@" not in usuario or not nombre.strip():
                st.error("Escriba un correo válido y el nombre.")
            else:
                try:
                    temporal = us.crear(usuario, nombre, rol, actual.get("Usuario", ""), cargo or "")
                    us.auditar("USUARIO_CREADO", "Administración",
                               f"{us.normalizar_usuario(usuario)} · {rol} · {cargo or 'sin cargo'}")
                    _sincronizar(silencioso=True)
                    enviado = _enviar_acceso(us.normalizar_usuario(usuario), temporal, True) if avisar else ""
                    if avisar_cargo and cargo:
                        enviado += " " + _enviar_cargo(us.normalizar_usuario(usuario), nombre.strip(), cargo)
                    st.session_state["adm_temporal"] = (us.normalizar_usuario(usuario), temporal, enviado)
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    if df.empty:
        st.info("Aún no hay usuarios. Cree el suyo como Administrador.")
        return

    with st.container(border=True):
        st.markdown("**Correos para los avisos**")
        st.caption("Los usuarios con rol Supervisor o Administrador pasan con su correo a la hoja de "
                   "supervisores: así cada supervisor recibe los vencimientos de su equipo y el "
                   "Administrador, el consolidado. Se hace solo al crear o editar un usuario.")
        if st.button("Sincronizar ahora", icon=":material/sync:", key="adm_sync"):
            _sincronizar(silencioso=False)

    vista = df[["Usuario", "Nombre", "Rol", "Cargo", "Estado", "Ultimo_Acceso", "Creado"]].rename(
        columns={"Rol": "Rol en la app", "Cargo": "Cargo (organigrama)", "Ultimo_Acceso": "Último acceso"})
    sin_cargo = df[(df["Estado"].astype(str).str.upper() == "ACTIVO") & (df["Cargo"].astype(str).str.strip() == "")]
    if not sin_cargo.empty:
        st.warning(f"{len(sin_cargo)} usuario(s) activo(s) sin cargo del organigrama: " + ", ".join(sin_cargo["Usuario"])
                   + ". Asígneselo abajo para poder enviarles su comunicado de cargo.")
    st.dataframe(vista, hide_index=True, width="stretch")

    with st.container(border=True):
        st.markdown("**Editar un usuario**")
        elegido = st.selectbox("Usuario", df["Usuario"].tolist(), key="adm_sel")
        u = us.buscar(elegido) or {}
        a, b, c, d = st.columns([1, 1.4, 1, 1])
        nuevo_rol = a.selectbox("Rol en la app", us.ROLES,
                                index=us.ROLES.index(u.get("Rol")) if u.get("Rol") in us.ROLES else 2,
                                key=f"adm_rol_{elegido}")
        opciones = _cargos()
        cargo_actual = str(u.get("Cargo", "")).strip()
        if not cargo_actual:
            try:
                import difusion
                cargo_actual = difusion.cargo_sugerido(u)
            except Exception:
                cargo_actual = ""
        nuevo_cargo = b.selectbox("Cargo (organigrama)", opciones,
                                  index=opciones.index(cargo_actual) if cargo_actual in opciones else None,
                                  placeholder="Elija el cargo", key=f"adm_cargo_{elegido}")
        nuevo_estado = c.selectbox("Estado", ["ACTIVO", "INACTIVO"],
                                   index=0 if str(u.get("Estado", "")).upper() == "ACTIVO" else 1,
                                   key=f"adm_est_{elegido}")
        d.write("")
        if d.button("Guardar cambios", key="adm_guardar", width="stretch"):
            if elegido == actual.get("Usuario") and (nuevo_rol != us.ADMIN or nuevo_estado != "ACTIVO"):
                st.error("No puede quitarse a sí mismo el rol de Administrador ni desactivarse.")
            else:
                us.editar(elegido, Rol=nuevo_rol, Estado=nuevo_estado, Cargo=nuevo_cargo or "")
                us.auditar("USUARIO_EDITADO", "Administración",
                           f"{elegido} · {nuevo_rol} · {nuevo_cargo or 'sin cargo'} · {nuevo_estado}")
                _sincronizar(silencioso=True)
                st.success("Cambios guardados.")
                st.rerun()
        import correo as _c
        if st.button(f"Enviarle su comunicado de cargo{f' ({nuevo_cargo})' if nuevo_cargo else ''}",
                     key="adm_cargo_mail", icon=":material/badge:", width="stretch",
                     disabled=not (nuevo_cargo and _c.disponible()),
                     help="Correo propio con la política, su lugar en el organigrama, lo que le toca hacer y los "
                          "documentos que lo vinculan, con el enlace a la evaluación de 5 preguntas. Guarde antes "
                          "el cargo si lo cambió."):
            if nuevo_cargo != str(u.get("Cargo", "")).strip():
                us.editar(elegido, Cargo=nuevo_cargo)
            st.success(_enviar_cargo(elegido, u.get("Nombre", ""), nuevo_cargo))
        r1, r2 = st.columns(2)
        if r1.button("Restablecer contraseña", key="adm_reset", icon=":material/lock_reset:", width="stretch"):
            temporal = us.restablecer(elegido)
            us.auditar("CLAVE_RESTABLECIDA", "Administración", elegido)
            st.session_state["adm_temporal"] = (elegido, temporal, "")
            st.rerun()
        import correo as _c
        if r2.button("Restablecer y enviar por correo", key="adm_reset_mail", icon=":material/forward_to_inbox:",
                     width="stretch", disabled=not _c.disponible(), help="Genera una contraseña temporal nueva y se la envía."):
            temporal = us.restablecer(elegido)
            us.auditar("CLAVE_RESTABLECIDA", "Administración", elegido)
            st.session_state["adm_temporal"] = (elegido, temporal, _enviar_acceso(elegido, temporal, False))
            st.rerun()

    #  Quienes nunca entraron: su contraseña temporal no se guarda, así que se genera una nueva.
    nunca = df[(df["Estado"].astype(str).str.upper() == "ACTIVO") & (df["Debe_Cambiar"].astype(str).str.upper() == "SI")
               & (df["Ultimo_Acceso"].astype(str).str.strip() == "")]
    nunca = nunca[nunca["Usuario"] != actual.get("Usuario")]
    if not nunca.empty:
        import correo as _c
        with st.container(border=True):
            st.markdown(f"**{len(nunca)} usuario(s) aún no han entrado**")
            st.caption("Por seguridad la app no guarda la contraseña temporal. Este botón genera una nueva para "
                       "cada uno y se la envía por correo: " + ", ".join(nunca["Usuario"]))
            if st.button("Enviar el acceso a todos ellos", key="adm_masivo", icon=":material/send:",
                         disabled=not _c.disponible()):
                resultados = []
                with st.spinner("Enviando…"):
                    for u_ in nunca["Usuario"]:
                        t_ = us.restablecer(u_)
                        us.auditar("CLAVE_RESTABLECIDA", "Administración", u_)
                        resultados.append({"Usuario": u_, "Resultado": _enviar_acceso(u_, t_, True)})
                st.dataframe(pd.DataFrame(resultados), hide_index=True, width="stretch")


def _sincronizar(silencioso: bool) -> None:
    try:
        res = us.sincronizar_supervisores()
        us.auditar("SINCRONIZAR_SUPERVISORES", "Administración", f"{len(res)} usuario(s)")
        if not silencioso:
            if res:
                st.dataframe(pd.DataFrame(res), hide_index=True, width="stretch")
            else:
                st.info("No hay usuarios activos con rol Supervisor o Administrador.")
    except Exception as e:
        st.error(f"No se pudo actualizar la hoja de supervisores: {e}")


# ------------------------------------------------------------------ auditoría
def _auditoria() -> None:
    df = us.leer_auditoria()
    if df.empty:
        st.info("Aún no hay eventos registrados. Se anotan desde el primer ingreso con usuario.")
        return
    hoy = pd.Timestamp.now().normalize()
    a, b, c = st.columns([1.6, 1.6, 1.6])
    rango = a.date_input("Período", value=((hoy - timedelta(days=7)).date(), hoy.date()), format="DD/MM/YYYY")
    quienes = b.multiselect("Usuarios", sorted(x for x in df["Usuario"].unique() if x), placeholder="Todos")
    tipos = c.multiselect("Eventos", sorted(df["Evento"].unique()), placeholder="Todos",
                          format_func=lambda e: EVENTOS.get(e, e))
    f = df.copy()
    if isinstance(rango, (tuple, list)) and len(rango) == 2:
        f = f[(f["Fecha"] >= pd.Timestamp(rango[0])) & (f["Fecha"] < pd.Timestamp(rango[1]) + pd.Timedelta(days=1))]
    if quienes:
        f = f[f["Usuario"].isin(quienes)]
    if tipos:
        f = f[f["Evento"].isin(tipos)]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Usuarios activos", f.loc[f["Evento"] == "INICIO_SESION", "Usuario"].nunique())
    k2.metric("Inicios de sesión", int((f["Evento"] == "INICIO_SESION").sum()))
    k3.metric("Intentos fallidos", int((f["Evento"] == "FALLO_INICIO").sum()))
    k4.metric("Páginas visitadas", int((f["Evento"] == "VISITA").sum()))

    fallidos = f[f["Evento"] == "FALLO_INICIO"]
    if len(fallidos) >= 5:
        st.warning(f"{len(fallidos)} intentos fallidos en el período. Revise si alguien intenta adivinar contraseñas.")

    izq, der = st.columns(2)
    with izq:
        st.markdown("**Actividad por día**")
        por_dia = f.dropna(subset=["Fecha"]).groupby(f["Fecha"].dt.date).size()
        if not por_dia.empty:
            st.bar_chart(por_dia, height=220, color="#2F6DAA")
    with der:
        st.markdown("**Páginas más usadas**")
        top = (f[f["Evento"] == "VISITA"].groupby("Pagina").size().sort_values(ascending=False).head(8)
               .reset_index(name="Visitas"))
        st.dataframe(top, hide_index=True, width="stretch")

    st.markdown("**Uso por usuario**")
    resumen = (f.groupby(["Usuario", "Nombre"]).agg(
        Sesiones=("Evento", lambda x: (x == "INICIO_SESION").sum()),
        Visitas=("Evento", lambda x: (x == "VISITA").sum()),
        Ultimo=("Marca_Temporal", "first")).reset_index().rename(columns={"Ultimo": "Última actividad"}))
    st.dataframe(resumen, hide_index=True, width="stretch")

    st.markdown("**Detalle de eventos**")
    detalle = f[["Marca_Temporal", "Usuario", "Rol", "Evento", "Pagina", "Detalle", "IP"]].copy()
    detalle["Evento"] = detalle["Evento"].map(lambda e: EVENTOS.get(e, e))
    st.dataframe(detalle.rename(columns={"Marca_Temporal": "Fecha y hora", "Pagina": "Página"}),
                 hide_index=True, width="stretch", height=380)
    st.download_button("Descargar auditoría (CSV)", detalle.to_csv(index=False).encode("utf-8-sig"),
                       file_name="auditoria_isotools.csv", mime="text/csv", icon=":material/download:")


def _movimientos() -> None:
    st.caption("Cambios hechos en los datos (fichas, certificados, estados) desde la app. Es un registro de "
               "solo-anexado: no se edita ni se borra.")
    try:
        import personas
        df = personas.bitacora(500)
    except Exception as e:
        st.error(f"No se pudo leer la bitácora: {e}")
        return
    if df.empty:
        st.info("Sin movimientos registrados.")
        return
    st.dataframe(df.rename(columns={"Marca_Temporal": "Fecha y hora", "Accion": "Acción",
                                    "Origen": "Hecho por"}), hide_index=True, width="stretch", height=420)
