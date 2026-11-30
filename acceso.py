"""
Acceso con contraseña a ISOtools.

La app puede publicarse como pública en Streamlit Community Cloud y seguir
protegida: nadie ve una página sin escribir la clave. La clave vive en los
secretos de la app, nunca en el código:

    [acceso]
    clave = "una-clave-larga"

Si no hay clave configurada la app no se abre (falla cerrada), para que un
despliegue con los secretos incompletos no quede expuesto por descuido.
"""
import hashlib
import hmac
import time

import streamlit as st

import estilos

INTENTOS_MAX = 5          # intentos fallidos antes de bloquear
BLOQUEO_SEG = 60          # segundos de espera tras agotar los intentos

#  Sesión recordada en el navegador. Los enlaces a documentos recargan la página
#  y Streamlit abre una sesión nueva; sin esto, cada clic volvía a pedir la clave.
#  La cookie guarda solo un sello firmado con la clave (no la clave): caduca sola
#  y deja de valer en cuanto se cambia la contraseña en los secretos.
COOKIE = "isotools_sesion"
DURACION_SEG = 12 * 3600  # una jornada de trabajo


def _firma(clave: str, vence: int) -> str:
    return hmac.new(clave.encode(), f"isotools|{vence}".encode(), hashlib.sha256).hexdigest()


def _sello(clave: str) -> str:
    vence = int(time.time()) + DURACION_SEG
    return f"{vence}.{_firma(clave, vence)}"


def _sello_valido(sello: str, clave: str) -> bool:
    try:
        vence_txt, firma = str(sello).split(".", 1)
        vence = int(vence_txt)
    except (ValueError, AttributeError):
        return False
    return vence > time.time() and hmac.compare_digest(firma, _firma(clave, vence))


def _cookie_actual() -> str:
    try:
        return st.context.cookies.get(COOKIE, "") or ""
    except Exception:
        return ""


def _escribir_cookie(valor: str, segundos: int) -> None:
    """Escribe (o borra, con 0 segundos) la cookie desde el navegador."""
    st.sidebar.html(
        "<script>(function(){var s=location.protocol==='https:'?'; Secure':'';"
        f"document.cookie='{COOKIE}={valor}; path=/; max-age={segundos}; SameSite=Lax'+s;}})();</script>",
        width="content", unsafe_allow_javascript=True)


def _clave_configurada() -> str:
    try:
        return str(st.secrets["acceso"]["clave"]).strip()
    except Exception:
        return ""


def restaurar_sesion() -> None:
    """
    Si el navegador trae una cookie válida, da la sesión por iniciada.
    Se llama al principio de app.py, antes de armar la navegación, para que el
    menú lateral aparezca desde la primera carga.
    """
    clave = _clave_configurada()
    if (not st.session_state.get("acceso_ok") and clave and not st.session_state.get("acceso_salio")
            and _sello_valido(_cookie_actual(), clave)):
        st.session_state["acceso_ok"] = True
        st.session_state["acceso_cookie"] = True


def verificar() -> None:
    """Muestra el ingreso y detiene la página hasta que la clave sea correcta."""
    clave_ok = _clave_configurada()
    restaurar_sesion()
    if st.session_state.get("acceso_ok"):
        if not st.session_state.get("acceso_cookie"):
            _escribir_cookie(_sello(clave_ok), DURACION_SEG)
            st.session_state["acceso_cookie"] = True
        destino = st.session_state.pop("acceso_destino", None)
        if destino and not st.query_params.to_dict():
            st.query_params.update(destino)
        return
    if st.session_state.pop("acceso_borrar_cookie", False):
        _escribir_cookie("", 0)
    if st.query_params.to_dict():
        st.session_state["acceso_destino"] = st.query_params.to_dict()

    st.markdown(estilos.cabecera(None, titulo="ISOtools",
                                 unidad="Sistema de Gestión de Calidad · ISO 9001:2015"),
                unsafe_allow_html=True)
    clave = _clave_configurada()
    _, centro, _ = st.columns([1, 1.4, 1])
    with centro:
        if not clave:
            st.markdown(estilos.aviso(
                "error", "Falta configurar la contraseña",
                "Agrega en Settings ▸ Secrets de la app el bloque<br><code>[acceso]</code><br>"
                "<code>clave = \"tu-clave\"</code><br>y vuelve a cargar la página."), unsafe_allow_html=True)
            st.stop()

        espera = st.session_state.get("acceso_bloqueo", 0) - time.time()
        with st.form("ingreso", border=True):
            st.markdown("**Acceso restringido al personal de STARTEC S.A.**")
            escrita = st.text_input("Contraseña", type="password", key="acceso_clave")
            entrar = st.form_submit_button("Entrar", type="primary", width="stretch")

        if entrar:
            if espera > 0:
                st.warning(f"Demasiados intentos. Espera {int(espera) + 1} segundos.")
            elif hmac.compare_digest(escrita.encode(), clave.encode()):
                st.session_state["acceso_ok"] = True
                st.session_state.pop("acceso_salio", None)
                st.session_state.pop("acceso_fallos", None)
                st.rerun()
            else:
                fallos = st.session_state.get("acceso_fallos", 0) + 1
                st.session_state["acceso_fallos"] = fallos
                if fallos >= INTENTOS_MAX:
                    st.session_state["acceso_bloqueo"] = time.time() + BLOQUEO_SEG
                    st.session_state["acceso_fallos"] = 0
                    st.error(f"Contraseña incorrecta. Ingreso bloqueado {BLOQUEO_SEG} segundos.")
                else:
                    st.error(f"Contraseña incorrecta. Te quedan {INTENTOS_MAX - fallos} intento(s).")
        st.caption("¿No tienes la contraseña? Pídela a Gestión y Control.")
    st.stop()


def boton_salir() -> None:
    """Cierra la sesión desde la barra lateral."""
    if st.sidebar.button("Cerrar sesión", width="stretch"):
        for k in ("acceso_ok", "acceso_fallos", "acceso_bloqueo", "acceso_cookie"):
            st.session_state.pop(k, None)
        st.session_state["acceso_salio"] = True        # no reingresar con la cookie vieja
        st.session_state["acceso_borrar_cookie"] = True
        st.rerun()
