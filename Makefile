PYTHON ?= python3
CASES ?=
.PHONY: check build list
check build list:
	$(PYTHON) bench.py $@ $(CASES)

.PHONY: verify-inputs
verify-inputs:
	$(PYTHON) verify_inputs.py
