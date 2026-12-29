PYTHON ?= python3
# Pipelines must fail when the interpreter fails, not only when a diff differs.
SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
.PHONY: check paper corridors corridors-conditional corridors-optimized clean \
        check-ladder check-63-20 check-all check-guards archives \
        corridors-ten-thirds check-appendix-c
check: check-ladder check-guards corridors
	$(PYTHON) verification/check.py
	$(PYTHON) verification/verify_word_count.py
	$(PYTHON) verification/certify_threshold.py
	@($(PYTHON) verification/verify_word_count.py && $(PYTHON) verification/certify_threshold.py) \
	  | diff -u verification/word_count_expected.txt -
	@echo "PASS  Word-count transcript matches word_count_expected.txt."

check-ladder:
	$(PYTHON) -I verification/check_ladder.py
	@$(PYTHON) -I verification/check_ladder.py | diff -u verification/ladder_expected.txt -
	@echo "PASS  Exponent thresholds and word counts below and at 9/2."

check-63-20:
	$(PYTHON) -I verification/check_63_20.py
	@$(PYTHON) -I verification/check_63_20.py | diff -u verification/63_20_expected.txt -
	@echo "PASS  Separate finite check for K = 63/20."

paper:
	cd manuscript && pdflatex -interaction=nonstopmode -halt-on-error note.tex
	cd manuscript && pdflatex -interaction=nonstopmode -halt-on-error note.tex
	@if grep -E 'undefined references|undefined citations|multiply defined|Overfull' manuscript/note.log ; then exit 1 ; fi

corridors:
	$(PYTHON) -I verification/check_corridors.py | diff -u verification/corridors_expected.txt -
	@echo "PASS  Exception-free corridor certificate reproduced."

corridors-conditional:
	@echo "This target assumes hypothesis (E); it is NOT part of the unconditional proof."
	$(PYTHON) -I verification/check_corridors.py --conditional \
	  | diff -u verification/corridors_conditional_expected.txt -
	@echo "PASS  Conditional corridor certificate reproduced (assumes (E))."

check-guards:
	$(PYTHON) -I verification/test_guards.py
	$(PYTHON) -I -O verification/test_guards.py
	@echo "PASS  Guards hold, and hold under python3 -O."

check-appendix-c:
	$(PYTHON) -I verification/check_appendix_c.py
	@echo "PASS  Numerical checks for the proof of (P) completed."

corridors-ten-thirds: check-appendix-c
	@echo "This target assumes hypothesis (P)."
	$(PYTHON) -I verification/check_corridors.py --ten-thirds \
	  | diff -u verification/corridors_10_3_expected.txt -
	@echo "PASS  Conditional corridor certificate at K = 10/3 reproduced (assumes (P))."

corridors-optimized:
	$(PYTHON) -I -O verification/check_corridors.py \
	  | diff -u verification/corridors_expected.txt -
	$(PYTHON) -I -O verification/check_corridors.py --conditional \
	  | diff -u verification/corridors_conditional_expected.txt -
	$(PYTHON) -I -O verification/check_corridors.py --ten-thirds \
	  | diff -u verification/corridors_10_3_expected.txt -
	@echo "PASS  All three corridor certificates reproduced under python3 -O."

check-all: check check-63-20 corridors corridors-ten-thirds corridors-conditional corridors-optimized
	@echo "PASS  Every check in this repository has been run." 

STEM := terras-corridor
archives: paper
	rm -rf dist && mkdir -p dist
	git archive --format=tar.gz --prefix=$(STEM)-source/ \
	  -o dist/$(STEM)-source.tar.gz HEAD
	tar czf dist/$(STEM)-verification.tar.gz \
	  --transform 's,^,$(STEM)-verification/,' \
	  verification Makefile docs/DEPENDENCIES.md docs/CORRECTION-2026-12-28.md \
	  docs/REPRODUCTION.md
	cp manuscript/note.pdf dist/$(STEM)-note.pdf
	cd dist && sha256sum *.tar.gz *.pdf > SHA256SUMS
	@cat dist/SHA256SUMS

clean:
	rm -f manuscript/note.aux manuscript/note.blg manuscript/note.log manuscript/note.out
