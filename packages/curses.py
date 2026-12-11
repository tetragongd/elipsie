import curses

_scr = None
_lines = [""]
_cx = 0
_cy = 0
_offset = 0

def start(interp, stmt):
    global _scr, _lines, _cx, _cy, _offset
    _scr = curses.initscr()
    curses.raw()
    curses.noecho()
    _scr.keypad(True)
    _lines = [""]
    _cx = 0
    _cy = 0
    _offset = 0

def stop(interp, stmt):
    global _scr
    if _scr:
        _scr.keypad(False)
        curses.noraw()
        curses.echo()
        curses.endwin()
        _scr = None

def clear(interp, stmt):
    if _scr:
        _scr.erase()

def refresh(interp, stmt):
    if _scr:
        _scr.refresh()

def bar(interp, stmt):
    if not _scr:
        return
    inner = stmt[len("curses.bar("):-1].strip()
    parts = inner.split(",", 1)
    y = int(interp.val(parts[0]))
    txt = str(interp.val(parts[1])) if len(parts) > 1 else ""
    h, w = _scr.getmaxyx()
    if 0 <= y < h:
        _scr.attron(curses.A_REVERSE)
        _scr.addnstr(y, 0, txt.ljust(w - 1), w - 1)
        _scr.attroff(curses.A_REVERSE)

def draw(interp, stmt):
    if not _scr:
        return
    inner = stmt[len("curses.draw("):-1].strip()
    parts = inner.split(",", 2)
    y = int(interp.val(parts[0]))
    x = int(interp.val(parts[1]))
    txt = str(interp.val(parts[2])) if len(parts) > 2 else ""
    h, w = _scr.getmaxyx()
    if 0 <= y < h and 0 <= x < w - 1:
        _scr.addnstr(y, x, txt, w - 1 - x)

def cursor(interp, stmt):
    if not _scr:
        return
    inner = stmt[len("curses.cursor("):-1].strip()
    parts = inner.split(",", 1)
    y = int(interp.val(parts[0]))
    x = int(interp.val(parts[1]))
    h, w = _scr.getmaxyx()
    _scr.move(max(0, min(y, h - 1)), max(0, min(x, w - 1)))

def set_timeout(interp, stmt):
    if not _scr:
        return
    inner = stmt[len("curses.timeout("):-1].strip()
    ms = int(interp.val(inner) or 100)
    _scr.timeout(ms)

def check_hit(interp, stmt):
    inner = stmt[len("curses.hit("):-1].strip()
    parts = [p.strip() for p in inner.split(",")]
    if len(parts) < 3:
        interp.vars["hit"] = 0
        return
    bx = int(interp.val(parts[0]) or 0)
    px = int(interp.val(parts[1]) or 0)
    pw = int(interp.val(parts[2]) or 7)
    interp.vars["hit"] = 1 if (px <= bx < px + pw) else 0

def read_key(interp, stmt):
    if not _scr:
        interp.vars["key"] = ""
        return
    ch = _scr.getch()
    if ch == -1:
        interp.vars["key"] = ""
    elif ch == 19:
        interp.vars["key"] = "CTRL_S"
    elif ch == 24:
        interp.vars["key"] = "CTRL_X"
    elif ch == 27:
        interp.vars["key"] = "ESC"
    elif ch in (10, 13, curses.KEY_ENTER):
        interp.vars["key"] = "ENTER"
    elif ch in (curses.KEY_BACKSPACE, 127, 8):
        interp.vars["key"] = "BACKSPACE"
    elif ch == curses.KEY_UP:
        interp.vars["key"] = "UP"
    elif ch == curses.KEY_DOWN:
        interp.vars["key"] = "DOWN"
    elif ch == curses.KEY_LEFT:
        interp.vars["key"] = "LEFT"
    elif ch == curses.KEY_RIGHT:
        interp.vars["key"] = "RIGHT"
    elif 32 <= ch <= 126:
        interp.vars["key"] = chr(ch)
    else:
        interp.vars["key"] = ""

def render_buf(interp, stmt):
    global _offset
    if not _scr:
        return
    inner = stmt[len("curses.render("):-1].strip()
    parts = [p.strip() for p in inner.split(",")]
    top = int(interp.val(parts[0])) if len(parts) > 0 and parts[0] else 1
    bot = int(interp.val(parts[1])) if len(parts) > 1 and parts[1] else 2
    h, w = _scr.getmaxyx()
    rows = max(1, h - top - bot)

    if _cy < _offset:
        _offset = _cy
    if _cy >= _offset + rows:
        _offset = _cy - rows + 1

    for i in range(rows):
        idx = _offset + i
        if idx < len(_lines):
            _scr.addnstr(top + i, 0, _lines[idx], w - 1)

    sy = min(max(top, top + (_cy - _offset)), h - 1)
    sx = min(max(0, _cx), w - 1)
    _scr.move(sy, sx)

def edit_buf(interp, stmt):
    global _lines, _cx, _cy
    k = str(interp.vars.get("key", ""))
    if k == "LEFT":
        if _cx > 0:
            _cx -= 1
        elif _cy > 0:
            _cy -= 1
            _cx = len(_lines[_cy])
    elif k == "RIGHT":
        if _cx < len(_lines[_cy]):
            _cx += 1
        elif _cy + 1 < len(_lines):
            _cy += 1
            _cx = 0
    elif k == "UP":
        if _cy > 0:
            _cy -= 1
            _cx = min(_cx, len(_lines[_cy]))
    elif k == "DOWN":
        if _cy + 1 < len(_lines):
            _cy += 1
            _cx = min(_cx, len(_lines[_cy]))
    elif k == "ENTER":
        line = _lines[_cy]
        _lines[_cy] = line[:_cx]
        _lines.insert(_cy + 1, line[_cx:])
        _cy += 1
        _cx = 0
    elif k == "BACKSPACE":
        if _cx > 0:
            line = _lines[_cy]
            _lines[_cy] = line[:_cx - 1] + line[_cx:]
            _cx -= 1
        elif _cy > 0:
            prev = _lines[_cy - 1]
            curr = _lines.pop(_cy)
            _cx = len(prev)
            _lines[_cy - 1] = prev + curr
            _cy -= 1
    elif len(k) == 1:
        line = _lines[_cy]
        _lines[_cy] = line[:_cx] + k + line[_cx:]
        _cx += 1

def read_file(interp, stmt):
    global _lines, _cx, _cy, _offset
    inner = stmt[len("curses.read("):-1].strip()
    path = str(interp.val(inner)).strip()
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            data = f.read()
        _lines = data.splitlines() or [""]
        interp.vars["text"] = data
    except FileNotFoundError:
        _lines = [""]
        interp.vars["text"] = ""
    _cx = 0
    _cy = 0
    _offset = 0

def write_file(interp, stmt):
    inner = stmt[len("curses.write("):-1].strip()
    path = str(interp.val(inner)).strip()
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(_lines) + "\n")

def register(interp):
    interp.extensions["curses.start("] = start
    interp.extensions["curses.stop("] = stop
    interp.extensions["curses.clear("] = clear
    interp.extensions["curses.refresh("] = refresh
    interp.extensions["curses.bar("] = bar
    interp.extensions["curses.draw("] = draw
    interp.extensions["curses.cursor("] = cursor
    interp.extensions["curses.timeout("] = set_timeout
    interp.extensions["curses.hit("] = check_hit
    interp.extensions["curses.key("] = read_key
    interp.extensions["curses.render("] = render_buf
    interp.extensions["curses.edit("] = edit_buf
    interp.extensions["curses.read("] = read_file
    interp.extensions["curses.write("] = write_file
