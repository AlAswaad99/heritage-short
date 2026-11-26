.PHONY: film radio validate smoke test lint

film:
	uv run heritage film

radio:
	uv run heritage radio

validate:
	uv run heritage validate

smoke:
	uv run heritage smoke

test:
	uv run pytest -q

lint:
	uv run ruff check .
