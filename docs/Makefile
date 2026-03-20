.PHONY: html clean gettext update-po

html:
	uv run sphinx-build -b html . _build/en
	uv run sphinx-build -b html -D language=ko . _build/ko
	uv run python postprocess.py _build/en _build/ko
	@echo ""
	@echo "Build complete:"
	@echo "  English: docs/_build/en/index.html"
	@echo "  Korean:  docs/_build/ko/index.html"

clean:
	rm -rf _build

gettext:
	uv run sphinx-build -b gettext . _build/gettext

update-po:
	uv run sphinx-intl update -p _build/gettext -d locale -l ko
