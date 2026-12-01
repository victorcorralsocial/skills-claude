#!/usr/bin/env python3
"""Consulta pública del Catastro (España) por dirección. Sin claves y sin datos personales.

Devuelve, para un portal, el año de construcción, el código postal y los inmuebles
(uso, superficie construida en m², planta y puerta). Usa el servicio oficial
OVCCallejero de la Sede Electrónica del Catastro (consulta de datos no protegidos).

Uso:
  python3 catastro.py --provincia VALENCIA --municipio VALENCIA --calle "ARQUITECTO RODRIGUEZ" --numero 52 [--planta 09] [--sigla CL] [--m2 78]
  python3 catastro.py --rc 6452501YJ2765A0066OM

Con --m2 (los m² construidos del anuncio) compara con cada vivienda de la planta. Los m² del Catastro
incluyen la parte de zonas comunes, así que suelen salir algo por encima de los del anuncio: una vivienda
"encaja" si mide entre un 5 % menos y un 20 % más que el anuncio.

Salida: JSON por pantalla. No funciona en el País Vasco ni en Navarra (tienen catastro propio).
"""
import argparse
import json
import sys
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://ovc.catastro.meh.es/ovcservweb/OVCSWLocalizacionRC/OVCCallejero.asmx/"
NS = {"c": "http://www.catastro.meh.es/"}


def limpio(texto):
    """Mayúsculas y sin tildes, como las guarda el Catastro."""
    t = unicodedata.normalize("NFD", texto or "")
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return t.upper().strip()


def pedir(metodo, **params):
    url = BASE + metodo + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "valorar-piso/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return ET.fromstring(r.read())


def errores(raiz):
    return [e.findtext("c:des", default="", namespaces=NS) for e in raiz.findall(".//c:lerr/c:err", NS)]


def buscar_calle(provincia, municipio, calle):
    """Devuelve [(sigla, nombre)] de las calles del callejero del Catastro que encajan."""
    raiz = pedir("ConsultaVia", Provincia=provincia, Municipio=municipio, TipoVia="", NombreVia=calle)
    return [(c.findtext("c:dir/c:tv", default="", namespaces=NS), c.findtext("c:dir/c:nv", default="", namespaces=NS))
            for c in raiz.findall(".//c:callejero/c:calle", NS)]


def rc_de(nodo):
    rc = nodo.find("c:rc", NS)
    if rc is None:
        return ""
    return "".join(rc.findtext(f"c:{k}", default="", namespaces=NS) for k in ("pc1", "pc2", "car", "cc1", "cc2"))


def detalle(rc):
    raiz = pedir("Consulta_DNPRC", Provincia="", Municipio="", RC=rc)
    bi = raiz.find(".//c:bico/c:bi", NS)
    if bi is None:
        return {"rc": rc, "error": "; ".join(errores(raiz)) or "sin datos"}
    lo = bi.find(".//c:loint", NS)
    return {
        "rc": rc,
        "direccion": bi.findtext("c:ldt", default="", namespaces=NS),
        "uso": bi.findtext("c:debi/c:luso", default="", namespaces=NS),
        "m2_construidos": int(bi.findtext("c:debi/c:sfc", default="0", namespaces=NS) or 0),
        "anio_construccion": bi.findtext("c:debi/c:ant", default="", namespaces=NS),
        "planta": lo.findtext("c:pt", default="", namespaces=NS) if lo is not None else "",
        "puerta": lo.findtext("c:pu", default="", namespaces=NS) if lo is not None else "",
        "cp": bi.findtext(".//c:dp", default="", namespaces=NS),
    }


