PYTHON ?= python3
export PYTHONPATH := src

.PHONY: test demo assets clean

## test: run the pytest suite (no editable install required)
test:
	$(PYTHON) -m pytest tests/ -q

## demo: run the end-to-end flow against a temporary database
demo:
	bash scripts/demo.sh

## assets: regenerate docs/assets/demo.svg and demo.png from real CLI output
assets:
	$(PYTHON) scripts/render_demo.py

## clean: remove caches and build artifacts
clean:
	rm -rf .pytest_cache build dist *.egg-info .eggs
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
