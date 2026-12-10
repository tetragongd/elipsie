import sys
import os
import importlib

_orig_path = list(sys.path)
sys.path = [p for p in sys.path if ".elipsie/packages" not in p]
_curses = importlib.import_module("curses")
sys.path = _orig_path

_scr = None
_cy = 0
_cx = 0
_top = 0

def _to_int(v, default=0):
    try:
        return int(v)
    except (ValueError, TypeError):
        return default

def _parse_args(interp, stmt, prefix):
    inner = stmt[len(prefix):-1].strip()
    if not inner:
        return []
    return [interp.val(p.strip()) for p in inner.split(",")]

def start(interp, stmt):
    global _scr
    _scr = _curses.initscr()
    _curses.noecho()
    _curses.cbreak()
    _curses.raw()
    _scr.keypad(True)

def stop(interp, stmt):
    global _scr
    if _scr is not None:
        _curses.nocbreak()
        _scr.keypad(False)
        _curses.echo()
        _curses.endwin()
        _scr = None

def clear(interp, stmt):
    if _scr:
        _scr.clear()

def refresh(interp, stmt):
    if _scr:
        _scr.refresh()

def size(interp, stmt):
    if _scr:
        h, w = _scr.getmaxyx()
        interp.vars["rows"] = h
        interp.vars["cols"] = w

def draw(interp, stmt):
    args = _parse_args(interp, stmt, "curses.draw(")
    if _scr and len(args) >= 3:
        y, x, text = _to_int(args[0]), _to_int(args[1]), str(args[2])
        h, w = _scr.getmaxyx()
        if 0 <= y < h and 0 <= x < w:
            _scr.addstr(y, x, text[:max(0, w - x - 1)])

def bar(interp, stmt):
    args = _parse_args(interp, stmt, "curses.bar(")
    if _scr and len(args) >= 2:
        y, text = _to_int(args[0]), str(args[1])
        h, w = _scr.getmaxyx()
        if 0 <= y < h:
            _scr.attron(_curses.A_REVERSE)
            _scr.addstr(y, 0, text.ljust(w - 1)[:w - 1])
            _scr.attroff(_curses.A_REVERSE)

def cursor(interp, stmt):
    args = _parse_args(interp, stmt, "curses.cursor(")
    if _scr and len(args) >= 2:
        h, w = _scr.getmaxyx()
        _scr.move(max(0, min(_to_int(args[0]), h - 1)), max(0, min(_to_int(args[1]), w - 1)))

def key(interp, stmt):
    if not _scr:
        return
    ch = _scr.getch()
    special = {
        24: "CTRL_X",
        19: "CTRL_S",
        10: "ENTER",
        13: "ENTER",
        _curses.KEY_ENTER: "ENTER",
        8: "BACKSPACE",
        127: "BACKSPACE",
        _curses.KEY_BACKSPACE: "BACKSPACE",
        _curses.KEY_UP: "UP",
        _curses.KEY_DOWN: "DOWN",
        _curses.KEY_LEFT: "LEFT",
        _curses.KEY_RIGHT: "RIGHT",
    }
    if ch in special:
        interp.vars["key"] = special[ch]
    elif 32 <= ch <= 126:
        interp.vars["key"] = chr(ch)
    else:
        interp.vars["key"] = ""

def read_file(interp, stmt):
    global _cy, _cx, _top
    inner = stmt[len("curses.read("):-1].strip()
    path = str(interp.val(inner))
    _cy, _cx, _top = 0, 0, 0
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            interp.vars["text"] = f.read()
    else:
        interp.vars["text"] = ""

def write_file(interp, stmt):
    inner = stmt[len("curses.write("):-1].strip()
    path = str(interp.val(inner))
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(interp.vars.get("text", "")))

def edit_render(interp, stmt):
    global _top
    if not _scr:
        return
    h, w = _scr.getmaxyx()
    max_rows = max(1, h - 3)
    lines = str(interp.vars.get("text", "")).split("\n")
    if _cy < _top:
        _top = _cy
    elif _cy >= _top + max_rows:
        _top = _cy - max_rows + 1
    for r in range(max_rows):
        idx = _top + r
        if idx < len(lines):
            _scr.addstr(r + 1, 0, lines[idx][:w - 1])
    interp.vars["cy"] = min(_cy - _top + 1, h - 3)
    interp.vars["cx"] = min(_cx, w - 1)
    interp.vars["status_y"] = h - 2
    interp.vars["footer_y"] = h - 1

