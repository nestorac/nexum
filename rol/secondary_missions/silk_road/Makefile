# Makefile del oneshot Silk Road
# Genera las fichas PDF de los PJ usando la plantilla de la raíz

PLANTILLA_DIR = ../../../dnd2024
SCRIPT = $(PLANTILLA_DIR)/rellenar.py
PDF_PLANTILLA = $(PLANTILLA_DIR)/hoja_personaje_dnd2024.pdf

FICHAS_DIR = fichas
OUT_DIR = out

FICHAS_MD = $(wildcard $(FICHAS_DIR)/*.md)
PDFS = $(patsubst $(FICHAS_DIR)/%.md,$(OUT_DIR)/%.pdf,$(FICHAS_MD))

.PHONY: pj clean

pj: $(PDFS)

$(OUT_DIR)/%.pdf: $(FICHAS_DIR)/%.md $(SCRIPT) $(PDF_PLANTILLA)
	@mkdir -p $(OUT_DIR)
	python3 $(SCRIPT) $< $@

clean:
	rm -rf $(OUT_DIR)/
