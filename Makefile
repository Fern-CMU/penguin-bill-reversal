PYTHON ?= python3
export PYTHONDONTWRITEBYTECODE := 1
.PHONY: verify test analyze
verify: test
	"$(PYTHON)" -m bills --verify

test:
	"$(PYTHON)" -m unittest discover -s tests

analyze:
	"$(PYTHON)" -m bills
