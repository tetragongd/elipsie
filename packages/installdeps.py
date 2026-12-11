import os
import re
import urllib.request
import importlib.util

PKG_DIR = "/etc/elipsie/packages"
REPO_RAW = "https://" + "raw." + "githubusercontent.com" + "/tetragongd/elipsie/main/packages"

def _ensure_pkg(interp, name):
    if not re.match(r"^[a-zA-Z0-9_-]+$", name):
        interp.emit(f"[install] Invalid dependency name: {name}")
        return
    dest = os.path.join(PKG_DIR, f"{name}.py")
    if not os.path.exists(dest):
        try:
            os.makedirs(PKG_DIR, exist_ok=True)
            url = f"{REPO_RAW}/{name}.py"
            interp.emit(f"[install] Fetching missing dependency '{name}'...")
            urllib.request.urlretrieve(url, dest)
            interp.emit(f"[install] Installed '{name}' -> {dest}")
        except PermissionError:
            interp.emit(f"[install] Permission denied installing '{name}'. Try running with sudo.")
            return
        except Exception as e:
            interp.emit(f"[install] Failed to install '{name}': {e}")
            return

    if os.path.exists(dest):
        spec = importlib.util.spec_from_file_location(f"elipsie_pkg_{name}", dest)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, "register"):
            mod.register(interp)

def handle_dependencies(interp, stmt):
    inner = re.sub(r"\)\s*$", "", re.sub(r"^block\.dependencies\(\s*", "", stmt.strip()))
    for line in inner.splitlines():
        dep = line.strip()
        if dep:
            _ensure_pkg(interp, dep)

def register(interp):
    interp.extensions["block.dependencies("] = handle_dependencies
