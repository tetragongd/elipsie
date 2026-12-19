PREFIX ?= /usr/local
BINDIR = $(PREFIX)/bin
LIBDIR = $(PREFIX)/lib/elipsie
DESTDIR ?=

# Source files
SCRIPT = elipsie
EXT_DIR = ext

.PHONY: all install uninstall clean

all:
	@echo "ElipsiE is a pure scripting language interpreter; nothing to compile."
	@echo "Run 'make install' (or 'make DESTDIR=/path PREFIX=/usr install') to install."

install:
		# Create target directories
	install -d "$(DESTDIR)$(BINDIR)"
	install -d "$(DESTDIR)$(LIBDIR)"
	
	# Install the main executable with 755 permissions
	install -m 755 "$(SCRIPT)" "$(DESTDIR)$(BINDIR)/elipsie"
	
	# Install extensions/modules if the directory exists
	@if [ -d "$(EXT_DIR)" ]; then \
		cp -r "$(EXT_DIR)/"* "$(DESTDIR)$(LIBDIR)/"; \
		chmod -R 644 "$(DESTDIR)$(LIBDIR)/"*; \
	fi

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/elipsie"
	rm -rf "$(DESTDIR)$(LIBDIR)"
	
clean:
	rm -rf __pycache__ *.pyc
