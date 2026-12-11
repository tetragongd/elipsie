#!/usr/bin/env python3
import sys
import os
import re
import operator
import urllib.request
import importlib.util

PKG_DIR = "/etc/elipsie/packages"
BIN_DIR = "/usr/local/bin"
REPO_RAW = "https://" + "raw." + "githubusercontent.com" + "/tetragongd/elipsie/main/packages"
ELIPSIE_RAW = "https://" + "raw." + "githubusercontent.com" + "/tetragongd/elipsie/main/packages/elipsie"

OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
}

def parse_lit(s):
    s = s.strip()
    if (s.startswith("'") and s.endswith("'")) or (s.startswith('"') and s.endswith('"')):
        return s[1:-1]
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return s

def strip_comments(src):
    return re.sub(r"/\*.*?\*/", "", src, flags=re.DOTALL)

def split_blocks(src):
    out, buf, depth = [], [], 0
    for line in src.splitlines():
        s = line.strip()
        if not s and depth == 0:
            continue
        buf.append(line)
        depth += s.count("(") - s.count(")")
        if depth <= 0:
            out.append("\n".join(buf).strip())
            buf, depth = [], 0
    if buf:
        out.append("\n".join(buf).strip())
    return out

def install_pkg(name, is_elipsie=False):
    if not re.match(r"^[a-zA-Z0-9_-]+$", name):
        print(f"[elipsie] Invalid package name: {name}")
        return
    if is_elipsie and name == "elipsie":
        print("[elipsie] Refusing to overwrite core 'elipsie' binary.")
        return
    try:
        if is_elipsie:
            os.makedirs(BIN_DIR, exist_ok=True)
            url = f"{ELIPSIE_RAW}/{name}"
            dest = os.path.join(BIN_DIR, name)
            urllib.request.urlretrieve(url, dest)
            os.chmod(dest, 0o755)
            print(f"[elipsie] Installed ElipsiE script '{name}' -> {dest}")
        else:
            os.makedirs(PKG_DIR, exist_ok=True)
            url = f"{REPO_RAW}/{name}.py"
            dest = os.path.join(PKG_DIR, f"{name}.py")
            urllib.request.urlretrieve(url, dest)
            print(f"[elipsie] Installed '{name}' -> {dest}")
    except PermissionError:
        flag = "-e " if is_elipsie else ""
        print(f"[elipsie] Permission denied. Try: sudo elipsie install {flag}{name}")
    except Exception as e:
        print(f"[elipsie] Failed to install '{name}': {e}")

def deinst_pkg(name, is_elipsie=False):
    if is_elipsie and name == "elipsie":
        print("[elipsie] Refusing to remove core 'elipsie' binary.")
        return
    dest = os.path.join(BIN_DIR, name) if is_elipsie else os.path.join(PKG_DIR, f"{name}.py")
    if os.path.exists(dest):
        try:
            os.remove(dest)
            print(f"[elipsie] Deinstalled '{name}'")
        except PermissionError:
            flag = "-e " if is_elipsie else ""
            print(f"[elipsie] Permission denied. Try: sudo elipsie deinst {flag}{name}")
    else:
        print(f"[elipsie] Package '{name}' is not installed.")

def _installed_elipsie_scripts():
    if not os.path.isdir(BIN_DIR):
        return []
    found = []
    for fname in sorted(os.listdir(BIN_DIR)):
        if fname == "elipsie":
            continue
        path = os.path.join(BIN_DIR, fname)
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    if "elipsie" in f.readline():
                        found.append(fname)
            except Exception:
                pass
    return found

