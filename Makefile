PYTHON ?= python3
CASES ?=
.PHONY: check check-extra build list
export MAKE
# Recursive recipes inherit jobserver slots. Keep Make's normal dry-run, query and touch behavior.
make_modes = $(firstword -$(MAKEFLAGS))
recursive_recipe = $(if $(or $(findstring n,$(make_modes)),$(findstring q,$(make_modes)),$(findstring t,$(make_modes))),,+)
check check-extra build:
	$(recursive_recipe)$(PYTHON) runner/bench.py $@ $(CASES)

ifdef BENCH_RUN
compile/graph/MIS compile/graph/GCL: | graph-deps

compile/%: FORCE
	@$(PYTHON) runner/bench.py _compile "$*"

.PHONY: FORCE
FORCE:
endif

list:
	$(PYTHON) runner/bench.py $@ $(CASES)

.PHONY: prepare
prepare:
	PYTHON="$(PYTHON)" ./scripts/prepare-inputs.sh

.PHONY: verify-inputs
verify-inputs:
	$(PYTHON) runner/verify_inputs.py

.PHONY: graph-deps
graph-deps:
	./scripts/prepare-graph-deps.sh

.PHONY: clean
clean:
	@set -e; cd "$$(dirname -- "$(MAKEFILE_LIST)")"; \
	rm -rf -- __pycache__ runner/__pycache__; \
	if [ -d .build ] && [ ! -L .build ]; then \
		rm -rf -- .build/build-* .build/check-*; \
		find .build -maxdepth 0 -empty -delete; \
	fi
