.PHONY: all clean show test install

# Use the venv's Python if present, otherwise the system Python.
PY := $(if $(wildcard .venv/bin/python),.venv/bin/python,python)

all:
	$(PY) -m hand.export

show:
	$(PY) -m hand.anatomy

test:
	$(PY) -m pytest -q

install:
	$(PY) -m pip install -e ".[dev]"

clean:
	rm -rf out/*.step