def list_pkgs(is_elipsie=False):
    if is_elipsie:
        scripts = _installed_elipsie_scripts()
        if not scripts:
            print("[elipsie] No ElipsiE scripts installed in /usr/local/bin.")
        else:
            print(f"[elipsie] Installed ElipsiE scripts ({BIN_DIR}):")
            for s in scripts:
                print(f"  - {s}")
        return

    if not os.path.isdir(PKG_DIR):
        print("[elipsie] No packages installed.")
        return
    pkgs = sorted(f[:-3] for f in os.listdir(PKG_DIR) if f.endswith(".py"))
    if not pkgs:
        print("[elipsie] No packages installed.")
    else:
        print(f"[elipsie] Installed packages ({PKG_DIR}):")
        for p in pkgs:
            print(f"  - {p}")

def update_pkgs(name=None, is_elipsie=False):
    if name:
        dest = os.path.join(BIN_DIR, name) if is_elipsie else os.path.join(PKG_DIR, f"{name}.py")
        if not os.path.exists(dest):
            print(f"[elipsie] Package '{name}' is not installed.")
            return
        deinst_pkg(name, is_elipsie)
        install_pkg(name, is_elipsie)
        return

    if is_elipsie:
        scripts = _installed_elipsie_scripts()
        if not scripts:
            print("[elipsie] No ElipsiE scripts installed in /usr/local/bin.")
            return
        for s in scripts:
            deinst_pkg(s, True)
            install_pkg(s, True)
        return

    if not os.path.isdir(PKG_DIR):
        print("[elipsie] No packages installed.")
        return
    pkgs = sorted(f[:-3] for f in os.listdir(PKG_DIR) if f.endswith(".py"))
    if not pkgs:
        print("[elipsie] No packages installed.")
        return
    for p in pkgs:
        deinst_pkg(p, False)
        install_pkg(p, False)

