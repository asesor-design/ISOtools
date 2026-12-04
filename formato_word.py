"""
Versión en Word, con formato ejecutivo de STARTEC, de cualquier documento del sistema.

Toma el Markdown del repositorio (sgc.Doc) y arma un .docx con:
- encabezado con logo, título, código, versión, fecha y «Página X de Y» en cada página;
- bloque de control (elaboró, revisó, aprobó) según la matriz de aprobación;
- recuadro «En pocas palabras»;
- títulos, listas y tablas con los colores de la marca;
- pie de documento controlado.
Las matrices (MAT) salen en horizontal para que sus tablas quepan.
"""
from __future__ import annotations

import io
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

LOGO = Path(__file__).parent / "assets" / "logo_startec.png"
OSCURO = RGBColor(0x25, 0x29, 0x2D)
NARANJA = RGBColor(0xE8, 0x82, 0x0C)
AZUL = RGBColor(0x2F, 0x6D, 0xAA)
GRIS = RGBColor(0x5B, 0x64, 0x70)
FUENTE = "Calibri"

TIPOS = {"POL": "Política", "MAN": "Manual", "PRO": "Procedimiento", "INS": "Instructivo",
         "MAT": "Matriz", "FOR": "Formato", "REG": "Registro"}
#  Esquema de aprobación de STARTEC: Gestión y Control elabora; la Gerencia General revisa y aprueba.
ELABORA = "Gestión y Control"
REVISA = "Gerencia General"
APRUEBA = "Gerencia General"


# ---------------------------------------------------------------- utilidades XML
def _sombra(celda, color_hex: str) -> None:
    tcPr = celda._tc.get_or_add_tcPr()
    for viejo in tcPr.findall(qn("w:shd")):
        tcPr.remove(viejo)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)


def _bordes_tabla(tabla, color="B8C0C8", tam="4") -> None:
    tblPr = tabla._tbl.tblPr
    for viejo in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(viejo)
    b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), tam); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)
    # el orden de los hijos de tblPr lo fija el esquema: tblBorders va después de tblInd/jc/tblW
    ancla = None
    for nombre in ("w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook"):
        ancla = tblPr.find(qn(nombre))
        if ancla is not None:
            break
    if ancla is not None:
        ancla.addprevious(b)
    else:
        tblPr.append(b)


def _borde_inferior(parrafo, color="E8820C", tam="12") -> None:
    pPr = parrafo._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), tam); bottom.set(qn("w:space"), "1"); bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    # el esquema exige pBdr antes de shd, tabs, spacing, ind, jc...
    despues = {qn(x) for x in ("w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap",
               "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi",
               "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
               "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
               "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")}
    for hijo in pPr:
        if hijo.tag in despues:
            hijo.addprevious(pbdr)
            return
    pPr.append(pbdr)


def _campo(parrafo, instruccion: str, tam=8) -> None:
    """Campo de Word (PAGE, NUMPAGES) dentro de un párrafo."""
    run = parrafo.add_run()
    for tipo, texto in (("begin", None), (None, instruccion), ("end", None)):
        if tipo:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tipo); run._r.append(fc)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {texto} "; run._r.append(it)
    run.font.size = Pt(tam)


def _ancho_fijo(tabla, ancho_cm: float) -> None:
    """Diseño fijo con ancho total: Word y LibreOffice respetan los anchos de columna."""
    tblPr = tabla._tbl.tblPr
    tw = tblPr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW"); tblPr.append(tw)
    tw.set(qn("w:w"), str(int(ancho_cm * 567))); tw.set(qn("w:type"), "dxa")
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = OxmlElement("w:tblLayout")
        ancla = next((tblPr.find(qn(x)) for x in ("w:tblCellMar", "w:tblLook") if tblPr.find(qn(x)) is not None), None)
        if ancla is not None:
            ancla.addprevious(lay)
        else:
            tblPr.append(lay)
    lay.set(qn("w:type"), "fixed")


def _aprobado(d) -> str:
    """Fecha de aprobación solo si la versión vigente tiene su firma registrada."""
    try:
        return d.firma_fecha if d.estado_firma[1] == "Firmado" else ""
    except Exception:
        return ""


def _repetir_encabezado(fila) -> None:
    trPr = fila._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)


def _no_partir(fila) -> None:
    trPr = fila._tr.get_or_add_trPr()
    cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)


