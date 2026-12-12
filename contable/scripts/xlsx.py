"""Escritor mínimo de .xlsx solo con la librería estándar de Python (sin openpyxl).

Hojas con celdas de texto, número o fecha, estilos (letra, relleno, borde, formato de número, alineación),
anchos de columna, filas inmovilizadas, filtros y celdas combinadas. Lo justo para un libro de gastos legible
en Excel, Numbers, LibreOffice y Google Sheets.
"""
import datetime as _dt
import zipfile
from xml.sax.saxutils import escape as _esc


def _col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def ref(fila, col):
    return f"{_col(col)}{fila}"


class Estilos:
    def __init__(self):
        self.fuentes = ['<font><sz val="11"/><name val="Calibri"/><family val="2"/></font>']
        self.rellenos = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>']
        self.bordes = ['<border><left/><right/><top/><bottom/><diagonal/></border>']
        self.formatos = {}  # código -> id
        self.xfs = ['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>']
        self._cache = {}

    def _idx(self, lista, xml):
        if xml not in lista:
            lista.append(xml)
        return lista.index(xml)

    def estilo(self, negrita=False, tam=11, color=None, fondo=None, borde=False, formato=None, h=None, v="center", ajustar=False, cursiva=False):
        clave = (negrita, tam, color, fondo, borde, formato, h, v, ajustar, cursiva)
        if clave in self._cache:
            return self._cache[clave]
        f = "<font>" + ("<b/>" if negrita else "") + ("<i/>" if cursiva else "") + f'<sz val="{tam}"/>' + (f'<color rgb="FF{color}"/>' if color else "") + '<name val="Calibri"/><family val="2"/></font>'
        fi = self._idx(self.fuentes, f)
        if fondo:
            ri = self._idx(self.rellenos, f'<fill><patternFill patternType="solid"><fgColor rgb="FF{fondo}"/><bgColor indexed="64"/></patternFill></fill>')
        else:
            ri = 0
        if borde:
            b = '<border><left style="thin"><color rgb="FFD9D9D9"/></left><right style="thin"><color rgb="FFD9D9D9"/></right><top style="thin"><color rgb="FFD9D9D9"/></top><bottom style="thin"><color rgb="FFD9D9D9"/></bottom><diagonal/></border>'
            bi = self._idx(self.bordes, b)
        else:
            bi = 0
        nf = 0
        if formato:
            if formato not in self.formatos:
                self.formatos[formato] = 164 + len(self.formatos)
            nf = self.formatos[formato]
        al = ""
        if h or v or ajustar:
            al = "<alignment" + (f' horizontal="{h}"' if h else "") + (f' vertical="{v}"' if v else "") + (' wrapText="1"' if ajustar else "") + "/>"
        x = f'<xf numFmtId="{nf}" fontId="{fi}" fillId="{ri}" borderId="{bi}" xfId="0"' + (' applyNumberFormat="1"' if nf else "") + (' applyFont="1"' if fi else "") + (' applyFill="1"' if ri else "") + (' applyBorder="1"' if bi else "") + (' applyAlignment="1">' + al + "</xf>" if al else "/>")
        self.xfs.append(x)
        self._cache[clave] = len(self.xfs) - 1
        return self._cache[clave]

    def xml(self):
        nf = "".join(f'<numFmt numFmtId="{i}" formatCode="{_esc(c, {chr(34): "&quot;"})}"/>' for c, i in self.formatos.items())
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                + (f'<numFmts count="{len(self.formatos)}">{nf}</numFmts>' if self.formatos else "")
                + f'<fonts count="{len(self.fuentes)}">{"".join(self.fuentes)}</fonts>'
                + f'<fills count="{len(self.rellenos)}">{"".join(self.rellenos)}</fills>'
                + f'<borders count="{len(self.bordes)}">{"".join(self.bordes)}</borders>'
                + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                + f'<cellXfs count="{len(self.xfs)}">{"".join(self.xfs)}</cellXfs>'
                + '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
                + "</styleSheet>")


