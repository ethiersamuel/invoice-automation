.PHONY: install run

install:
	pip install pdfplumber openai pandas

run:
	python src/main.py