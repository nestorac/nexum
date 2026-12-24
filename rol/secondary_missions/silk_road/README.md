# Silk Road — Oneshot

Directorio del oneshot *Silk Road*.

La ambientación para jugadores y el comienzo de la aventura están en `ambientacion.md`.

## Generar las fichas de los PJ

Las fichas en Markdown están en `fichas/`. Para generar los PDF rellenados usando la plantilla de la raíz:

```bash
make pj
```

Los PDF aparecerán en `out/`.

El Makefile de este directorio llama al script y a la plantilla que están en `../../../dnd2024/`.
