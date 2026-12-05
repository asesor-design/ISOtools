"""
Acceso a ISOtools con usuario y contraseña individuales.

Los usuarios viven en la pestaña «Usuarios» de la hoja (ver usuarios.py). La clave
general de los secretos ([acceso] clave) queda solo para dos casos:
  · el primer ingreso, mientras no exista ningún usuario creado, y
  · una emergencia en la que la hoja de Google no responde.
En ambos casos la sesión queda registrada como «Acceso general».

La sesión se recuerda 12 horas en el navegador con una cookie firmada (HMAC). La firma
incluye parte de la huella de la contraseña: si la contraseña cambia, la cookie deja de valer.
"""
import base64
import hashlib
import hmac
import secrets
import time

import streamlit as st

import estilos
import usuarios as us

COOKIE = "isotools_sesion"
DURACION_SEG = 12 * 3600
GENERAL = {"Usuario": "acceso-general", "Nombre": "Acceso general", "Rol": us.ADMIN}


def _clave_configurada() -> str:
    try:
        return str(st.secrets["acceso"]["clave"]).strip()
    except Exception:
        return ""


def _firma(usuario: str, vence: int, ancla: str) -> str:
    return hmac.new(_clave_configurada().encode(), f"isotools|{usuario}|{vence}|{ancla}".encode(),
                    hashlib.sha256).hexdigest()


def _ancla(u: dict) -> str:
    return str(u.get("Clave_Hash", ""))[-16:] if u.get("Usuario") != GENERAL["Usuario"] else "general"


def _sello(u: dict) -> str:
    vence = int(time.time()) + DURACION_SEG
    nombre = base64.urlsafe_b64encode(u["Usuario"].encode()).decode().rstrip("=")
    return f"{nombre}.{vence}.{_firma(u['Usuario'], vence, _ancla(u))}"


def _leer_sello(sello: str) -> dict | None:
    try:
        nombre, vence_txt, firma = str(sello).split(".", 2)
        usuario = base64.urlsafe_b64decode(nombre + "=" * (-len(nombre) % 4)).decode()
        vence = int(vence_txt)
    except Exception:
        return None
    if vence <= time.time():
        return None
    if usuario == GENERAL["Usuario"]:
        u = dict(GENERAL)
        if us.hay_usuarios():          # con usuarios creados la clave general ya no abre sesiones
            return None
    else:
        try:
            u = us.buscar(usuario)
        except Exception:
            return None
        if not u or str(u.get("Estado", "")).upper() != "ACTIVO":
            return None
    return u if hmac.compare_digest(firma, _firma(usuario, vence, _ancla(u))) else None


def _cookie_actual() -> str:
    try:
        return st.context.cookies.get(COOKIE, "") or ""
    except Exception:
        return ""


def _escribir_cookie(valor: str, segundos: int) -> None:
    st.sidebar.html(
        "<script>(function(){var s=location.protocol==='https:'?'; Secure':'';"
        f"document.cookie='{COOKIE}={valor}; path=/; max-age={segundos}; SameSite=Lax'+s;}})();</script>",
        width="content", unsafe_allow_javascript=True)


def _abrir_sesion(u: dict) -> None:
    datos = {k: u.get(k, "") for k in ("Usuario", "Nombre", "Rol", "Debe_Cambiar", "Clave_Hash")}
    st.session_state["usuario"] = datos
    st.session_state["acceso_ok"] = True
    st.session_state.setdefault("sesion_id", secrets.token_hex(4))


def restaurar_sesion() -> None:
    """Retoma la sesión desde la cookie. Se llama antes de armar la navegación."""
    if st.session_state.get("acceso_ok") and not st.session_state.get("usuario"):
        #  Sesión abierta con la versión anterior (solo contraseña general): no tiene usuario
        #  ni rol, así que se cierra y se pide ingresar de nuevo.
        for k in ("acceso_ok", "acceso_cookie"):
            st.session_state.pop(k, None)
        st.session_state["acceso_borrar_cookie"] = True
    if st.session_state.get("acceso_ok") or st.session_state.get("acceso_salio") or not _clave_configurada():
        return
    u = _leer_sello(_cookie_actual())
    if u:
        _abrir_sesion(u)
        st.session_state["acceso_cookie"] = True


def _cambio_obligatorio() -> None:
    """Primer ingreso o contraseña restablecida: hay que elegir una propia."""
    u = us.actual()
    _, centro, _ = st.columns([1, 1.4, 1])
    with centro:
        st.markdown(estilos.cabecera(None, titulo="Elija su contraseña", unidad="ISOtools · STARTEC S.A."),
                    unsafe_allow_html=True)
        st.info(f"Hola, {u.get('Nombre') or u.get('Usuario')}. Por seguridad, reemplace la contraseña temporal "
                "por una que solo usted conozca (mínimo 8 caracteres, con letras y números).")
        with st.form("cambio_clave"):
            n1 = st.text_input("Nueva contraseña", type="password")
            n2 = st.text_input("Repita la contraseña", type="password")
            ok = st.form_submit_button("Guardar y entrar", type="primary", width="stretch")
        if ok:
            problema = us.problema_clave(n1)
            if problema:
                st.error(problema)
            elif n1 != n2:
                st.error("Las contraseñas no coinciden.")
            else:
                us.cambiar_clave(u["Usuario"], n1)
                nuevo = us.buscar(u["Usuario"])
                _abrir_sesion(nuevo)
                _escribir_cookie(_sello(nuevo), DURACION_SEG)
                us.auditar("CAMBIO_CLAVE", detalle="Contraseña propia definida")
                st.rerun()
    st.stop()