class ElipsiE:
    def __init__(self, args=None):
        self.vars = {}
        self.funcs = {}
        self.out_buf = None
        self.extensions = {}
        args = args or []
        self.vars["argc"] = len(args)
        for i, a in enumerate(args, 1):
            self.vars[f"arg{i}"] = parse_lit(a)
        self.load_packages()

    def load_packages(self):
        if not os.path.isdir(PKG_DIR):
            return
        for fname in sorted(os.listdir(PKG_DIR)):
            if fname.endswith(".py"):
                path = os.path.join(PKG_DIR, fname)
                spec = importlib.util.spec_from_file_location(f"elipsie_pkg_{fname[:-3]}", path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "register"):
                    mod.register(self)

    def val(self, expr):
        expr = expr.strip()
        if expr.startswith("val."):
            return self.vars.get(expr[4:], "")
        return parse_lit(expr)

    def cond(self, left, cexpr):
        m = re.match(r"^\[\[\s*(==|!=|<=|>=|<|>)\s*(.+?)\s*\]\]$", cexpr.strip())
        if not m:
            return False
        op, rhs = m.group(1), self.val(m.group(2))
        try:
            return OPS[op](left, rhs)
        except TypeError:
            return OPS[op](str(left), str(rhs))

    def emit(self, text):
        if self.out_buf is not None:
            self.out_buf.append(str(text))
        else:
            print(text)

    def run(self, src):
        for stmt in split_blocks(strip_comments(src)):
            self.step(stmt)

    def step(self, s):
        s = s.strip()
        if not s:
            return

        # 1. Installed ElipsiE Package Extensions
        for prefix, handler in self.extensions.items():
            if s.startswith(prefix):
                handler(self, s)
                return

        # 2. block.info( ... )
        if s.startswith("block.info("):
            inner = re.sub(r"\r?\n\s*\)\s*$", "", re.sub(r"^block\.info\(\s*", "", s))
            for k, v in re.findall(r"val\.([a-zA-Z_]\w*)\(\s*([^)]*?)\s*\)", inner, re.DOTALL):
                self.vars[k] = self.val(v)
            return

        # 3. Prefix math: +1 val.x / -1 val.x
        m = re.match(r"^([+-]\d+)\s+val\.([a-zA-Z_]\w*)$", s)
        if m:
            delta, k = int(m.group(1)), m.group(2)
            cur = self.vars.get(k, 0)
            self.vars[k] = (cur if isinstance(cur, (int, float)) else 0) + delta
            return

        # 4. pr(...)
        if s.startswith("pr(") and s.endswith(")"):
            inner = s[3:-1].strip()
            self.emit(self.val(inner))
            return

        # 5. fn(name ... )
        if s.startswith("fn("):
            m = re.match(r"^fn\(\s*([a-zA-Z_]\w*)\s*\n(.*)\)$", s, re.DOTALL)
            if m:
                self.funcs[m.group(1)] = m.group(2)
            return

        # 6. fn.call(name > for case [[ ... ]] ... or else ... )
        if s.startswith("fn.call("):
            m = re.match(
                r"^fn\.call\(\s*([a-zA-Z_]\w*)\s*>\s*for\s+case\s+(\[\[.*?\]\])\s*(.*?)\s*or\s+else\s*(.*)\)$",
                s,
                re.DOTALL,
            )
            if m:
                fname, cexpr, if_body, else_body = m.groups()
                prev_buf = self.out_buf
                self.out_buf = []
                self.run(self.funcs.get(fname, ""))
                captured = "\n".join(self.out_buf)
                self.out_buf = prev_buf
                res = parse_lit(captured)
                self.run(if_body if self.cond(res, cexpr) else else_body)
            return

        # 7. while( val.x( ) [[ ... ]] ( ... ) or else ( ... ) )
        if s.startswith("while("):
            m = re.match(
                r"^while\(\s*val\.([a-zA-Z_]\w*)\(\s*\)\s*(\[\[.*?\]\])\s*\((.*)\)\s*or\s+else\s*\((.*)\)\s*\)$",
                s,
                re.DOTALL,
            )
            if m:
                k, cexpr, body, else_body = m.groups()
                while self.cond(self.vars.get(k, ""), cexpr):
                    self.run(body)
                self.run(else_body)
                return
            m2 = re.match(
                r"^while\(\s*val\.([a-zA-Z_]\w*)\(\s*\)\s*(\[\[.*?\]\])\s*\((.*)\)\s*\)$",
                s,
                re.DOTALL,
            )
            if m2:
                k, cexpr, body = m2.groups()
                while self.cond(self.vars.get(k, ""), cexpr):
                    self.run(body)
                return
        # 8. for case [[ ... ]] val.x( ... ) or else( ... )
        if s.startswith("for case"):
            m = re.match(
                r"^for\s+case\s+(\[\[.*?\]\])\s*val\.([a-zA-Z_]\w*)\((.*)\)\s*or\s+else\s*\((.*)\)$",
                s,
                re.DOTALL,
            )
            if m:
                cexpr, k, if_body, else_body = m.groups()
                self.run(if_body if self.cond(self.vars.get(k, ""), cexpr) else else_body)
                return

def main():
    if len(sys.argv) < 2:
        print("Usage: elipsie <script> [args...] | -i '<code>' | install [-e] <pkg> | deinst [-e] <pkg> | update [-e] [pkg] | list [-e]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd in ("install", "deinst", "update", "list"):
        rest = sys.argv[2:]
        is_elipsie = False
        if rest and rest[0] in ("-e", "--elipsie"):
            is_elipsie = True
            rest = rest[1:]

        if cmd == "install" and rest:
            install_pkg(rest[0], is_elipsie)
            return
        if cmd == "deinst" and rest:
            deinst_pkg(rest[0], is_elipsie)
            return
        if cmd == "update":
            update_pkgs(rest[0] if rest else None, is_elipsie)
            return
        if cmd == "list":
            list_pkgs(is_elipsie)
            return

    if cmd == "-i":
        code = sys.argv[2] if len(sys.argv) >= 3 else ""
        ElipsiE(sys.argv[3:]).run(code)
        return

    with open(cmd, "r", encoding="utf-8") as f:
        src = f.read()
    if src.startswith("#!"):
        src = src.split("\n", 1)[1] if "\n" in src else ""
    ElipsiE(sys.argv[2:]).run(src)

if __name__ == "__main__":
    main()