class Hoja:
    def __init__(self, nombre):
        self.nombre = nombre[:31]
        self.celdas = {}  # (fila, col) -> (valor, estilo)
        self.anchos = {}
        self.altos = {}
        self.combinadas = []
        self.inmovil = None  # (fila, col) de la primera celda que se mueve
        self.filtro = None
        self.color_pestana = None

    def pon(self, fila, col, valor, estilo=0):
        self.celdas[(fila, col)] = (valor, estilo)

    def fila(self, fila, valores, estilo=0, desde=1):
        for i, v in enumerate(valores):
            e = estilo[i] if isinstance(estilo, (list, tuple)) else estilo
            self.pon(fila, desde + i, v, e)

    def combina(self, f1, c1, f2, c2):
        self.combinadas.append(f"{ref(f1, c1)}:{ref(f2, c2)}")

    def xml(self):
        filas = {}
        for (f, c), v in self.celdas.items():
            filas.setdefault(f, {})[c] = v
        maxf = max(filas) if filas else 1
        maxc = max((c for f in filas.values() for c in f), default=1)
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">']
        out.append("<sheetPr>" + (f'<tabColor rgb="FF{self.color_pestana}"/>' if self.color_pestana else "") + "</sheetPr>")
        out.append(f'<dimension ref="A1:{ref(maxf, maxc)}"/>')
        out.append('<sheetViews><sheetView workbookViewId="0" zoomScale="110">')
        if self.inmovil:
            fr, fc = self.inmovil
            attrs = (f' xSplit="{fc - 1}"' if fc > 1 else "") + (f' ySplit="{fr - 1}"' if fr > 1 else "")
            panel = "bottomRight" if fr > 1 and fc > 1 else ("bottomLeft" if fr > 1 else "topRight")
            out.append(f'<pane{attrs} topLeftCell="{ref(fr, fc)}" activePane="{panel}" state="frozen"/><selection pane="{panel}"/>')
        out.append("</sheetView></sheetViews>")
        out.append('<sheetFormatPr defaultRowHeight="15"/>')
        if self.anchos:
            out.append("<cols>" + "".join(f'<col min="{c}" max="{c}" width="{w}" customWidth="1"/>' for c, w in sorted(self.anchos.items())) + "</cols>")
        out.append("<sheetData>")
        for f in sorted(filas):
            alto = self.altos.get(f)
            out.append(f'<row r="{f}"' + (f' ht="{alto}" customHeight="1"' if alto else "") + ">")
            for c in sorted(filas[f]):
                v, e = filas[f][c]
                r = ref(f, c)
                if v is None or v == "":
                    out.append(f'<c r="{r}" s="{e}"/>')
                elif isinstance(v, bool):
                    out.append(f'<c r="{r}" s="{e}" t="inlineStr"><is><t>{"Sí" if v else "No"}</t></is></c>')
                elif isinstance(v, (int, float)):
                    out.append(f'<c r="{r}" s="{e}"><v>{repr(round(float(v), 6))}</v></c>')
                elif isinstance(v, _dt.date):
                    n = (v - _dt.date(1899, 12, 30)).days
                    out.append(f'<c r="{r}" s="{e}"><v>{n}</v></c>')
                elif isinstance(v, str) and v.startswith("="):
                    out.append(f'<c r="{r}" s="{e}"><f>{_esc(v[1:])}</f></c>')
                else:
                    out.append(f'<c r="{r}" s="{e}" t="inlineStr"><is><t xml:space="preserve">{_esc(str(v))}</t></is></c>')
            out.append("</row>")
        out.append("</sheetData>")
        if self.filtro:
            out.append(f'<autoFilter ref="{self.filtro}"/>')
        if self.combinadas:
            out.append(f'<mergeCells count="{len(self.combinadas)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in self.combinadas) + "</mergeCells>")
        out.append('<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>')
        out.append('<pageSetup orientation="landscape" fitToWidth="1" fitToHeight="0"/>')
        out.append("</worksheet>")
        return "".join(out)


class Libro:
    def __init__(self):
        self.hojas = []
        self.estilos = Estilos()

    def hoja(self, nombre):
        h = Hoja(nombre)
        self.hojas.append(h)
        return h

    def guarda(self, ruta):
        n = len(self.hojas)
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                       + "".join(f'<Override PartName="/xl/worksheets/sheet{i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(n))
                       + '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>')
            z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>')
            ahora = _dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            z.writestr("docProps/core.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Gastos del mes</dc:title><dc:creator>contable (skill de Claude)</dc:creator><dcterms:created xsi:type="dcterms:W3CDTF">{ahora}</dcterms:created></cp:coreProperties>')
            z.writestr("docProps/app.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Excel</Application></Properties>')
            z.writestr("xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><bookViews><workbookView activeTab="0"/></bookViews><sheets>'
                       + "".join(f'<sheet name="{_esc(h.nombre)}" sheetId="{i + 1}" r:id="rId{i + 1}"/>' for i, h in enumerate(self.hojas))
                       + "</sheets>"
                       + _nombres(self.hojas)
                       + "</workbook>")
            z.writestr("xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       + "".join(f'<Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i + 1}.xml"/>' for i in range(n))
                       + f'<Relationship Id="rId{n + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
            z.writestr("xl/styles.xml", self.estilos.xml())
            for i, h in enumerate(self.hojas):
                z.writestr(f"xl/worksheets/sheet{i + 1}.xml", h.xml())


def _abs(rango):
    import re
    return re.sub(r"([A-Z]+)(\d+)", r"$\1$\2", rango)


def _nombres(hojas):
    d = "".join(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">\'{_esc(h.nombre)}\'!{_abs(h.filtro)}</definedName>' for i, h in enumerate(hojas) if h.filtro)
    return f"<definedNames>{d}</definedNames>" if d else ""
