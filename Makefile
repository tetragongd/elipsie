PREFIX ?= /usr/local
BINDIR = $(PREFIX)/bin
LIBDIR = $(PREFIX)/lib/snow
DESTDIR ?=

SRC_DIR = snow

.PHONY: all install uninstall clean

all:
	@:

install:
	install -d "$(DESTDIR)$(BINDIR)"
	install -d "$(DESTDIR)$(LIBDIR)"
	cp -r "$(SRC_DIR)/"* "$(DESTDIR)$(LIBDIR)/"
	printf '#!/bin/sh\nexec python3 "$(LIBDIR)/interpreter.py" "$$@"\n' > "$(DESTDIR)$(BINDIR)/snow"
	chmod 755 "$(DESTDIR)$(BINDIR)/snow"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/snow"
	rm -rf "$(DESTDIR)$(LIBDIR)"

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