# ---------------------------------------------------------------- texto en línea
_INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


def _texto(parrafo, texto: str, tam=10.5, color=None, negrita=False) -> None:
    for trozo in _INLINE.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**") and trozo.endswith("**"):
            r = parrafo.add_run(trozo[2:-2]); r.bold = True
        elif trozo.startswith("`") and trozo.endswith("`"):
            r = parrafo.add_run(trozo[1:-1]); r.font.name = "Consolas"
        elif trozo.startswith("*") and trozo.endswith("*") and len(trozo) > 2:
            r = parrafo.add_run(trozo[1:-1]); r.italic = True
        else:
            r = parrafo.add_run(trozo)
        r.font.size = Pt(tam)
        if negrita:
            r.bold = True
        if color is not None:
            r.font.color.rgb = color


# ---------------------------------------------------------------- estructura
def _encabezado(seccion, d, ancho_cm: float) -> None:
    seccion.header_distance = Cm(0.8)
    h = seccion.header
    h.is_linked_to_previous = False
    p0 = h.paragraphs[0]
    t = h.add_table(rows=1, cols=3, width=Cm(ancho_cm))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    anchos = [4.6, ancho_cm - 4.6 - 5.0, 5.0]
    for i, w in enumerate(anchos):
        t.columns[i].width = Cm(w)
        t.rows[0].cells[i].width = Cm(w)
        t.rows[0].cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    c_logo, c_tit, c_dat = t.rows[0].cells
    pl = c_logo.paragraphs[0]; pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if LOGO.exists():
        pl.add_run().add_picture(str(LOGO), width=Cm(3.6))
    pt = c_tit.paragraphs[0]; pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _texto(pt, "SISTEMA DE GESTIÓN INTEGRADO · ISO 9001 · BASC", tam=7, color=NARANJA, negrita=True)
    pt2 = c_tit.add_paragraph(); pt2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _texto(pt2, d.titulo.upper(), tam=10, color=OSCURO, negrita=True)
    datos = [("Código", d.codigo), ("Versión", d.version), ("Aprobación", _aprobado(d) or "Pendiente")]
    primero = True
    for et, val in datos:
        p = c_dat.paragraphs[0] if primero else c_dat.add_paragraph()
        primero = False
        _texto(p, f"{et}: ", tam=8, color=GRIS); _texto(p, val, tam=8, color=OSCURO, negrita=True)
    pp = c_dat.add_paragraph()
    _texto(pp, "Página ", tam=8, color=GRIS); _campo(pp, "PAGE"); _texto(pp, " de ", tam=8, color=GRIS); _campo(pp, "NUMPAGES")
    for c in (c_logo, c_tit, c_dat):
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
    _bordes_tabla(t, color="25292D", tam="6")
    # línea naranja bajo el encabezado
    p0._p.getparent().remove(p0._p)
    linea = h.add_paragraph()
    linea.paragraph_format.space_after = Pt(0)
    _borde_inferior(linea)


def _pie(seccion) -> None:
    seccion.footer_distance = Cm(0.8)
    f = seccion.footer
    f.is_linked_to_previous = False
    p = f.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _texto(p, "STARTEC S.A. · Documento controlado en ISOtools. Toda copia impresa o descargada es copia no "
              "controlada; verifique la versión vigente antes de usarla.", tam=7, color=GRIS)


