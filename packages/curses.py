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
