######################################################################
# Cloudmesh AI Mesh Makefile
######################################################################

# Variables
PYTHON       := python
PIP          := $(PYTHON) -m pip
PACKAGE_NAME := $(shell basename $(CURDIR))
COMMAND_NAME := mesh
TWINE        := $(PYTHON) -m twine
VERSION_FILE := VERSION
GIT          := git
PYENVVERSION := $(shell pyenv version-name)
.PHONY: help install clean build test reinstall \
  doc view check tag release test-html test-cov setup-test uninstall-all tmp-setup doc view publish \
  precommit ensure-precommit install-precommit-hook run-precommit

help:
	@echo
	@echo "Makefile for the AI Mesh Cloudmesh extension:"
	@echo
	@echo "  install       - Install in editable mode for local development"
	@echo "  reinstall     - Clean and reinstall locally"
	@echo "  clean         - Remove build artifacts, cache, and test debris"
	@echo "  build         - Build distributions (sdist and wheel)"
	@echo "  check         - Build and validate metadata/README"
	@echo "  test          - Run pytest suite with HTML report"
	@echo "  test-cov      - Run pytest with coverage report"
	@echo "  setup-test    - Install test deps"
	@echo "  tag           - Create a git tag based on current version and push"
	@echo "  release       - Full Production Cycle: upload + tag"
	@echo "  doc           - Build documentation using mkdocs"
	@echo "  view          - Preview documentation locally"
	@echo "  view          - Start documentation server"
	@echo "  precommit      - Install pre-commit (if missing) and run all hooks"
	@echo
	@echo "  publish       - Deploy documentation to GitHub Pages"

# --- DEVELOPMENT & TESTING ---

install:
	$(PIP) install -e .

requirements:
	pip-compile --output-file=requirements.txt pyproject.toml

test:
	PYTHONPATH=src $(PYTHON) -m pytest -v tests/
	for d in ../cloudmesh-ai-*; do echo "--- \$$d ---"; git -C \$$d status -s; done

test-html:
	PYTHONPATH=src $(PYTHON) -m pytest -v --html=.report.html tests/
	open .report.html

test-cov:
	PYTHONPATH=src pytest --cov=cloudmesh.ai.mesh --cov-report=term-missing tests/

setup-test:
	$(PIP) install pytest pytest-mock pytest-cov pytest-html

# -------------------------------------------------------------------
# Pre-commit handling
# -------------------------------------------------------------------

# Ensure the `pre-commit` binary is available, installing it into the
# current Python environment if necessary.
ensure-precommit:
	@command -v pre-commit >/dev/null 2>&1 || $(PYTHON) -m pip install pre-commit

# Install the pre‑commit git hook for the repository.
install-precommit-hook: ensure-precommit
	@pre-commit install

# Run all pre‑commit hooks against the entire code base. Useful for CI or
# a manual sanity check before committing.
run-precommit: install-precommit-hook
	@pre-commit run --all-files

# Convenience target that ensures pre‑commit is installed, installs the hook,
# and then runs all checks.
precommit: run-precommit

# --- BUILD AND VALIDATE ---

build: clean
	@echo "Building distributions..."
	$(PYTHON) -m build

check: build
	@echo "Validating distribution metadata..."
	$(TWINE) check dist/*

tmp-setup:
	cd /tmp && pyenv local $$(pyenv global)

tag:
	@VERSION=$$(cat $(VERSION_FILE)); \
	echo "Tagging version v$$VERSION..."; \
	$(GIT) tag -a v$$VERSION -m "Release v$$VERSION"; \
	$(GIT) push origin v$$VERSION

release: upload tag
	@echo "Production release and tagging complete."

# --- DOCUMENTATION ---

doc:
	mkdocs build

view:
	lsof -ti:8000 | xargs kill -9
	$(PIP) install -e ../cloudmesh-ai-theme
	mkdocs serve --livereload

# --- CLEANUP & REINSTALL ---

uninstall-all:
	@echo "Searching for installed cloudmesh-ai packages..."
	@$(PIP) freeze | grep "cloudmesh-ai" | cut -d'=' -f1 | xargs $(PIP) uninstall -y || echo "No cloudmesh-ai packages found."

clean:
	@echo "Cleaning artifacts and temporary test plugins..."
	rm -rf build/ dist/ *.egg-info .pytest_cache .coverage .report.html
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf tmp/cloudmesh-ai-*

reinstall: uninstall-all clean
	@echo "Performing fresh install..."
	$(PIP) install -e .

publish:
	@echo "Deploying MkDocs site to GitHub Pages..."
	mkdocs gh-deploy --version $$(cat VERSION)
