#!/usr/bin/env python3
import sys
import re
import operator

OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq, "!=": operator.ne}

def strip_comments(text):
    return re.sub(r"/\*.*?\*/", "\n", text, flags=re.DOTALL)

def parse_lit(tok):
    tok = tok.strip()
    if (tok.startswith("'") and tok.endswith("'")) or (tok.startswith('"') and tok.endswith('"')):
        return tok[1:-1]
    try:
        return int(tok)
    except ValueError:
        try:
            return float(tok)
        except ValueError:
            return tok

def grab_parens(text, start_idx):
    open_pos = text.find("(", start_idx)
    if open_pos == -1:
        raise SyntaxError(f"ElipsiE Error: Expected '(' in:\n{text}")
    depth, q = 0, None
    for i in range(open_pos, len(text)):
        ch = text[i]
        if q:
            q = None if ch == q else q
        elif ch in ("'", '"'):
            q = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[open_pos + 1:i], i + 1
    raise SyntaxError(f"ElipsiE Error: Unclosed '(' in:\n{text}")

class ElipsiE:
    def __init__(self, cli_args=None):
        self.vars = {}
        self.funcs = {}
        self.cap = []
        cli_args = cli_args or []
        self.vars["argc"] = len(cli_args)
        for idx, item in enumerate(cli_args, start=1):
            self.vars[f"arg{idx}"] = parse_lit(item)

    def emit(self, text):
        if self.cap:
            self.cap[-1].append(str(text))
        else:
            print(text)

    def val(self, expr):
        expr = expr.strip()
        if expr.startswith("val."):
            return self.vars.get(expr[4:].strip(), "")
        return parse_lit(expr)

    def cond(self, lhs, cstr):
        m = re.match(r"^\[\[\s*(<=|>=|==|!=|<|>)\s*(.+?)\s*\]\]$", cstr.strip())
        op, rhs = m.groups()
        rval = self.val(rhs)
        try:
            return OPS[op](float(lhs), float(rval))
        except (ValueError, TypeError):
            return OPS[op](str(lhs), str(rval))

    def split(self, text):
        stmts, buf, depth, q = [], [], 0, None
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#!"):
                continue
            if re.match(r"^(\)\s*)+$", line) and depth - line.count(")") <= 0:
                buf.append(line)
                stmts.append("\n".join(buf))
                buf, depth = [], 0
                continue
            buf.append(raw)
            for ch in line:
                if q:
                    q = None if ch == q else q
                elif ch in ("'", '"'):
                    q = ch
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
            if depth <= 0:
                stmts.append("\n".join(buf))
                buf, depth = [], 0
        if buf:
            stmts.append("\n".join(buf))
        return stmts

    def run(self, body):
        for s in self.split(body):
            self.step(s.strip())

    def step(self, s):
        if not s:
            return
        if s.startswith("block.info("):
            inner = re.sub(r"\r?\n\s*\)\s*$", "", re.sub(r"^block\.info\(\s*", "", s))
            for k, v in re.findall(r"val\.([a-zA-Z_]\w*)\(\s*([^)]*?)\s*\)", inner, re.DOTALL):
                self.vars[k] = parse_lit(v)
        elif s.startswith("fn("):
            lines = self._unwrap(s, "fn(").strip().splitlines()
            self.funcs[lines[0].strip()] = "\n".join(lines[1:])
        elif s.startswith("fn.call("):
            fn, rest = re.match(r"^([a-zA-Z_]\w*)\s*>\s*(.*)$", self._unwrap(s, "fn.call(").strip(), re.DOTALL).groups()
            self.cap.append([])
            self.run(self.funcs[fn])
            out = "\n".join(self.cap.pop())
            cstr, t_br, f_br = re.match(r"^for\s+case\s*(\[\[.*?\]\])\s*(.*?)\s*or\s+else\s*(.*)$", rest.strip(), re.DOTALL).groups()
            self.run(t_br if self.cond(out, cstr) else f_br)
        elif s.startswith("for case"):
            m = re.match(r"^for\s+case\s*(\[\[.*?\]\])\s*val\.([a-zA-Z_]\w*)", s, re.DOTALL)
            cstr, vname = m.groups()
            t_br, pos = grab_parens(s, m.end())
            rest = s[pos:].lstrip()
            if rest.startswith("or else"):
                f_br, _ = grab_parens(rest, len("or else"))
            else:
                f_br = ""
            self.run(t_br if self.cond(self.vars.get(vname, ""), cstr) else f_br)
        elif s.startswith("while("):
            inner = self._unwrap(s, "while(").strip()
            m = re.match(r"^val\.([a-zA-Z_]\w*)\(\s*\)\s*(\[\[.*?\]\])", inner, re.DOTALL)
            vname, cstr = m.groups()
            l_br, pos = grab_parens(inner, m.end())
            rest = inner[pos:].lstrip()
            e_br, _ = grab_parens(rest, len("or else")) if rest.startswith("or else") else ("", 0)
            ran = False
            while self.cond(self.vars.get(vname), cstr):
                ran = True
                self.run(l_br)
            if not ran:
                self.run(e_br)
        elif re.match(r"^([+-]\d+(?:\.\d+)?)\s+val\.([a-zA-Z_]\w*)$", s):
            d, k = re.match(r"^([+-]\d+(?:\.\d+)?)\s+val\.([a-zA-Z_]\w*)$", s).groups()
            self.vars[k] += float(d) if "." in d else int(d)
        elif s.startswith("pr(") and s.endswith(")"):
            arg = s[3:-1].strip()
            if (arg.startswith("'") and arg.endswith("'")) or (arg.startswith('"') and arg.endswith('"')):
                self.emit(arg[1:-1])
            elif arg.startswith("val."):
                self.emit(self.val(arg))
            elif arg in self.funcs:
                self.run(self.funcs[arg])
            else:
                self.emit(arg)
        else:
            raise SyntaxError(f"ElipsiE Error: {s}")

    def _unwrap(self, s, prefix):
        text = s[len(prefix):].rstrip()
        if text.endswith(")"):
            text = text[:-1].rstrip()
        return text

def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "-i":
        code, args = sys.argv[2], sys.argv[3:]
    elif len(sys.argv) >= 2 and sys.argv[1] != "-i":
        with open(sys.argv[1], encoding="utf-8") as f:
            code = f.read()
        args = sys.argv[2:]
    else:
        sys.exit("Usage: elipsie <file> [args...] | elipsie -i <code> [args...]")
    ElipsiE(args).run(strip_comments(code))

if __name__ == "__main__":
    main()

