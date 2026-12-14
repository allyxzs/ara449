.PHONY: demo test serve grafico assets check

demo:
	./bin/ara449 demo

test:
	PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v

serve:
	./bin/ara449 serve

grafico:
	./bin/ara449 grafico

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara449 grafico /tmp/ara449-grafico.svg
	diff assets/grafico.svg /tmp/ara449-grafico.svg
