#!/usr/bin/env python3
"""
Rellena la hoja de personaje PDF de D&D 2024 a partir de un archivo Markdown.

Los campos del PDF tienen nombres auto-generados. Usa --listar-campos para verlos
y ajusta el diccionario MAPEO según tus necesidades.
"""

import re
import sys
import unicodedata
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
    "salvacion_fuerza": "text_84ojgh",
    "salvacion_destreza": "text_86fuxw",
    "salvacion_constitucion": "text_90ekng",
    "salvacion_inteligencia": "text_78mpyx",
    "salvacion_sabiduria": "text_91anwl",
    "salvacion_carisma": "text_97wakv",
    "atletismo": "text_85zgjd",
    "acrobacias": "text_87hsjd",
    "juego_de_manos": "text_88jopa",
    "sigilo": "text_89iuey",
    "conocimiento_arcano": "text_79atqo",
    "historia": "text_80zdys",
    "investigacion": "text_81ojxd",
    "naturaleza": "text_82eypu",
    "religion": "text_83rcnd",
    "medicina": "text_92gbem",
    "percepcion": "text_93riiz",
    "perspicacia": "text_94blys",
    "supervivencia": "text_95cznl",
    "trato_con_animales": "text_96jviq",
    "engano": "text_98dtgs",
    "interpretacion": "text_99tzuz",
    "intimidacion": "text_100sjpc",
    "persuasion": "text_101mdca",
    "armas": "textarea_103aftu",
    "herramientas": "textarea_104kjc",
    "rasgos_clase": "textarea_105svaq",
    "rasgos_clase_2": "textarea_106ops",
    "atributos_especie": "textarea_107pasw",
    "dotes": "textarea_108cwup",
    "aptitud_magica": "text_1flvu",
    "mod_aptitud_magica": "text_2rgrr",
    "cd_conjuros": "text_3natu",
    "ataque_conjuros": "text_4qmkr",
    "alineamiento": "text_139axaw",
    "historia_personalidad": "textarea_144epju",
    "aspecto": "textarea_143pwzm",
    "idiomas": "textarea_145otkp",
    "equipo": "textarea_146iitz",
    "sintonizacion_1": "text_140inuv",
    "sintonizacion_2": "text_141foyp",
    "sintonizacion_3": "text_142wuva",
    "pc": "text_134pfgd",
    "pp": "text_135uiaj",
    "pe": "text_136upbh",
    "po": "text_137zvqn",
    "ppt": "text_138inws",
    "espacios_1": "text_5kpmj",
    "espacios_1_gastados": "text_6lgt",
    "espacios_3": "text_7pee",
    "espacios_4": "text_8xodp",
    "espacios_5": "text_9iwga",
    "espacios_6": "text_10weat",
    "espacios_7": "text_11yqio",
    "espacios_8": "text_12emou",
    "espacios_9": "text_13sfs",
}

ATAQUES = [
    ("text_109nooe", "text_115cpox", "text_121rmed", "textarea_128twga"),
    ("text_110xhvc", "text_116dhmz", "text_122njec", "textarea_130hqpa"),
    ("text_111dkfr", "text_117ghxd", "text_123feoc", "textarea_131jgsb"),
    ("text_112qkui", "text_118uxqv", "text_124okmn", "textarea_132fuuk"),
    ("text_113sk", "text_119vrad", "text_125phui", "textarea_133vsvp"),
    ("text_114ienr", "text_120sgbw", "text_126wkmo", "textarea_134iiik"),
]