def verificar() -> None:
    """Muestra el ingreso y detiene la página hasta que haya una sesión válida."""
    restaurar_sesion()
    if st.session_state.get("acceso_ok"):
        u = us.actual()
        if str(u.get("Debe_Cambiar", "")).upper() == "SI":
            _cambio_obligatorio()
        if not st.session_state.get("acceso_cookie"):
            _escribir_cookie(_sello(u), DURACION_SEG)
            st.session_state["acceso_cookie"] = True
        destino = st.session_state.pop("acceso_destino", None)
        if destino and not st.query_params.to_dict():
            st.query_params.update(destino)
        return

    if st.session_state.pop("acceso_borrar_cookie", False):
        _escribir_cookie("", 0)
    if st.query_params.to_dict():
        st.session_state["acceso_destino"] = st.query_params.to_dict()

    st.markdown(estilos.cabecera(None, titulo="ISOtools", unidad="Sistema de Gestión Integrado · ISO 9001 · BASC"),
                unsafe_allow_html=True)
    general = _clave_configurada()
    _, centro, _ = st.columns([1, 1.4, 1])
    with centro:
        if not general:
            st.markdown(estilos.aviso(
                "error", "Falta configurar el acceso",
                "Agrega en Settings ▸ Secrets el bloque<br><code>[acceso]</code><br>"
                "<code>clave = \"tu-clave\"</code><br>y vuelve a cargar la página."), unsafe_allow_html=True)
            st.stop()

        try:
            existen = not us.tabla_usuarios().empty
            hoja_ok = True
        except Exception:
            existen, hoja_ok = False, False

        with st.form("ingreso", border=True):
            st.markdown("**Acceso restringido al personal de STARTEC S.A.**")
            usuario = st.text_input("Usuario", placeholder="nombre@startec.com.ec",
                                    disabled=not existen and hoja_ok, key="acceso_usuario")
            escrita = st.text_input("Contraseña", type="password", key="acceso_clave")
            entrar = st.form_submit_button("Entrar", type="primary", width="stretch")
        if not existen:
            st.caption("Primer ingreso: use la contraseña general y cree los usuarios en Administración."
                       if hoja_ok else "La base de usuarios no responde: solo se admite la contraseña general.")

        if entrar:
            clave_u = usuario.strip() or GENERAL["Usuario"]
            espera = us.bloqueado(clave_u)
            if espera > 0:
                st.warning(f"Demasiados intentos. Espere {espera // 60 + 1} minuto(s).")
                st.stop()
            u = None
            if existen:
                cand = us.buscar(usuario)
                if cand and str(cand.get("Estado", "")).upper() == "ACTIVO" and \
                        us.verificar_clave(escrita, cand.get("Clave_Hash", "")):
                    u = cand
            elif hmac.compare_digest(escrita.encode(), general.encode()):
                u = dict(GENERAL)
            if u:
                us.limpiar_fallos(clave_u)
                _abrir_sesion(u)
                st.session_state.pop("acceso_salio", None)
                us.auditar("INICIO_SESION", usuario=u)
                if u["Usuario"] != GENERAL["Usuario"]:
                    us.marcar_acceso(u["Usuario"])
                st.rerun()
            restantes = us.anotar_fallo(clave_u)
            us.auditar("FALLO_INICIO", detalle=f"Usuario escrito: {usuario.strip()[:60]}",
                       usuario={"Usuario": us.normalizar_usuario(usuario)})
            if restantes <= 0:
                st.error("Usuario o contraseña incorrectos. Ingreso bloqueado 15 minutos.")
            else:
                st.error(f"Usuario o contraseña incorrectos. Le quedan {restantes} intento(s).")
        st.caption("¿Olvidó su contraseña? Pida a Gestión y Control que la restablezca.")
    st.stop()


def boton_salir() -> None:
    u = us.actual()
    st.sidebar.caption(f"Sesión: **{u.get('Nombre') or u.get('Usuario', '')}** · {u.get('Rol', '')}")
    if st.sidebar.button("Cerrar sesión", width="stretch"):
        us.auditar("CIERRE_SESION")
        for k in ("acceso_ok", "acceso_cookie", "usuario", "pagina_auditada"):
            st.session_state.pop(k, None)
        st.session_state["acceso_salio"] = True
        st.session_state["acceso_borrar_cookie"] = True
        st.rerun()
