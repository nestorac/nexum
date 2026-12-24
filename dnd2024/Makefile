# Makefile para generar hojas de personaje D&D 2024 a partir de Markdown
# Uso: make pj

PDF_PLANTILLA = hoja_personaje_dnd2024.pdf
SCRIPT = rellenar.py
FICHAS_DIR = fichas
OUT_DIR = out

FICHAS_MD = $(wildcard $(FICHAS_DIR)/*.md)
PDFS = $(patsubst $(FICHAS_DIR)/%.md,$(OUT_DIR)/%.pdf,$(FICHAS_MD))

.PHONY: pj clean listar-campos

pj: $(PDFS)

$(OUT_DIR)/%.pdf: $(FICHAS_DIR)/%.md $(SCRIPT) $(PDF_PLANTILLA)
	@mkdir -p $(OUT_DIR)
	python3 $(SCRIPT) $< $@

listar-campos:
	python3 $(SCRIPT) --listar-campos

clean:
	rm -rf $(OUT_DIR)/