CONJUROS = [
    ("text_14nezt", "text_44giaa", "text_74hyun", "text_104jxlv", "textarea_147dngd"),
    ("text_15vcik", "text_45hafl", "text_75tmwm", "text_105hdcb", "textarea_148jqbt"),
    ("text_16jfqu", "text_46jswg", "text_76gjme", "text_106odbo", "textarea_149zxob"),
    ("text_17uomz", "text_47asyq", "text_77fkcy", "text_107yegr", "textarea_150uatq"),
    ("text_18vetu", "text_48sohq", "text_78rguc", "text_108ynwn", "textarea_151fvls"),
    ("text_19uwul", "text_49wmzs", "text_79reyb", "text_109paqb", "textarea_152nlkv"),
    ("text_20xuco", "text_50ymbp", "text_80mnwy", "text_110vwir", "textarea_153vbqk"),
    ("text_21jqqs", "text_51vpxz", "text_81aoyq", "text_111havc", "textarea_154wyme"),
    ("text_22typw", "text_52vrmb", "text_82xjge", "text_112qjzw", "textarea_155ouzd"),
    ("text_23ifdb", "text_53tyzb", "text_83yioi", "text_113dycl", "textarea_156pl"),
    ("text_24cvxg", "text_54gdwl", "text_84udyg", "text_114wrzf", "textarea_157psbb"),
    ("text_25axud", "text_55tyhl", "text_85fmxy", "text_115eliq", "textarea_158dpbi"),
    ("text_26uvrx", "text_56dyov", "text_86wvqg", "text_116gszg", "textarea_159fxjb"),
    ("text_27zkui", "text_57az", "text_87qlfe", "text_117naa", "textarea_160acpp"),
    ("text_28fqcc", "text_58lhlw", "text_88bqtz", "text_118iyuj", "textarea_161knld"),
    ("text_29ynli", "text_59zkun", "text_89zgki", "text_119sylm", "textarea_162egii"),
    ("text_30lggh", "text_60frax", "text_90bcru", "text_120kylu", "textarea_163mejc"),
    ("text_31vftj", "text_61ifwk", "text_91ueqo", "text_121xftl", "textarea_164tukw"),
    ("text_32iajp", "text_62cjb", "text_92qtjt", "text_122rcuw", "textarea_165msvb"),
    ("text_33oqjh", "text_63mpht", "text_93mfua", "text_123jccr", "textarea_166qtan"),
    ("text_34", "text_64khyb", "text_94nkct", "text_124kjej", "textarea_167emfw"),
    ("text_35glgy", "text_65aghz", "text_95eeee", "text_125vgqw", "textarea_168rezw"),
    ("text_36ptrr", "text_66gxsc", "text_96blgv", "text_126mzog", "textarea_169tapy"),
    ("text_37njmt", "text_67zjbl", "text_97eylx", "text_127nfyy", "textarea_170gimo"),
    ("text_38okci", "text_68hlsp", "text_98raca", "text_128gslh", "textarea_171dcrs"),
    ("text_39knfj", "text_69mojf", "text_99awwt", "text_129lsar", "textarea_172xygk"),
    ("text_40mnvz", "text_70ewps", "text_100saof", "text_130tloi", "textarea_173kfmd"),
    ("text_41jlif", "text_71uycl", "text_101pszc", "text_131vved", "textarea_174svfq"),
    ("text_42npuu", "text_72sqwm", "text_102yowc", "text_132bwrj", "textarea_175gwty"),
    ("text_43zlf", "text_73gfpt", "text_103rtud", "text_133rwaf", "textarea_176rasf"),
]

