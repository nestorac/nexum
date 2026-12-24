#!/usr/bin/env python3
"""
Rellena la hoja de personaje PDF de D&D 2024 a partir de un archivo Markdown.

Los campos del PDF tienen nombres auto-generados. Usa --listar-campos para verlos
y ajusta el diccionario MAPEO según tus necesidades.
"""

import re
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import BooleanObject, NameObject
except ImportError:
    print("Necesitas pypdf: pip install pypdf")
    sys.exit(1)

# Nombres reales de la plantilla hoja_personaje_dnd2024.pdf.
MAPEO = {
    "nombre": "text_1weyj",
    "trasfondo": "text_3urha",
    "clase": "text_4ukbt",
    "especie": "text_5dsdi",
    "subclase": "text_6mnxb",
    "nivel": "text_7dbfu",
    "px": "text_8fqim",
    "ca": "text_9qrjl",
    "pg_actuales": "text_10akuy",
    "pg_max": "text_12komw",
    "pg_temp": "text_13yp",
    "dg_gastados": "text_16dbal",
    "dg_max": "text_15tqgm",
    "competencia": "text_23pthx",
    "inteligencia": "text_24imzb",
    "inteligencia_mod": "text_25bfax",
    "iniciativa": "text_36firk",
    "velocidad": "text_37epxh",
    "percepcion_pasiva": "text_38rqpa",
    "tamano": "text_39blus",
    "fuerza": "text_26jkkf",
    "fuerza_mod": "text_27qbxl",
    "destreza": "text_28awod",
    "destreza_mod": "text_29mwcm",
    "constitucion": "text_31dott",
    "constitucion_mod": "text_30nien",
    "sabiduria": "text_32sjya",
    "sabiduria_mod": "text_33kngx",
    "carisma": "text_34avru",
    "carisma_mod": "text_35vpzz",
    "rasgos_clase": "textarea_105svaq",
    "atributos_especie": "textarea_107pasw",
    "dotes": "textarea_108cwup",
    "alineamiento": "text_139axaw",
    "historia": "textarea_144epju",
    "aspecto": "textarea_143pwzm",
    "idiomas": "textarea_145otkp",
    "equipo": "textarea_146iitz",
}

CAMPOS_MD = {
    "Nombre del personaje": "nombre",
    "Especie": "especie",
    "Clase": "clase",
    "Subclase": "subclase",
    "Nivel": "nivel",
    "Trasfondo": "trasfondo",
    "Alineamiento": "alineamiento",
    "PX": "px",
    "Puntos de experiencia": "px",
    "Bonificador por competencia": "competencia",
    "Clase de armadura": "ca",
    "Iniciativa": "iniciativa",
    "Velocidad": "velocidad",
    "Tamaño": "tamano",
    "Percepción pasiva": "percepcion_pasiva",
    "Puntos de golpe máximos": "pg_max",
    "Puntos de golpe actuales": "pg_actuales",
    "Puntos de golpe temporales": "pg_temp",
    "Dados de golpe": "dg_max",
    "Dados de golpe gastados": "dg_gastados",
}

SECCIONES_MD = {
    "Rasgos de clase": "rasgos_clase",
    "Atributos de especie": "atributos_especie",
    "Dotes": "dotes",
    "Historia y personalidad": "historia",
    "Aspecto": "aspecto",
    "Idiomas": "idiomas",
    "Equipo": "equipo",
}


def listar_campos(pdf_path):
    reader = PdfReader(pdf_path)
    fields = reader.get_fields() or {}
    print(f"Campos encontrados en {pdf_path}:\n")
    for name in sorted(fields.keys()):
        ft = fields[name].get("/FT", "?")
        print(f"  {name}  ({ft})")