def _control(doc, d, ancho_cm: float) -> None:
    """Bloque elaboró / revisó / aprobó."""
    fecha = _aprobado(d)
    elabora = (fecha and getattr(d, "firma_elaboro", "")) or ELABORA
    revisa = (fecha and getattr(d, "firma_reviso", "")) or REVISA
    aprueba = (fecha and getattr(d, "firma_aprobo", "")) or APRUEBA
    t = doc.add_table(rows=4, cols=4)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    filas = [("", "Elaboró", "Revisó", "Aprobó"), ("Cargo", elabora, revisa, aprueba),
             ("Firma", "", "", ""), ("Fecha", fecha, fecha, fecha)]
    w = [2.6] + [(ancho_cm - 2.6) / 3] * 3
    for i, fila in enumerate(filas):
        for j, val in enumerate(fila):
            c = t.rows[i].cells[j]; c.width = Cm(w[j])
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            if i == 0 or j == 0:
                _texto(p, val, tam=8.5, color=RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else OSCURO, negrita=True)
                _sombra(c, "25292D" if i == 0 else "EEF1F4")
            else:
                _texto(p, val, tam=9)
        if i == 2:
            t.rows[i].height = Cm(1.1)
    for j, a in enumerate(w):
        t.columns[j].width = Cm(a)
    _ancho_fijo(t, ancho_cm)
    _bordes_tabla(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _resumen(doc, d, ancho_cm: float) -> None:
    if not d.resumen:
        return
    t = doc.add_table(rows=1, cols=1)
    c = t.rows[0].cells[0]; c.width = Cm(ancho_cm)
    _sombra(c, "FDF3E7")
    p = c.paragraphs[0]
    _texto(p, "EN POCAS PALABRAS", tam=7.5, color=NARANJA, negrita=True)
    p2 = c.add_paragraph()
    _texto(p2, d.resumen, tam=10)
    _bordes_tabla(t, color="E8820C", tam="6")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _tabla_md(doc, filas: list[list[str]], ancho_cm: float) -> None:
    head, cuerpo = filas[0], filas[2:]
    n = len(head)
    t = doc.add_table(rows=1 + len(cuerpo), cols=n)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    # ancho proporcional al texto más largo de cada columna (mín. 1,6 cm)
    largo = [max([len(head[j])] + [len(f[j]) if j < len(f) else 0 for f in cuerpo]) for j in range(n)]
    pesos = [min(max(x, 6), 60) for x in largo]
    total = sum(pesos)
    # mínimo: que la palabra más larga de la columna (por ejemplo, un código) no se parta
    def palabra_mas_larga(j):
        textos = [head[j]] + [f[j] for f in cuerpo if j < len(f)]
        return max((len(w) for t_ in textos for w in re.sub(r"[*`]", "", t_).split()), default=4)
    minimos = [min(4.6, max(1.4, palabra_mas_larga(j) * 0.19 + 0.35)) for j in range(n)]
    anchos = [max(minimos[j], ancho_cm * p / total) for j, p in enumerate(pesos)]
    # si los mínimos desbordan, se reduce solo lo que está por encima de su mínimo
    exceso = sum(anchos) - ancho_cm
    if sum(minimos) >= ancho_cm:          # demasiadas columnas: se reparte en proporción a los mínimos
        anchos = [m * ancho_cm / sum(minimos) for m in minimos]
    elif exceso > 0:
        holgura = [a - m for a, m in zip(anchos, minimos)]
        th = sum(holgura) or 1
        anchos = [a - exceso * h / th for a, h in zip(anchos, holgura)]
    anchos = [max(0.8, a) for a in anchos]
    anchos = [a * ancho_cm / sum(anchos) for a in anchos]
    tam = 8.5 if n >= 6 else 9
    for j, a in enumerate(anchos):
        t.columns[j].width = Cm(a)
    _ancho_fijo(t, ancho_cm)
    sin_encabezado = not any(h.strip() for h in head)   # tablas de firmas: «| | |»
    if sin_encabezado and n >= 2:   # la columna para firmar es la ancha
        anchos = [ancho_cm * 0.38] + [ancho_cm * 0.62 / (n - 1)] * (n - 1)
        for j, a in enumerate(anchos):
            t.columns[j].width = Cm(a)
    for j, val in enumerate(head):
        c = t.rows[0].cells[j]; c.width = Cm(anchos[j])
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
        if sin_encabezado:
            continue
        _sombra(c, "25292D")
        _texto(p, val, tam=tam, color=RGBColor(0xFF, 0xFF, 0xFF), negrita=True)
    if sin_encabezado:
        t._tbl.remove(t.rows[0]._tr)
    else:
        _repetir_encabezado(t.rows[0])
    base = 0 if sin_encabezado else 1
    for i, f in enumerate(cuerpo, 1):
        i = i - 1 + base
        _no_partir(t.rows[i])
        for j in range(n):
            c = t.rows[i].cells[j]; c.width = Cm(anchos[j])
            if (i + (1 - base)) % 2 == 0:
                _sombra(c, "F5F7F9")
            if sin_encabezado and j == 0:
                _sombra(c, "EEF1F4")
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            _texto(p, f[j] if j < len(f) else "", tam=tam)
        if not any(x.strip() for x in f) or (sin_encabezado and not "".join(f[1:]).strip()):
            t.rows[i].height = Cm(0.9)
    _bordes_tabla(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _cuerpo(doc, d, ancho_cm: float) -> None:
    lineas = d.body.splitlines()
    i = 0
    num = 0
    while i < len(lineas):
        ln = lineas[i].rstrip()
        if not ln.strip():
            num = 0 if not (i + 1 < len(lineas) and re.match(r"\s*\d+\.\s", lineas[i + 1])) else num
            i += 1
            continue
        if ln.startswith("|"):
            bloque = []
            while i < len(lineas) and lineas[i].startswith("|"):
                bloque.append([c.strip() for c in lineas[i].strip().strip("|").split("|")])
                i += 1
            if len(bloque) >= 2:
                _tabla_md(doc, bloque, ancho_cm)
            continue
        if ln.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            _texto(p, ln[3:].strip(), tam=13, color=OSCURO, negrita=True)
            _borde_inferior(p, color="E8820C", tam="8")
        elif ln.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            _texto(p, ln[4:].strip(), tam=11, color=AZUL, negrita=True)
        elif ln.startswith(">"):
            t = doc.add_table(rows=1, cols=1)
            c = t.rows[0].cells[0]; c.width = Cm(ancho_cm)
            _sombra(c, "EEF3F8")
            texto = ln.lstrip("> ").strip()
            while i + 1 < len(lineas) and lineas[i + 1].startswith(">"):
                i += 1; texto += " " + lineas[i].lstrip("> ").strip()
            _texto(c.paragraphs[0], texto, tam=9.5)
            _bordes_tabla(t, color="2F6DAA", tam="6")
            doc.add_paragraph().paragraph_format.space_after = Pt(0)
        elif re.match(r"\s*[-*] ", ln):
            nivel = (len(ln) - len(ln.lstrip())) // 2
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6 + 0.6 * nivel); p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_after = Pt(2)
            _texto(p, "•  ", tam=10.5, color=NARANJA, negrita=True)
            _texto(p, re.sub(r"^\s*[-*] ", "", ln))
        elif re.match(r"\s*\d+\.\s", ln):
            m = re.match(r"\s*(\d+)\.\s+(.*)", ln)
            nivel = (len(ln) - len(ln.lstrip())) // 3
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7 + 0.6 * nivel); p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(2)
            _texto(p, f"{m.group(1)}.  ", tam=10.5, color=AZUL, negrita=True)
            _texto(p, m.group(2))
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(5)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _texto(p, ln.strip())
        i += 1


