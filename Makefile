.PHONY: setup run clean dashboard

setup:
	pip install -r requirements.txt

run:
	python scripts/run_analysis.py

dashboard:
	streamlit run app.py

clean:
	rm -rf data/processed/*
	find . -type d -name "__pycache__" -exec rm -rf {} +