def comparar_m2(m2_anuncio, viviendas):
    """Compara los m² del anuncio con los del Catastro (que incluyen zonas comunes)."""
    encajan = []
    for v in viviendas:
        m2 = v.get("m2_construidos") or 0
        if not m2:
            continue
        dif = round((m2 - m2_anuncio) / m2_anuncio * 100, 1)
        if -5 <= dif <= 20:
            encajan.append({"puerta": v.get("puerta", ""), "m2_catastro": m2, "diferencia_pct": dif})
    encajan.sort(key=lambda e: abs(e["diferencia_pct"]))
    if encajan:
        lectura = (f"Cuadra: el anuncio dice {m2_anuncio} m² y en esa planta hay vivienda(s) de "
                   + ", ".join(f"{e['m2_catastro']} m²" for e in encajan)
                   + " en el Catastro (que suma la parte de zonas comunes). Para saber cuál es, la referencia catastral.")
    else:
        lectura = (f"No cuadra: el anuncio dice {m2_anuncio} m² y ninguna vivienda de esa planta encaja en el Catastro "
                   f"({', '.join(str(v.get('m2_construidos')) for v in viviendas)} m²). Pide la referencia catastral o la nota simple.")
    return {"m2_anuncio": m2_anuncio, "encajan": encajan, "cuadra": bool(encajan), "lectura": lectura}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provincia")
    ap.add_argument("--municipio")
    ap.add_argument("--calle", help="nombre de la calle sin el tipo (sin 'Calle de')")
    ap.add_argument("--numero")
    ap.add_argument("--sigla", default="", help="CL, AV, PZ… (opcional)")
    ap.add_argument("--planta", default="", help="p. ej. 09, 03, BJ (opcional)")
    ap.add_argument("--rc", help="referencia catastral de 20 caracteres")
    ap.add_argument("--max", type=int, default=12, help="máximo de inmuebles a detallar")
    ap.add_argument("--m2", type=float, help="m² construidos que dice el anuncio, para compararlos")
    a = ap.parse_args()

    try:
        if a.rc:
            print(json.dumps({"inmuebles": [detalle(a.rc)]}, ensure_ascii=False, indent=2))
            return
        if not (a.provincia and a.municipio and a.calle and a.numero):
            ap.error("hace falta --rc o bien --provincia, --municipio, --calle y --numero")
        prov, mun, calle, sigla = limpio(a.provincia), limpio(a.municipio), limpio(a.calle), limpio(a.sigla)
        if not sigla:
            calles = buscar_calle(prov, mun, calle)
            exactas = [c for c in calles if c[1] == calle]
            if len(exactas) == 1 or len(calles) == 1:
                sigla, calle = (exactas or calles)[0]
            else:
                print(json.dumps({"error": "Calle ambigua o no encontrada en el Catastro. Prueba con otro nombre "
                                  "(en castellano, sin 'Calle de') o pasa --sigla.",
                                  "candidatas": [f"{t} {n}" for t, n in calles[:20]]}, ensure_ascii=False, indent=2))
                sys.exit(1)
        raiz = pedir("Consulta_DNPLOC", Provincia=prov, Municipio=mun,
                     Sigla=sigla, Calle=calle, Numero=a.numero,
                     Bloque="", Escalera="", Planta=limpio(a.planta), Puerta="")
        err = errores(raiz)
        if err:
            print(json.dumps({"error": err}, ensure_ascii=False, indent=2))
            sys.exit(1)
        total = raiz.findtext("c:control/c:cudnp", default="0", namespaces=NS)
        rcs = [rc_de(n) for n in raiz.findall(".//c:rcdnp", NS)]
        # Si solo hay un inmueble, el servicio devuelve directamente el detalle (bico)
        if not rcs and raiz.find(".//c:bico", NS) is not None:
            rcs = [rc_de(raiz.find(".//c:bico/c:bi/c:idbi", NS))]
        inmuebles = [detalle(rc) for rc in rcs[: a.max]]
        anios = sorted({i.get("anio_construccion") for i in inmuebles if i.get("anio_construccion")})
        viviendas = [i for i in inmuebles if i.get("uso", "").lower().startswith("residencial")]
        salida = {
            "fuente": "Sede Electrónica del Catastro (consulta pública de datos no protegidos)",
            "inmuebles_en_el_portal_o_planta": int(total),
            "anio_construccion": anios,
            "cp": inmuebles[0]["cp"] if inmuebles else "",
            "viviendas_m2": [i["m2_construidos"] for i in viviendas],
        }
        if a.m2:
            salida["comparacion_m2"] = comparar_m2(int(a.m2) if a.m2.is_integer() else a.m2, viviendas)
        salida["inmuebles"] = inmuebles
        print(json.dumps(salida, ensure_ascii=False, indent=2))
    except Exception as e:  # sin conexión, servicio caído…
        print(json.dumps({"error": f"No se pudo consultar el Catastro: {e}"}, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
