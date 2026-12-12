import os
import subprocess
import sys

PKG_DIR = "/etc/elipsie/packages"
PLUG_DIR = "/etc/elipsie/plugins"

def _parse_items(stmt, prefix):
    inner = stmt[len(prefix):-1]
    items = []
    for raw in inner.splitlines():
        item = raw.strip()
        if item and not item.startswith("/*"):
            items.append(item)
    return items

def handle_addons(interp, stmt):
    reloaded = False
    for dep in _parse_items(stmt, "block.dependencies("):
        dest = os.path.join(PKG_DIR, f"{dep}.py")
        if not os.path.exists(dest):
            subprocess.run([sys.executable, sys.argv[0], "install", dep], check=True)
            reloaded = True
    if reloaded and hasattr(interp, "load_addons"):
        interp.load_addons()

def handle_plugins(interp, stmt):
    for plug in _parse_items(stmt, "block.dependencies.p("):
        dest = os.path.join(PLUG_DIR, plug)
        if not os.path.exists(dest):
            subprocess.run([sys.executable, sys.argv[0], "install", "-p", plug], check=True)

def register(interp):
    interp.extensions["block.dependencies("] = handle_addons
    interp.extensions["block.dependencies.p("] = handle_plugins
