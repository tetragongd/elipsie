PREFIX ?= /usr/local
BINDIR = $(PREFIX)/bin
LIBDIR = $(PREFIX)/lib/elipsie
DESTDIR ?=

SRC_DIR = elipsie

.PHONY: all install uninstall clean

all:
	@echo "ElipsiE is ready to install from source."

install:
	install -d "$(DESTDIR)$(BINDIR)"
	install -d "$(DESTDIR)$(LIBDIR)"
	
	# Copy interpreter.py (and any extensions/modules) into LIBDIR
	cp -r "$(SRC_DIR)/"* "$(DESTDIR)$(LIBDIR)/"
	
	# Create the executable wrapper in BINDIR
	printf '#!/bin/sh\nexec python3 "$(LIBDIR)/interpreter.py" "$$@"\n' > "$(DESTDIR)$(BINDIR)/elipsie"
	chmod 755 "$(DESTDIR)$(BINDIR)/elipsie"
	@echo "Installed ElipsiE to $(DESTDIR)$(BINDIR)/elipsie"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/elipsie"
	rm -rf "$(DESTDIR)$(LIBDIR)"
	@echo "Uninstalled ElipsiE."

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
