PYTHON ?= python3
CASES ?=
.PHONY: check check-extra build list
check check-extra build list:
	$(PYTHON) bench.py $@ $(CASES)

.PHONY: verify-inputs
verify-inputs:
	$(PYTHON) verify_inputs.py

.PHONY: graph-deps
graph-deps:
	./prepare-graph-deps.sh