def edit_key(interp, stmt):
    global _cy, _cx
    lines = str(interp.vars.get("text", "")).split("\n")
    k = str(interp.vars.get("key", ""))
    if k == "UP" and _cy > 0:
        _cy -= 1
        _cx = min(_cx, len(lines[_cy]))
    elif k == "DOWN" and _cy < len(lines) - 1:
        _cy += 1
        _cx = min(_cx, len(lines[_cy]))
    elif k == "LEFT":
        if _cx > 0:
            _cx -= 1
        elif _cy > 0:
            _cy -= 1
            _cx = len(lines[_cy])
    elif k == "RIGHT":
        if _cx < len(lines[_cy]):
            _cx += 1
        elif _cy < len(lines) - 1:
            _cy += 1
            _cx = 0
    elif k == "ENTER":
        rest = lines[_cy][_cx:]
        lines[_cy] = lines[_cy][:_cx]
        lines.insert(_cy + 1, rest)
        _cy += 1
        _cx = 0
    elif k == "BACKSPACE":
        if _cx > 0:
            lines[_cy] = lines[_cy][:_cx - 1] + lines[_cy][_cx:]
            _cx -= 1
        elif _cy > 0:
            prev_len = len(lines[_cy - 1])
            lines[_cy - 1] += lines[_cy]
            lines.pop(_cy)
            _cy -= 1
            _cx = prev_len
    elif len(k) == 1:
        lines[_cy] = lines[_cy][:_cx] + k + lines[_cy][_cx:]
        _cx += 1
    interp.vars["text"] = "\n".join(lines)

def register(interp):
    interp.extensions["curses.start("] = start
    interp.extensions["curses.stop("] = stop
    interp.extensions["curses.clear("] = clear
    interp.extensions["curses.refresh("] = refresh
    interp.extensions["curses.size("] = size
    interp.extensions["curses.draw("] = draw
    interp.extensions["curses.bar("] = bar
    interp.extensions["curses.cursor("] = cursor
    interp.extensions["curses.key("] = key
    interp.extensions["curses.read("] = read_file
    interp.extensions["curses.write("] = write_file
    interp.extensions["curses.render("] = edit_render
    interp.extensions["curses.edit("] = edit_key
import sys
import os
import importlib

_orig_path = list(sys.path)
sys.path = [p for p in sys.path if ".elipsie/packages" not in p]
_curses = importlib.import_module("curses")
sys.path = _orig_path

_scr = None
_cy = 0
_cx = 0
_top = 0

def _parse_args(interp, stmt, prefix):
    inner = stmt[len(prefix):-1].strip()
    if not inner:
        return []
    return [interp.val(p.strip()) for p in inner.split(",")]

def start(interp, stmt):
    global _scr
    _scr = _curses.initscr()
    _curses.noecho()
    _curses.cbreak()
    _curses.raw()
    _scr.keypad(True)

def stop(interp, stmt):
    global _scr
    if _scr is not None:
        _curses.nocbreak()
        _scr.keypad(False)
        _curses.echo()
        _curses.endwin()
        _scr = None

def clear(interp, stmt):
    if _scr:
        _scr.clear()

def refresh(interp, stmt):
    if _scr:
        _scr.refresh()

def size(interp, stmt):
    if _scr:
        h, w = _scr.getmaxyx()
        interp.vars["rows"] = h
        interp.vars["cols"] = w

def draw(interp, stmt):
    args = _parse_args(interp, stmt, "curses.draw(")
    if _scr and len(args) >= 3:
        y, x, text = int(args[0]), int(args[1]), str(args[2])
        h, w = _scr.getmaxyx()
        if 0 <= y < h and 0 <= x < w:
            _scr.addstr(y, x, text[:max(0, w - x - 1)])

def bar(interp, stmt):
    args = _parse_args(interp, stmt, "curses.bar(")
    if _scr and len(args) >= 2:
        y, text = int(args[0]), str(args[1])
        h, w = _scr.getmaxyx()
        if 0 <= y < h:
            _scr.attron(_curses.A_REVERSE)
            _scr.addstr(y, 0, text.ljust(w - 1)[:w - 1])
            _scr.attroff(_curses.A_REVERSE)

