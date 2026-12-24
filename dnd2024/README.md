# Plantilla y generación de hojas de personaje D&D 2024

Este directorio contiene la plantilla PDF rellenable de la hoja de personaje de Dungeons & Dragons (edición 2024, en español) y las herramientas para generar hojas rellenadas a partir de fichas en Markdown.

## Contenido

- `hoja_personaje_dnd2024.pdf` — Plantilla rellenable (**añádela manualmente**).
- `rellenar.py` — Script que lee un archivo Markdown y rellena el PDF.
- `Makefile` — Genera los PDF a partir de los Markdown.

## Uso básico

1. Coloca la plantilla PDF en este directorio con el nombre `hoja_personaje_dnd2024.pdf`.
2. Crea fichas en formato Markdown.
3. Ejecuta:

```bash
make pj
```

Los PDF generados aparecerán en el directorio `out/`.

## Formato de las fichas Markdown

Usa el estilo **Etiqueta:** valor y tablas para las características.

## Mapeo de campos del PDF

Los campos del formulario tienen nombres auto-generados. Para verlos:

```bash
make listar-campos
```

Edita el diccionario `MAPEO` en `rellenar.py` según los campos reales.

## Dependencias

- Python 3
- pypdf (`pip install pypdf`)
