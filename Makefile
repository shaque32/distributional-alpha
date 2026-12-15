.PHONY: setup status test validate index catalog checkpoint reproduce

setup:
	uv sync

status:
	uv run lab status

test:
	uv run pytest

validate:
	uv run lab validate

index:
	uv run lab index

catalog:
	uv run lab catalog

checkpoint:
	uv run lab checkpoint $(N)

reproduce:
	@test -n "$(ID)" || (echo "usage: make reproduce ID=<id>"; exit 2)
	@echo "make reproduce is implemented in Wave 4 for registered hypotheses"; exit 1
