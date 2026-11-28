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

.PHONY: clean
clean:
	@set -e; cd "$$(dirname -- "$(MAKEFILE_LIST)")"; \
	rm -rf -- __pycache__; \
	if [ -d .build ] && [ ! -L .build ]; then \
		rm -rf -- .build/build-* .build/check-*; \
		find .build -maxdepth 0 -empty -delete; \
	fi
