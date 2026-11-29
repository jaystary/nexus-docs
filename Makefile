.PHONY: lint build

lint:
	python3 architecture-book/scripts/ste100_lint.py

build: lint
	python3 architecture-book/scripts/build_book.py --pdf
