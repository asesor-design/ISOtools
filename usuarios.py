"""
Usuarios de ISOtools y registro de auditoría.

Cada persona entra con su usuario (correo) y su contraseña. Las contraseñas no se
guardan: se guarda una huella PBKDF2-SHA256 con sal propia. Los usuarios viven en la
pestaña «Usuarios» de la hoja de Google y cada ingreso, página visitada y movimiento
queda en la pestaña «Auditoría» (registro de solo-anexado).

Roles:
  · Administrador — todo, incluida la administración de usuarios y la auditoría.
  · Supervisor    — sistema documental, gestión y personal habilitado.
  · Colaborador   — consulta del sistema documental, su cargo y formación.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import string
import threading
import time
import unicodedata

import pandas as pd
import streamlit as st

import ajustes as cfg
import nucleo

HOJA_USUARIOS = "Usuarios"
COLUMNAS_USUARIOS = ["Usuario", "Nombre", "Rol", "Estado", "Clave_Hash", "Debe_Cambiar",
                     "Creado", "Creado_Por", "Ultimo_Acceso", "Cargo"]
HOJA_AUDITORIA = "Auditoría"
COLUMNAS_AUDITORIA = ["Marca_Temporal", "Usuario", "Nombre", "Rol", "Evento", "Pagina", "Detalle",
                      "IP", "Sesion"]

ADMIN, SUPERVISOR, COLABORADOR = "Administrador", "Supervisor", "Colaborador"
ROLES = [ADMIN, SUPERVISOR, COLABORADOR]
DESCRIPCION_ROLES = {
    ADMIN: "Todo el sistema, usuarios y auditoría.",
    SUPERVISOR: "Documentos, gestión (NC, riesgos, indicadores) y personal habilitado.",
    COLABORADOR: "Consulta de documentos, su cargo, organigrama y formación.",
}
ITERACIONES = 240_000


# ------------------------------------------------------------------ contraseñas
def huella(clave: str, sal: bytes | None = None) -> str:
    sal = sal or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, ITERACIONES)
    return f"pbkdf2${ITERACIONES}${base64.b64encode(sal).decode()}${base64.b64encode(dk).decode()}"


def verificar_clave(clave: str, guardada: str) -> bool:
    try:
        _, it, sal, dk = guardada.split("$")
        calc = hashlib.pbkdf2_hmac("sha256", clave.encode(), base64.b64decode(sal), int(it))
        return hmac.compare_digest(calc, base64.b64decode(dk))
    except Exception:
        return False


def problema_clave(clave: str) -> str:
    """Texto del problema, o vacío si la contraseña es aceptable."""
    if len(clave) < 8:
        return "Debe tener al menos 8 caracteres."
    if not any(c.isalpha() for c in clave) or not any(c.isdigit() for c in clave):
        return "Debe combinar letras y números."
    return ""


def clave_temporal() -> str:
    """Contraseña temporal legible (sin caracteres que se confundan)."""
    letras = "".join(c for c in string.ascii_letters if c not in "lIO")
    cuerpo = "".join(secrets.choice(letras) for _ in range(6))
    return f"{cuerpo}-{secrets.randbelow(9000) + 1000}"


def normalizar_usuario(texto: str) -> str:
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    return t.strip().lower()


# ------------------------------------------------------------------ hoja de usuarios
def _hoja(nombre, columnas):
    import personas
    return personas._abrir(nombre, columnas)


@st.cache_resource(show_spinner=False)
def hoja_usuarios():
    return _hoja(HOJA_USUARIOS, COLUMNAS_USUARIOS)


@st.cache_resource(show_spinner=False)
def hoja_auditoria():
    return _hoja(HOJA_AUDITORIA, COLUMNAS_AUDITORIA)


@st.cache_data(ttl=120, show_spinner=False)
def tabla_usuarios() -> pd.DataFrame:
    hoja, _ = hoja_usuarios()
    valores = nucleo.reintentar(lambda: hoja.get_all_values())
    if len(valores) < 2:
        return pd.DataFrame(columns=COLUMNAS_USUARIOS + ["_fila"])
    cab = valores[0]
    filas = []
    for i, f in enumerate(valores[1:], start=2):
        f = (f + [""] * len(cab))[:len(cab)]
        if any(str(v).strip() for v in f):
            d = dict(zip(cab, f)); d["_fila"] = i
            filas.append(d)
    df = pd.DataFrame(filas)
    for c in COLUMNAS_USUARIOS:
        if c not in df.columns:
            df[c] = ""
    df["Usuario"] = df["Usuario"].map(normalizar_usuario)
    return df


def buscar(usuario: str) -> dict | None:
    df = tabla_usuarios()
    fila = df[df["Usuario"] == normalizar_usuario(usuario)]
    return None if fila.empty else fila.iloc[-1].to_dict()


def hay_usuarios() -> bool:
    try:
        return not tabla_usuarios().empty
    except Exception:
        return False


def _actualizar(fila: int, cambios: dict) -> None:
    hoja, cab = hoja_usuarios()
    celdas = []
    for col, val in cambios.items():
        if col in cab:
            celdas.append({"range": f"{_col(cab.index(col) + 1)}{fila}", "values": [[val]]})
    if celdas:
        nucleo.reintentar(lambda: hoja.batch_update(celdas, value_input_option="RAW"))
    tabla_usuarios.clear()


def _col(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _ahora() -> str:
    try:
        import reglas
        return reglas.sello()
    except Exception:
        return time.strftime("%d-%m-%Y %H:%M:%S")


def crear(usuario: str, nombre: str, rol: str, creado_por: str, cargo: str = "") -> str:
    """Crea el usuario con una contraseña temporal y la devuelve (se muestra una sola vez)."""
    usuario = normalizar_usuario(usuario)
    if buscar(usuario):
        raise ValueError("Ese usuario ya existe.")
    temporal = clave_temporal()
    hoja, cab = hoja_usuarios()
    datos = {"Usuario": usuario, "Nombre": nombre.strip(), "Rol": rol, "Estado": "ACTIVO",
             "Clave_Hash": huella(temporal), "Debe_Cambiar": "SI", "Creado": _ahora(),
             "Creado_Por": creado_por, "Ultimo_Acceso": "", "Cargo": cargo}
    nucleo.reintentar(lambda: hoja.append_row([datos.get(c, "") for c in cab], value_input_option="RAW"))
    tabla_usuarios.clear()
    return temporal


def restablecer(usuario: str) -> str:
    u = buscar(usuario)
    if not u:
        raise ValueError("Usuario no encontrado.")
    temporal = clave_temporal()
    _actualizar(int(u["_fila"]), {"Clave_Hash": huella(temporal), "Debe_Cambiar": "SI"})
    return temporal


def cambiar_clave(usuario: str, nueva: str) -> None:
    u = buscar(usuario)
    _actualizar(int(u["_fila"]), {"Clave_Hash": huella(nueva), "Debe_Cambiar": "NO"})


def editar(usuario: str, **cambios) -> None:
    u = buscar(usuario)
    if u:
        _actualizar(int(u["_fila"]), cambios)


def marcar_acceso(usuario: str) -> None:
    u = buscar(usuario)
    if u:
        try:
            _actualizar(int(u["_fila"]), {"Ultimo_Acceso": _ahora()})
        except Exception:
            pass


# ------------------------------------------------------------------ bloqueo por intentos
@st.cache_resource(show_spinner=False)
def _fallos() -> dict:
    return {}


INTENTOS_MAX, VENTANA_SEG, BLOQUEO_SEG = 5, 15 * 60, 15 * 60


def bloqueado(usuario: str) -> int:
    """Segundos de bloqueo restantes para ese usuario (0 si puede intentar)."""
    reg = _fallos().get(normalizar_usuario(usuario), [])
    reg = [t for t in reg if time.time() - t < VENTANA_SEG]
    if len(reg) >= INTENTOS_MAX:
        return int(BLOQUEO_SEG - (time.time() - reg[-1]))
    return 0


def anotar_fallo(usuario: str) -> int:
    clave = normalizar_usuario(usuario)
    reg = [t for t in _fallos().get(clave, []) if time.time() - t < VENTANA_SEG] + [time.time()]
    _fallos()[clave] = reg
    return INTENTOS_MAX - len(reg)


def limpiar_fallos(usuario: str) -> None:
    _fallos().pop(normalizar_usuario(usuario), None)


# ------------------------------------------------------------------ auditoría
def _ip() -> str:
    try:
        ip = getattr(st.context, "ip_address", None)
        if ip:
            return str(ip)
        h = st.context.headers
        return (h.get("X-Forwarded-For", "") or "").split(",")[0].strip()
    except Exception:
        return ""


def auditar(evento: str, pagina: str = "", detalle: str = "", usuario: dict | None = None) -> None:
    """Anota un evento en «Auditoría» sin frenar la página (se escribe en segundo plano)."""
    u = usuario or st.session_state.get("usuario") or {}
    fila = {"Marca_Temporal": _ahora(), "Usuario": u.get("Usuario", ""), "Nombre": u.get("Nombre", ""),
            "Rol": u.get("Rol", ""), "Evento": evento, "Pagina": pagina, "Detalle": str(detalle)[:400],
            "IP": _ip(), "Sesion": st.session_state.get("sesion_id", "")}

    _cola().append(fila)
    #  Las visitas se escriben en lote (ahorra cuota de Google); lo demás, en el momento.
    if evento != "VISITA" or len(_cola()) >= LOTE_AUDITORIA or time.time() - _ultimo_envio()[0] > 60:
        threading.Thread(target=_vaciar_cola, daemon=True).start()


LOTE_AUDITORIA = 10


@st.cache_resource(show_spinner=False)
def _cola() -> list:
    return []


@st.cache_resource(show_spinner=False)
def _ultimo_envio() -> list:
    return [time.time()]


@st.cache_resource(show_spinner=False)
def _candado():
    return threading.Lock()


def _vaciar_cola() -> None:
    with _candado():
        pendientes = list(_cola())
        if not pendientes:
            return
        del _cola()[:len(pendientes)]
        _ultimo_envio()[0] = time.time()
    try:
        hoja, cab = hoja_auditoria()
        nucleo.reintentar(lambda: hoja.append_rows([[f.get(c, "") for c in cab] for f in pendientes],
                                                   value_input_option="RAW"))
    except Exception as e:
        print(f"(Aviso) No se pudo escribir la auditoría: {e}")
        with _candado():                     # se devuelven a la cola para el próximo intento
            _cola()[:0] = pendientes[-200:]


@st.cache_data(ttl=60, show_spinner=False)
def leer_auditoria() -> pd.DataFrame:
    _vaciar_cola()
    try:
        hoja, _ = hoja_auditoria()
        valores = nucleo.reintentar(lambda: hoja.get_all_values())
    except Exception:
        return pd.DataFrame(columns=COLUMNAS_AUDITORIA)
    if len(valores) < 2:
        return pd.DataFrame(columns=COLUMNAS_AUDITORIA)
    cab = valores[0]
    df = pd.DataFrame([(f + [""] * len(cab))[:len(cab)] for f in valores[1:]], columns=cab)
    df["Fecha"] = pd.to_datetime(df["Marca_Temporal"], format="%d-%m-%Y %H:%M:%S", errors="coerce")
    return df.sort_values("Fecha", ascending=False, na_position="last").reset_index(drop=True)


def actual() -> dict:
    return st.session_state.get("usuario") or {}


def rol() -> str:
    return actual().get("Rol", "")


def es_admin() -> bool:
    return rol() == ADMIN


# ------------------------------------------------------------------ hoja de supervisores
def _fichas_tokens(nombre: str) -> set[str]:
    t = unicodedata.normalize("NFKD", str(nombre or "")).encode("ascii", "ignore").decode().lower()
    return {p for p in t.replace(".", " ").split() if len(p) > 1}


def sincronizar_supervisores() -> list[dict]:
    """
    Lleva a la hoja «Supervisores» el correo de cada usuario activo con rol Supervisor o
    Administrador, para que reciba los avisos de su equipo (y los administradores, el
    consolidado). El nombre del usuario se busca dentro de los nombres de la hoja sin
    importar el orden ni las tildes («Adrianna Plaza» = «Plaza Arce Adrianna Patricia»);
    si no aparece, se agrega una fila nueva.
    """
    import ajustes as cfg
    import personas
    resultado = []
    df = tabla_usuarios()
    if df.empty:
        return resultado
    candidatos = df[(df["Estado"].astype(str).str.upper() == "ACTIVO") & (df["Rol"].isin([ADMIN, SUPERVISOR]))]
    for _, u in candidatos.iterrows():
        nombre, correo = str(u["Nombre"]).strip(), str(u["Usuario"]).strip()
        perfil = cfg.PERFIL_ADMIN if u["Rol"] == ADMIN else cfg.PERFIL_SUPERVISOR
        hoja = personas.supervisores()
        buscadas = _fichas_tokens(nombre)
        coinciden = [] if hoja.empty else [
            str(n).strip() for n in hoja["Nombre"] if buscadas and buscadas <= _fichas_tokens(n)]
        coinciden = list(dict.fromkeys(coinciden))
        if len(coinciden) > 1:
            resultado.append({"Usuario": correo, "Nombre en la hoja": ", ".join(coinciden),
                              "Resultado": "Varios nombres coinciden: corríjalo a mano en Equipo → Supervisores"})
            continue
        destino = coinciden[0] if coinciden else nombre
        previo = None if hoja.empty else hoja[hoja["Nombre"].astype(str).str.strip() == destino]
        if previo is not None and not previo.empty:
            fila = previo.iloc[0]
            #  Un administrador también puede supervisar, pero su perfil manda para el consolidado.
            if (str(fila.get("Correo", "")).strip().lower() == correo.lower()
                    and str(fila.get("Rol", "")).strip() == perfil
                    and str(fila.get("Estado", "")).strip().upper() == cfg.ACTIVO):
                resultado.append({"Usuario": correo, "Nombre en la hoja": destino, "Resultado": "Ya estaba al día"})
                continue
        personas.guardar_supervisor(destino, correo, perfil=perfil, activo=True)
        resultado.append({"Usuario": correo, "Nombre en la hoja": destino,
                          "Resultado": "Correo actualizado" if coinciden else "Agregado como supervisor nuevo"})
    try:
        personas.registrar("SINCRONIZAR_SUPERVISORES", f"{len(resultado)} usuario(s)",
                           "; ".join(f"{r['Usuario']}: {r['Resultado']}" for r in resultado)[:400])
    except Exception:
        pass
    return resultado
