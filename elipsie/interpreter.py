#!/usr/bin/env python3
import os
import re
import sys
import urllib.request

PKG_DIR = "/etc/elipsie/packages"
PLUG_DIR = "/etc/elipsie/packages/plugins"
APP_DIR = "/usr/local/bin"
BASE_URL = "https://raw.githubusercontent.com"


def fetch_file(url, dest, executable=False):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    urllib.request.urlretrieve(url, dest)
    if executable:
        os.chmod(dest, 0o755)


def install_pkg(name, mode="addon"):
    if mode == "plugin":
        url = f"{BASE_URL}/plugins/{name}.py"
        dest = os.path.join(PLUG_DIR, f"{name}.py")
        fetch_file(url, dest, executable=False)
        print(f"Installed plugin '{name}' -> {dest}")
    elif mode == "elipsie":
        url = f"{BASE_URL}/elipsie/{name}"
        dest = os.path.join(APP_DIR, name)
        fetch_file(url, dest, executable=True)
        print(f"Installed ElipsiE app '{name}' -> {dest}")
    else:
        url = f"{BASE_URL}/{name}.py"
        dest = os.path.join(PKG_DIR, f"{name}.py")
        fetch_file(url, dest, executable=False)
        print(f"Installed addon '{name}' -> {dest}")


def deinst_pkg(name, mode="addon"):
    if mode == "plugin":
        dest = os.path.join(PLUG_DIR, f"{name}.py")
    elif mode == "elipsie":
        dest = os.path.join(APP_DIR, name)
    else:
        dest = os.path.join(PKG_DIR, f"{name}.py")

    if os.path.exists(dest):
        os.remove(dest)
        print(f"Removed '{name}' ({dest})")
    else:
        print(f"Not installed: {dest}")


def update_all(mode="all"):
    if mode in ("all", "addon") and os.path.isdir(PKG_DIR):
        for fname in sorted(os.listdir(PKG_DIR)):
            if fname.endswith(".py"):
                install_pkg(fname[:-3], "addon")
    if mode in ("all", "plugin") and os.path.isdir(PLUG_DIR):
        for fname in sorted(os.listdir(PLUG_DIR)):
            if fname.endswith(".py"):
                install_pkg(fname[:-3], "plugin")
    if mode in ("all", "elipsie") and os.path.isdir(APP_DIR):
        for fname in sorted(os.listdir(APP_DIR)):
            fpath = os.path.join(APP_DIR, fname)
            if os.path.isfile(fpath):
                try:
                    with open(fpath, "rb") as f:
                        first_line = f.readline()
                    if b"elipsie" in first_line:
                        install_pkg(fname, "elipsie")
                except Exception:
                    pass