def documento_docx(d) -> bytes:
    """Devuelve el .docx con formato ejecutivo STARTEC del documento `d` (sgc.Doc)."""
    doc = Document()
    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None and zoom.get(qn("w:percent")) is None:
        zoom.set(qn("w:percent"), "100")
    estilo = doc.styles["Normal"]
    estilo.font.name = FUENTE; estilo.font.size = Pt(10.5); estilo.font.color.rgb = OSCURO
    estilo.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
    estilo.paragraph_format.space_after = Pt(4)

    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    horizontal = d.tipo == "MAT"
    if horizontal:
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    s.left_margin = s.right_margin = Cm(1.8)
    s.top_margin = Cm(3.6); s.bottom_margin = Cm(1.8)
    ancho = (29.7 if horizontal else 21.0) - 3.6

    _encabezado(s, d, ancho)
    _pie(s)

    # título del documento
    p = doc.paragraphs[0] if doc.paragraphs else doc.add_paragraph()
    _texto(p, f"{TIPOS.get(d.tipo, d.tipo).upper()} · {d.codigo}", tam=8, color=NARANJA, negrita=True)
    p.paragraph_format.space_after = Pt(0)
    pt = doc.add_paragraph()
    _texto(pt, d.titulo, tam=18, color=OSCURO, negrita=True)
    pt.paragraph_format.space_after = Pt(2)
    meta = doc.add_paragraph()
    _texto(meta, f"Dueño: {d.dueno or '—'}   ·   Revisión: {d.revision or '—'}", tam=8.5, color=GRIS)
    meta.paragraph_format.space_after = Pt(8)

    _control(doc, d, ancho)
    _resumen(doc, d, ancho)
    _cuerpo(doc, d, ancho)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
