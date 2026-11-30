.PHONY: lint lint-arch lint-exec build build-arch build-exec

lint-arch:
	python3 architecture-book/scripts/ste100_lint.py

lint-exec:
	python3 executive-guide-de/scripts/de_ste100_lint.py

lint: lint-arch lint-exec

build-arch: lint-arch
	python3 architecture-book/scripts/build_book.py --pdf

build-exec: lint-exec
	python3 executive-guide-de/scripts/build_book.py --pdf

build: lint build-arch build-exec