CHECKBOXES = {
    "salvacion_inteligencia": "checkbox_135neti",
    "conocimiento_arcano": "checkbox_136ylob",
    "historia": "checkbox_137nexy",
    "investigacion": "checkbox_138kgxt",
    "naturaleza": "checkbox_139sftp",
    "religion": "checkbox_140qeac",
    "salvacion_fuerza": "checkbox_141nwuh",
    "atletismo": "checkbox_142tvzy",
    "salvacion_destreza": "checkbox_143xquq",
    "acrobacias": "checkbox_144udpp",
    "juego_de_manos": "checkbox_145cbvb",
    "sigilo": "checkbox_146jfgd",
    "salvacion_constitucion": "checkbox_147opdy",
    "inspiracion_heroica": "checkbox_148ljtb",
    "salvacion_sabiduria": "checkbox_149oans",
    "medicina": "checkbox_150txxa",
    "percepcion": "checkbox_151vxmq",
    "perspicacia": "checkbox_152swym",
    "supervivencia": "checkbox_153hzti",
    "trato_con_animales": "checkbox_154dulu",
    "salvacion_carisma": "checkbox_155jttn",
    "engano": "checkbox_156zocz",
    "interpretacion": "checkbox_157muqf",
    "intimidacion": "checkbox_158cszu",
    "persuasion": "checkbox_159qmfs",
    "armadura_ligera": "checkbox_161hkoo",
    "armadura_media": "checkbox_162myce",
    "armadura_pesada": "checkbox_163lcjx",
    "armadura_escudo": "checkbox_164ofpm",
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
    "Tamaño": "tamano",
    "Bonificador por competencia": "competencia",
    "Clase de armadura": "ca",
    "Escudo": "escudo_texto",
    "Inspiración heroica": "inspiracion_heroica",
    "Iniciativa": "iniciativa",
    "Velocidad": "velocidad",
    "Percepción pasiva": "percepcion_pasiva",
    "Puntos de golpe máximos": "pg_max",
    "Puntos de golpe actuales": "pg_actuales",
    "Puntos de golpe temporales": "pg_temp",
    "Dados de golpe": "dg_max",
    "Dados de golpe gastados": "dg_gastados",
    "Tiradas de salvación": "salvaciones_txt",
    "Habilidades": "habilidades_txt",
    "Pericia": "pericia_txt",
    "Armaduras": "armaduras_txt",
    "Armas": "armas",
    "Herramientas": "herramientas",
    "Idiomas": "idiomas",
    "Aptitud mágica": "aptitud_magica",
    "Modificador por aptitud mágica": "mod_aptitud_magica",
    "CD de salvación de conjuros": "cd_conjuros",
    "Bonificador de ataque de conjuros": "ataque_conjuros",
    "PC": "pc",
    "PP": "pp",
    "PE": "pe",
    "PO": "po",
    "PPT": "ppt",
    "Sintonización 1": "sintonizacion_1",
    "Sintonización 2": "sintonizacion_2",
    "Sintonización 3": "sintonizacion_3",
    "Espacios de nivel 1": "espacios_1",
    "Espacios de nivel 1 gastados": "espacios_1_gastados",
    "Espacios de nivel 3": "espacios_3",
    "Espacios de nivel 4": "espacios_4",
    "Espacios de nivel 5": "espacios_5",
    "Espacios de nivel 6": "espacios_6",
    "Espacios de nivel 7": "espacios_7",
    "Espacios de nivel 8": "espacios_8",
    "Espacios de nivel 9": "espacios_9",
}

SECCIONES_MD = {
    "Rasgos de clase": "rasgos_clase",
    "Atributos de especie": "atributos_especie",
    "Dotes": "dotes",
    "Historia y personalidad": "historia_personalidad",
    "Aspecto": "aspecto",
    "Idiomas": "idiomas",
    "Equipo": "equipo",
    "Ataques": "ataques_txt",
    "Conjuros": "conjuros_txt",
}

HABILIDADES = {
    "atletismo": "fuerza",
    "acrobacias": "destreza",
    "juego_de_manos": "destreza",
    "sigilo": "destreza",
    "conocimiento_arcano": "inteligencia",
    "historia": "inteligencia",
    "investigacion": "inteligencia",
    "naturaleza": "inteligencia",
    "religion": "inteligencia",
    "medicina": "sabiduria",
    "percepcion": "sabiduria",
    "perspicacia": "sabiduria",
    "supervivencia": "sabiduria",
    "trato_con_animales": "sabiduria",
    "engano": "carisma",
    "interpretacion": "carisma",
    "intimidacion": "carisma",
    "persuasion": "carisma",
}

ALIAS = {
    "juego de manos": "juego_de_manos",
    "juego_de_manos": "juego_de_manos",
    "conocimiento arcano": "conocimiento_arcano",
    "arcano": "conocimiento_arcano",
    "trato con animales": "trato_con_animales",
    "trato_con_animales": "trato_con_animales",
    "engano": "engano",
    "investigacion": "investigacion",
    "religion": "religion",
    "percepcion": "percepcion",
    "salvacion fuerza": "fuerza",
    "salvacion destreza": "destreza",
    "salvacion constitucion": "constitucion",
    "salvacion inteligencia": "inteligencia",
    "salvacion sabiduria": "sabiduria",
    "salvacion carisma": "carisma",
    "ligeras": "armadura_ligera",
    "ligera": "armadura_ligera",
    "medias": "armadura_media",
    "media": "armadura_media",
    "pesadas": "armadura_pesada",
    "pesada": "armadura_pesada",
    "escudos": "armadura_escudo",
    "escudo": "armadura_escudo",
}