def cursor(interp, stmt):
    args = _parse_args(interp, stmt, "curses.cursor(")
    if _scr and len(args) >= 2:
        h, w = _scr.getmaxyx()
        _scr.move(max(0, min(int(args[0]), h - 1)), max(0, min(int(args[1]), w - 1)))

def key(interp, stmt):
    if not _scr:
        return
    ch = _scr.getch()
    special = {
        24: "CTRL_X",
        19: "CTRL_S",
        10: "ENTER",
        13: "ENTER",
        _curses.KEY_ENTER: "ENTER",
        8: "BACKSPACE",
        127: "BACKSPACE",
        _curses.KEY_BACKSPACE: "BACKSPACE",
        _curses.KEY_UP: "UP",
        _curses.KEY_DOWN: "DOWN",
        _curses.KEY_LEFT: "LEFT",
        _curses.KEY_RIGHT: "RIGHT",
    }
    if ch in special:
        interp.vars["key"] = special[ch]
    elif 32 <= ch <= 126:
        interp.vars["key"] = chr(ch)
    else:
        interp.vars["key"] = ""

def read_file(interp, stmt):
    global _cy, _cx, _top
    inner = stmt[len("curses.read("):-1].strip()
    path = str(interp.val(inner))
    _cy, _cx, _top = 0, 0, 0
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            interp.vars["text"] = f.read()
    else:
        interp.vars["text"] = ""

def write_file(interp, stmt):
    inner = stmt[len("curses.write("):-1].strip()
    path = str(interp.val(inner))
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(interp.vars.get("text", "")))

def edit_render(interp, stmt):
    global _top
    if not _scr:
        return
    h, w = _scr.getmaxyx()
    max_rows = max(1, h - 3)
    lines = str(interp.vars.get("text", "")).split("\n")
    if _cy < _top:
        _top = _cy
    elif _cy >= _top + max_rows:
        _top = _cy - max_rows + 1
    for r in range(max_rows):
        idx = _top + r
        if idx < len(lines):
            _scr.addstr(r + 1, 0, lines[idx][:w - 1])
    interp.vars["cy"] = min(_cy - _top + 1, h - 3)
    interp.vars["cx"] = min(_cx, w - 1)
    interp.vars["status_y"] = h - 2
    interp.vars["footer_y"] = h - 1

def edit_key(interp, stmt):
    global _cy, _cx
    lines = str(interp.vars.get("text", "")).split("\n")
    k = str(interp.vars.get("key", ""))
    if k == "UP" and _cy > 0:
        _cy -= 1
        _cx = min(_cx, len(lines[_cy]))
    elif k == "DOWN" and _cy < len(lines) - 1:
        _cy += 1
        _cx = min(_cx, len(lines[_cy]))
    elif k == "LEFT":
        if _cx > 0:
            _cx -= 1
        elif _cy > 0:
            _cy -= 1
            _cx = len(lines[_cy])
    elif k == "RIGHT":
        if _cx < len(lines[_cy]):
            _cx += 1
        elif _cy < len(lines) - 1:
            _cy += 1
            _cx = 0
    elif k == "ENTER":
        rest = lines[_cy][_cx:]
        lines[_cy] = lines[_cy][:_cx]
        lines.insert(_cy + 1, rest)
        _cy += 1
        _cx = 0
    elif k == "BACKSPACE":
        if _cx > 0:
            lines[_cy] = lines[_cy][:_cx - 1] + lines[_cy][_cx:]
            _cx -= 1
        elif _cy > 0:
            prev_len = len(lines[_cy - 1])
            lines[_cy - 1] += lines[_cy]
            lines.pop(_cy)
            _cy -= 1
            _cx = prev_len
    elif len(k) == 1:
        lines[_cy] = lines[_cy][:_cx] + k + lines[_cy][_cx:]
        _cx += 1
    interp.vars["text"] = "\n".join(lines)