class ElipsiE:
    def __init__(self, script_args=None):
        self.vars = {}
        self.fns = {}
        self.extensions = {}
        script_args = script_args or []
        self.vars["argc"] = len(script_args)
        for idx, arg in enumerate(script_args, start=1):
            self.vars[f"arg{idx}"] = arg
        self.load_addons()

    def load_addons(self):
        for folder in (PKG_DIR, PLUG_DIR):
            if not os.path.isdir(folder):
                continue
            for fname in sorted(os.listdir(folder)):
                if fname.endswith(".py"):
                    path = os.path.join(folder, fname)
                    ns = {}
                    with open(path, "r", encoding="utf-8") as f:
                        exec(f.read(), ns)
                    if "register" in ns:
                        ns["register"](self)

    def emit(self, text):
        print(text)

    def val(self, expr):
        expr = expr.strip()
        if (expr.startswith("'") and expr.endswith("'")) or (
            expr.startswith('"') and expr.endswith('"')
        ):
            return expr[1:-1]
        if expr.startswith("val."):
            return self.vars.get(expr[4:], "")
        try:
            if "." in expr:
                return float(expr)
            return int(expr)
        except ValueError:
            return expr

    def eval_cond(self, op, lhs, rhs):
        a = self.val(lhs)
        b = self.val(rhs)
        try:
            fa, fb = float(a), float(b)
            if op == "==":
                return fa == fb
            if op == "!=":
                return fa != fb
            if op == "<":
                return fa < fb
            if op == ">":
                return fa > fb
            if op == "<=":
                return fa <= fb
            if op == ">=":
                return fa >= fb
        except (ValueError, TypeError):
            sa, sb = str(a), str(b)
            if op == "==":
                return sa == sb
            if op == "!=":
                return sa != sb
            if op == "<":
                return sa < sb
            if op == ">":
                return sa > sb
            if op == "<=":
                return sa <= sb
            if op == ">=":
                return sa >= sb
        return False

    def ensure_dependencies(self, block_body):
        reloaded = False
        for raw in block_body.splitlines():
            dep = raw.strip()
            if not dep or dep.startswith("/*"):
                continue
            if dep.startswith("plugins/"):
                pname = dep.split("/", 1)[1]
                if not os.path.exists(os.path.join(PLUG_DIR, f"{pname}.py")):
                    install_pkg(pname, "plugin")
                    reloaded = True
            else:
                if not os.path.exists(os.path.join(PKG_DIR, f"{dep}.py")):
                    install_pkg(dep, "addon")
                    reloaded = True
        if reloaded:
            self.load_addons()

    def split_statements(self, code):
        code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
        stmts = []
        buf = []
        depth = 0
        in_quote = None
        i = 0
        while i < len(code):
            ch = code[i]
            if in_quote:
                buf.append(ch)
                if ch == "\\" and i + 1 < len(code):
                    i += 1
                    buf.append(code[i])
                elif ch == in_quote:
                    in_quote = None
            else:
                if ch in ("'", '"'):
                    in_quote = ch
                    buf.append(ch)
                elif ch == "(":
                    depth += 1
                    buf.append(ch)
                elif ch == ")":
                    depth = max(0, depth - 1)
                    buf.append(ch)
                elif ch == "\n" and depth == 0:
                    line = "".join(buf).strip()
                    if line:
                        stmts.append(line)
                    buf = []
                else:
                    buf.append(ch)
            i += 1
        tail = "".join(buf).strip()
        if tail:
            stmts.append(tail)
        return stmts

    def run(self, code):
        for stmt in self.split_statements(code):
            self.exec_stmt(stmt)

    def exec_stmt(self, stmt):
        stmt = stmt.strip()
        if not stmt or stmt.startswith("#!"):
            return

        if stmt.startswith("block.dependencies(") and stmt.endswith(")"):
            self.ensure_dependencies(stmt[len("block.dependencies(") : -1])
            return

        if stmt.startswith("block.info(") and stmt.endswith(")"):
            inner = stmt[len("block.info(") : -1]
            for line in self.split_statements(inner):
                m = re.match(r"^val\.([A-Za-z0-9_]+)\((.*)\)$", line, re.DOTALL)
                if m:
                    self.vars[m.group(1)] = self.val(m.group(2))
            return

        if stmt.startswith("pr(") and stmt.endswith(")"):
            self.emit(self.val(stmt[3:-1]))
            return

        m_math = re.match(r"^([+-])(\d+(?:\.\d+)?)\s+val\.([A-Za-z0-9_]+)$", stmt)
        if m_math:
            sign, num_s, var_name = m_math.groups()
            num = float(num_s) if "." in num_s else int(num_s)
            cur = self.vars.get(var_name, 0)
            try:
                cur = float(cur) if isinstance(cur, str) and "." in cur else int(cur)
            except (ValueError, TypeError):
                cur = 0
            self.vars[var_name] = cur + num if sign == "+" else cur - num
            return

        m_case = re.match(
            r"^for case \[\[\s*(==|!=|<=|>=|<|>)\s*(.*?)\s*\]\]\s*(val\.[A-Za-z0-9_]+)\((.*)\)\s*or else\((.*)\)$",
            stmt,
            re.DOTALL,
        )
        if m_case:
            op, rhs, lhs, true_body, false_body = m_case.groups()
            if self.eval_cond(op, lhs, rhs):
                self.run(true_body)
            else:
                self.run(false_body)
            return

        m_while = re.match(
            r"^while\(\s*(val\.[A-Za-z0-9_]+)\(\s*\)\s*\[\[\s*(==|!=|<=|>=|<|>)\s*(.*?)\s*\]\]\s*\((.*)\)\s*or else\s*\((.*)\)\s*\)$",
            stmt,
            re.DOTALL,
        )
        if m_while:
            lhs, op, rhs, loop_body, exit_body = m_while.groups()
            while self.eval_cond(op, lhs, rhs):
                self.run(loop_body)
            self.run(exit_body)
            return

        for prefix, fn in self.extensions.items():
            if stmt.startswith(prefix):
                fn(self, stmt)
                return


def parse_mode_and_name(args):
    if len(args) >= 2 and args[0] in ("-p", "--plugin"):
        return "plugin", args[1]
    if len(args) >= 2 and args[0] in ("-e", "--elipsie"):
        return "elipsie", args[1]
    return "addon", args[0]


def main():
    args = sys.argv[1:]
    if not args:
        print("ElipsiE (U+2026) | Usage: elipsie <script> | -i <code> | install/update/deinst [-p|-e] <name>")
        return

    cmd = args[0]
    if cmd == "-i" and len(args) >= 2:
        interp = ElipsiE(args[2:])
        interp.run(args[1])
        return

    if cmd == "install" and len(args) >= 2:
        mode, name = parse_mode_and_name(args[1:])
        install_pkg(name, mode)
        return

    if cmd == "deinst" and len(args) >= 2:
        mode, name = parse_mode_and_name(args[1:])
        deinst_pkg(name, mode)
        return
    if cmd == "update":
        if len(args) == 1:
            update_all("all")
        elif args[1] in ("-p", "--plugin"):
            if len(args) >= 3:
                install_pkg(args[2], "plugin")
            else:
                update_all("plugin")
        elif args[1] in ("-e", "--elipsie"):
            if len(args) >= 3:
                install_pkg(args[2], "elipsie")
            else:
                update_all("elipsie")
        else:
            install_pkg(args[1], "addon")
        return

    script_path = args[0]
    with open(script_path, "r", encoding="utf-8") as f:
        code = f.read()
    interp = ElipsiE(args[1:])
    interp.run(code)


if __name__ == "__main__":
    main()
