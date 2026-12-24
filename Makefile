PREFIX ?= /usr/local
BINDIR = $(PREFIX)/bin
DESTDIR ?=

SRC = snow.py

.PHONY: all install uninstall clean

all:
	@:

install:
	install -d "$(DESTDIR)$(BINDIR)"
	install -m 755 "$(SRC)" "$(DESTDIR)$(BINDIR)/snow"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/snow"

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