def register(interp):
    interp.extensions["curses.start("] = start
    interp.extensions["curses.stop("] = stop
    interp.extensions["curses.clear("] = clear
    interp.extensions["curses.refresh("] = refresh
    interp.extensions["curses.size("] = size
    interp.extensions["curses.draw("] = draw
    interp.extensions["curses.bar("] = bar
    interp.extensions["curses.cursor("] = cursor
    interp.extensions["curses.key("] = key
    interp.extensions["curses.read("] = read_file
    interp.extensions["curses.write("] = write_file
    interp.extensions["curses.render("] = edit_render
    interp.extensions["curses.edit("] = edit_key
import sys
import importlib

# Load Python's stdlib curses without colliding with packages/curses.py
_orig_path = list(sys.path)
sys.path = [p for p in sys.path if ".elipsie/packages" not in p]
_curses = importlib.import_module("curses")
sys.path = _orig_path

_scr = None

def _parse_args(interp, stmt, prefix):
    inner = stmt[len(prefix):-1].strip()
    if not inner:
        return []
    return [interp.val(p.strip()) for p in inner.split(",")]

def start(interp, stmt):
    global _scr
    _scr = _curses.initscr()
    _curses.noecho()
    _curses.cbreak()
    _curses.raw()
    _scr.keypad(True)

def stop(interp, stmt):
    global _scr
    if _scr is not None:
        _curses.nocbreak()
        _scr.keypad(False)
        _curses.echo()
        _curses.endwin()
        _scr = None

def clear(interp, stmt):
    if _scr:
        _scr.clear()

def refresh(interp, stmt):
    if _scr:
        _scr.refresh()

def size(interp, stmt):
    if _scr:
        h, w = _scr.getmaxyx()
        interp.vars["rows"] = h
        interp.vars["cols"] = w

def draw(interp, stmt):
    # curses.draw(y, x, text)
    args = _parse_args(interp, stmt, "curses.draw(")
    if _scr and len(args) >= 3:
        y, x, text = int(args[0]), int(args[1]), str(args[2])
        h, w = _scr.getmaxyx()
        if 0 <= y < h and 0 <= x < w:
            _scr.addstr(y, x, text[:max(0, w - x - 1)])

def bar(interp, stmt):
    # curses.bar(y, text) -> full-width inverted header/footer bar
    args = _parse_args(interp, stmt, "curses.bar(")
    if _scr and len(args) >= 2:
        y, text = int(args[0]), str(args[1])
        h, w = _scr.getmaxyx()
        if 0 <= y < h:
            _scr.attron(_curses.A_REVERSE)
            _scr.addstr(y, 0, text.ljust(w - 1)[:w - 1])
            _scr.attroff(_curses.A_REVERSE)

def cursor(interp, stmt):
    # curses.cursor(y, x)
    args = _parse_args(interp, stmt, "curses.cursor(")
    if _scr and len(args) >= 2:
        h, w = _scr.getmaxyx()
        _scr.move(max(0, min(int(args[0]), h - 1)), max(0, min(int(args[1]), w - 1)))

def key(interp, stmt):
    # Stores pressed key name/char into val.key
    if not _scr:
        return
    ch = _scr.getch()
    special = {
        24: "CTRL_X",
        19: "CTRL_S",
        10: "ENTER",
        13: "ENTER",
        _curses.KEY_ENTER: "ENTER",
        8: "BACKSPACE",
        127: "BACKSPACE",
        _curses.KEY_BACKSPACE: "BACKSPACE",
        _curses.KEY_UP: "UP",
        _curses.KEY_DOWN: "DOWN",
        _curses.KEY_LEFT: "LEFT",
        _curses.KEY_RIGHT: "RIGHT",
    }
    if ch in special:
        interp.vars["key"] = special[ch]
    elif 32 <= ch <= 126:
        interp.vars["key"] = chr(ch)
    else:
        interp.vars["key"] = ""

def register(interp):
    interp.extensions["curses.start("] = start
    interp.extensions["curses.stop("] = stop
    interp.extensions["curses.clear("] = clear
    interp.extensions["curses.refresh("] = refresh
    interp.extensions["curses.size("] = size
    interp.extensions["curses.draw("] = draw
    interp.extensions["curses.bar("] = bar
    interp.extensions["curses.cursor("] = cursor
    interp.extensions["curses.key("] = key
