PYTHON ?= python

.PHONY: install run test dashboard benchmark clean

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) -m src.main

test:
	$(PYTHON) -m pytest -v

dashboard:
	$(PYTHON) -m streamlit run dashboard/app.py

benchmark:
	$(PYTHON) -m src.benchmark --calls 100000

clean:
	$(PYTHON) -c "from pathlib import Path; import shutil; shutil.rmtree('reports', ignore_errors=True); Path('reports').mkdir(exist_ok=True)"
