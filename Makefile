PYTHON ?= python3
VENV := venv
VENV_BIN := $(VENV)/bin

# Extra args passed to pytest. e.g.:  make test PYTEST_ARGS=-x
PYTEST_ARGS ?=

.PHONY: install test test.wheel clean

# Create the local venv and install latebind, pytest and build. Other
# targets depend on this.
install: $(VENV_BIN)/pytest

$(VENV_BIN)/pytest: pyproject.toml
	test -d $(VENV) || $(PYTHON) -m venv $(VENV)
	$(VENV_BIN)/pip install --upgrade pip
	$(VENV_BIN)/pip install -e .
	$(VENV_BIN)/pip install pytest build
	@touch $(VENV_BIN)/pytest

# The docstrings, the README and the unit tests.
test: install
	$(VENV_BIN)/pytest $(PYTEST_ARGS)

# The suite against a wheel built the way pip builds one from the source
# distribution, installed into a throwaway venv: what a user gets.
# (--import-mode=importlib keeps pytest from importing this checkout.)
test.wheel: install
	rm -rf build/wheel && mkdir -p build/wheel
	$(VENV_BIN)/python -m build --sdist --outdir build/wheel .
	$(VENV_BIN)/pip wheel build/wheel/*.tar.gz --no-deps -w build/wheel -q
	$(VENV_BIN)/python -m venv build/wheel/venv
	build/wheel/venv/bin/pip install -q build/wheel/*.whl pytest
	cd build/wheel && venv/bin/python -c "import latebind; print(latebind.__file__)"
	cd build/wheel && venv/bin/pytest $(CURDIR)/tests -q -p no:cacheprovider --import-mode=importlib $(PYTEST_ARGS)

clean:
	rm -rf $(VENV) .pytest_cache *.egg-info build dist