PX_POR_NIVEL = {
    1: "0",
    2: "300",
    3: "900",
    4: "2700",
    5: "6500",
}


def listar_campos(pdf_path):
    reader = PdfReader(pdf_path)
    fields = reader.get_fields() or {}
    print(f"Campos encontrados en {pdf_path}:\n")
    for name in sorted(fields.keys()):
        ft = fields[name].get("/FT", "?")
        print(f"  {name}  ({ft})")


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.strip().lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", texto)


def clave_desde_nombre(nombre):
    clave = normalizar(nombre).replace(" ", "_")
    return ALIAS.get(normalizar(nombre), ALIAS.get(clave, clave))


def extraer_campo(texto, etiqueta):
    patron = rf"\*\*{re.escape(etiqueta)}:\*\*\s*(.+)"
    m = re.search(patron, texto, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def extraer_lista(texto, etiqueta):
    valor = extraer_campo(texto, etiqueta)
    if not valor or normalizar(valor) in {"ninguna", "ninguno", "no", "-", "—"}:
        return []
    return [parte.strip() for parte in re.split(r"[,;/]", valor) if parte.strip()]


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
        if limpia.startswith("|") and re.match(r"^\|\s*-+", limpia):
            continue
        limpia = re.sub(r"^[-*]\s+", "", limpia)
        lineas.append(limpia)
    return "\n".join(lineas)


def extraer_tabla_seccion(texto, titulo):
    bloque = extraer_seccion(texto, titulo)
    filas = []
    for linea in bloque.splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip("|").split("|")]
        if not celdas or normalizar(celdas[0]) in {"nombre", "nivel"}:
            continue
        if all(re.fullmatch(r":?-{3,}:?", c or "-") for c in celdas):
            continue
        filas.append(celdas)
    return filas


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


def entero_mod(valor):
    try:
        return int(str(valor).replace("+", "").strip())
    except (TypeError, ValueError):
        return 0


def formatear_mod(valor):
    return f"{valor:+d}"


def bonificador_competencia(nivel):
    try:
        n = int(str(nivel).strip())
    except ValueError:
        return ""
    return f"+{2 + max(n - 1, 0) // 4}"


