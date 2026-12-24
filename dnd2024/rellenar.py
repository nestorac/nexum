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

# Ajusta este mapeo una vez que hayas listado los campos reales del PDF.
MAPEO = {
    "nombre": "text_1",
    "especie": "text_2",
    "clase": "text_3",
    "nivel": "text_4",
    "trasfondo": "text_5",
    "fuerza": "text_10",
    "destreza": "text_11",
    "constitucion": "text_12",
    "inteligencia": "text_13",
    "sabiduria": "text_14",
    "carisma": "text_15",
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

def parsear_md(ruta_md):
    texto = Path(ruta_md).read_text(encoding="utf-8")
    datos = {}
    datos["nombre"] = extraer_campo(texto, "Nombre del personaje")
    datos["especie"] = extraer_campo(texto, "Especie")
    datos["clase"] = extraer_campo(texto, "Clase")
    datos["nivel"] = extraer_campo(texto, "Nivel")
    datos["trasfondo"] = extraer_campo(texto, "Trasfondo")
    datos.update(extraer_tabla_caracteristicas(texto))
    return datos

def rellenar(pdf_entrada, pdf_salida, datos):
    reader = PdfReader(pdf_entrada)
    writer = PdfWriter()
    writer.append(reader)

    valores = {}
    for clave, valor in datos.items():
        if clave in MAPEO and valor:
            valores[MAPEO[clave]] = valor

    for page in writer.pages:
        writer.update_page_form_field_values(page, valores)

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