def extraer_campo(texto, etiqueta):
    patron = rf"\*\*{re.escape(etiqueta)}:\*\*\s*(.+)"
    m = re.search(patron, texto, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def extraer_tabla_caracteristicas(texto):
    datos = {}
    lineas = re.findall(r"^\|\s*(\w+)\s*\|\s*(\d+)\s*\|\s*([+-]?\d+)\s*\|", texto, re.M)
    mapa = {
        "Fuerza": "fuerza",
        "Destreza": "destreza",
        "Constitución": "constitucion",
        "Inteligencia": "inteligencia",
        "Sabiduría": "sabiduria",
        "Carisma": "carisma",
    }
    for nombre, score, mod in lineas:
        if nombre in mapa:
            datos[mapa[nombre]] = score
            datos[mapa[nombre] + "_mod"] = mod
    return datos


def extraer_seccion(texto, titulo):
    patron = rf"^##\s*{re.escape(titulo)}\s*\n+(.*?)(?=^##\s|\Z)"
    m = re.search(patron, texto, re.M | re.S | re.IGNORECASE)
    if not m:
        return ""
    lineas = []
    for linea in m.group(1).splitlines():
        limpia = linea.strip()
        if not limpia:
            continue
        limpia = re.sub(r"^[-*]\s+", "", limpia)
        lineas.append(limpia)
    return "\n".join(lineas)


def extraer_parrafo_final(texto):
    bloques = re.split(r"\n\s*\n", texto.strip())
    if not bloques:
        return ""
    ultimo = bloques[-1].strip()
    if (
        ultimo.startswith("#")
        or ultimo.startswith("|")
        or ultimo.startswith("**")
        or ultimo.startswith("-")
    ):
        return ""
    return ultimo


def bonificador_competencia(nivel):
    try:
        n = int(str(nivel).strip())
    except ValueError:
        return ""
    return f"+{2 + max(n - 1, 0) // 4}"


def parsear_md(ruta_md):
    texto = Path(ruta_md).read_text(encoding="utf-8")
    datos = {}
    for etiqueta, clave in CAMPOS_MD.items():
        valor = extraer_campo(texto, etiqueta)
        if valor:
            datos[clave] = valor
    datos.update(extraer_tabla_caracteristicas(texto))
    for titulo, clave in SECCIONES_MD.items():
        valor = extraer_seccion(texto, titulo)
        if valor:
            datos[clave] = valor
    if "historia" not in datos:
        parrafo = extraer_parrafo_final(texto)
        if parrafo:
            datos["historia"] = parrafo
    if "pg_actuales" not in datos and datos.get("pg_max"):
        datos["pg_actuales"] = datos["pg_max"]
    if "competencia" not in datos and datos.get("nivel"):
        datos["competencia"] = bonificador_competencia(datos["nivel"])
    if "subclase" not in datos and datos.get("rasgos_clase"):
        for linea in datos["rasgos_clase"].splitlines():
            if re.search(r"escuela de magia|subclase", linea, re.IGNORECASE):
                datos["subclase"] = linea
                break
    return datos


def rellenar(pdf_entrada, pdf_salida, datos):
    reader = PdfReader(pdf_entrada)
    writer = PdfWriter()
    writer.append(reader)

    campos_pdf = reader.get_fields() or {}
    valores = {}
    for clave, valor in datos.items():
        if clave in MAPEO and valor:
            nombre_pdf = MAPEO[clave]
            if nombre_pdf not in campos_pdf:
                print(f"Aviso: el PDF no tiene el campo {nombre_pdf} ({clave})")
                continue
            valores[nombre_pdf] = valor

    if not valores:
        print("No se ha podido rellenar ningún campo. Revisa el Markdown y el MAPEO.")
        sys.exit(1)

    for page in writer.pages:
        writer.update_page_form_field_values(page, valores, auto_regenerate=True)

    if "/AcroForm" in writer._root_object:
        writer._root_object["/AcroForm"].update(
            {NameObject("/NeedAppearances"): BooleanObject(True)}
        )

    Path(pdf_salida).parent.mkdir(parents=True, exist_ok=True)
    with open(pdf_salida, "wb") as f:
        writer.write(f)
    print(f"PDF generado: {pdf_salida}")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--listar-campos":
        pdf = Path(__file__).parent / "hoja_personaje_dnd2024.pdf"
        if not pdf.exists():
            print(f"No encuentro la plantilla: {pdf}")
            sys.exit(1)
        listar_campos(pdf)
        sys.exit(0)

    if len(sys.argv) != 3:
        print("Uso: rellenar.py <ficha.md> <salida.pdf>")
        print("     rellenar.py --listar-campos")
        sys.exit(1)

    md_path = sys.argv[1]
    pdf_out = sys.argv[2]
    pdf_in = Path(__file__).parent / "hoja_personaje_dnd2024.pdf"

    if not pdf_in.exists():
        print(f"No encuentro la plantilla: {pdf_in}")
        sys.exit(1)

    datos = parsear_md(md_path)
    rellenar(str(pdf_in), pdf_out, datos)