def partir_texto(texto, limite=700):
    if len(texto) <= limite:
        return texto, ""
    lineas = texto.splitlines()
    izquierda, derecha, actual = [], [], 0
    for linea in lineas:
        if actual + len(linea) <= limite or not izquierda:
            izquierda.append(linea)
            actual += len(linea) + 1
        else:
            derecha.append(linea)
    return "\n".join(izquierda), "\n".join(derecha)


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
        if valor and clave not in datos:
            datos[clave] = valor
    if "historia_personalidad" not in datos:
        parrafo = extraer_parrafo_final(texto)
        if parrafo:
            datos["historia_personalidad"] = parrafo
    if "pg_actuales" not in datos and datos.get("pg_max"):
        datos["pg_actuales"] = datos["pg_max"]
    if "pg_temp" not in datos:
        datos["pg_temp"] = "0"
    if "dg_gastados" not in datos and datos.get("dg_max"):
        datos["dg_gastados"] = "0"
    if "competencia" not in datos and datos.get("nivel"):
        datos["competencia"] = bonificador_competencia(datos["nivel"])
    if "px" not in datos and datos.get("nivel"):
        try:
            datos["px"] = PX_POR_NIVEL.get(int(datos["nivel"]), "")
        except ValueError:
            pass
    if "tamano" not in datos:
        datos["tamano"] = "Mediano"
    if "subclase" not in datos and datos.get("rasgos_clase"):
        for linea in datos["rasgos_clase"].splitlines():
            if re.search(r"escuela de magia|subclase", linea, re.IGNORECASE):
                datos["subclase"] = linea
                break
    if datos.get("rasgos_clase"):
        izquierda, derecha = partir_texto(datos["rasgos_clase"])
        datos["rasgos_clase"] = izquierda
        if derecha:
            datos["rasgos_clase_2"] = derecha

    competencia = entero_mod(datos.get("competencia", "0"))
    salvaciones = {clave_desde_nombre(n) for n in extraer_lista(texto, "Tiradas de salvación")}
    habilidades = {clave_desde_nombre(n) for n in extraer_lista(texto, "Habilidades")}
    pericias = {clave_desde_nombre(n) for n in extraer_lista(texto, "Pericia")}
    armaduras = {clave_desde_nombre(n) for n in extraer_lista(texto, "Armaduras")}
    aprendiz = normalizar(datos.get("clase", "")) in {"bardo", "barda"}
    datos["_checks"] = set()

    for car in ("fuerza", "destreza", "constitucion", "inteligencia", "sabiduria", "carisma"):
        if f"{car}_mod" not in datos:
            continue
        bonus = entero_mod(datos[f"{car}_mod"])
        if car in salvaciones:
            bonus += competencia
            datos["_checks"].add(f"salvacion_{car}")
        datos[f"salvacion_{car}"] = formatear_mod(bonus)

    for hab, car in HABILIDADES.items():
        if f"{car}_mod" not in datos:
            continue
        bonus = entero_mod(datos[f"{car}_mod"])
        if hab in habilidades:
            bonus += competencia
            datos["_checks"].add(hab)
            if hab in pericias:
                bonus += competencia
        elif aprendiz:
            bonus += competencia // 2
        datos[hab] = formatear_mod(bonus)

    if "percepcion_pasiva" not in datos and "percepcion" in datos:
        datos["percepcion_pasiva"] = str(10 + entero_mod(datos["percepcion"]))
    if "iniciativa" not in datos and "destreza_mod" in datos:
        datos["iniciativa"] = datos["destreza_mod"]

    datos["_checks"].update(armaduras)
    if normalizar(datos.get("inspiracion_heroica", "")) in {"si", "sí", "yes"}:
        datos["_checks"].add("inspiracion_heroica")

    datos["_ataques"] = extraer_tabla_seccion(texto, "Ataques")
    datos["_conjuros"] = extraer_tabla_seccion(texto, "Conjuros")
    if normalizar(datos.get("aptitud_magica", "")) in {"ninguna", "ninguno", "no"}:
        for clave in (
            "espacios_1",
            "espacios_1_gastados",
            "espacios_3",
            "espacios_4",
            "espacios_5",
            "espacios_6",
            "espacios_7",
            "espacios_8",
            "espacios_9",
        ):
            datos.setdefault(clave, "0")
    return datos


def estado_marcado(campo):
    kids = campo.get("/Kids") or []
    for kid in kids:
        apariencia = kid.get_object().get("/AP")
        if not apariencia or not apariencia.get("/N"):
            continue
        for nombre in apariencia.get("/N").keys():
            if str(nombre) != "/Off":
                return str(nombre)
    return "/Yes_qvyn"


def rellenar(pdf_entrada, pdf_salida, datos):
    reader = PdfReader(pdf_entrada)
    writer = PdfWriter()
    writer.append(reader)

    campos_pdf = reader.get_fields() or {}
    valores = {}
    for clave, valor in datos.items():
        if clave.startswith("_") or clave not in MAPEO or not valor:
            continue
        nombre_pdf = MAPEO[clave]
        if nombre_pdf not in campos_pdf:
            print(f"Aviso: el PDF no tiene el campo {nombre_pdf} ({clave})")
            continue
        valores[nombre_pdf] = valor

    for i, fila in enumerate(datos.get("_ataques") or []):
        if i >= len(ATAQUES):
            break
        for nombre_pdf, valor in zip(ATAQUES[i], fila[:4]):
            if valor:
                valores[nombre_pdf] = valor

    for i, fila in enumerate(datos.get("_conjuros") or []):
        if i >= len(CONJUROS):
            break
        for nombre_pdf, valor in zip(CONJUROS[i], fila[:5]):
            if valor:
                valores[nombre_pdf] = valor

    for clave in datos.get("_checks") or []:
        nombre_pdf = CHECKBOXES.get(clave)
        if not nombre_pdf or nombre_pdf not in campos_pdf:
            continue
        valores[nombre_pdf] = estado_marcado(campos_pdf[nombre_pdf])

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
