import curses

_stdscr = None
_buttons = []
_checkboxes = []


def _clean_str(interp, raw):
    s = str(interp.val(raw)).strip()
    if len(s) >= 2 and ((s[0] == "'" and s[-1] == "'") or (s[0] == '"' and s[-1] == '"')):
        s = s[1:-1]
    return s


def _ensure_scr():
    global _stdscr
    if _stdscr is None:
        _stdscr = curses.initscr()
        curses.noecho()
        curses.cbreak()
        _stdscr.keypad(True)
        try:
            curses.curs_set(0)
        except Exception:
            pass
        curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)
        _stdscr.timeout(50)
    return _stdscr


def start_cmd(interp, stmt):
    _ensure_scr()
    _buttons.clear()
    _checkboxes.clear()
    interp.vars.setdefault("clicked", "")
    interp.vars.setdefault("mouse_x", 0)
    interp.vars.setdefault("mouse_y", 0)
    interp.vars.setdefault("key", "")


def stop_cmd(interp, stmt):
    global _stdscr
    _buttons.clear()
    _checkboxes.clear()
    if _stdscr is not None:
        try:
            curses.mousemask(0)
            curses.nocbreak()
            _stdscr.keypad(False)
            curses.echo()
            curses.endwin()
        except Exception:
            pass
        _stdscr = None


def clear_cmd(interp, stmt):
    scr = _ensure_scr()
    _buttons.clear()
    _checkboxes.clear()
    scr.erase()


def refresh_cmd(interp, stmt):
    scr = _ensure_scr()
    scr.refresh()


def timeout_cmd(interp, stmt):
    scr = _ensure_scr()
    inner = stmt[len("gui.timeout(") : -1].strip()
    ms = int(interp.val(inner))
    scr.timeout(ms)


def window_cmd(interp, stmt):
    scr = _ensure_scr()
    inner = stmt[len("gui.window(") : -1]
    parts = [x.strip() for x in inner.split(",")]
    y = int(interp.val(parts[0]))
    x = int(interp.val(parts[1]))
    h = int(interp.val(parts[2]))
    w = int(interp.val(parts[3]))
    title = _clean_str(interp, parts[4]) if len(parts) > 4 else ""
    max_y, max_x = scr.getmaxyx()
    h = max(3, min(h, max_y - y))
    w = max(4, min(w, max_x - x))
    try:
        scr.addnstr(y, x, "+" + "-" * (w - 2) + "+", w)
        if title:
            lbl = f" {title} "
            scr.addnstr(y, x + 2, lbl, max(0, w - 4), curses.A_BOLD)
        for row in range(y + 1, y + h - 1):
            scr.addnstr(row, x, "|" + " " * (w - 2) + "|", w)
        scr.addnstr(y + h - 1, x, "+" + "-" * (w - 2) + "+", w)
    except Exception:
        pass


def text_cmd(interp, stmt):
    scr = _ensure_scr()
    inner = stmt[len("gui.text(") : -1]
    y_s, x_s, txt_s = [x.strip() for x in inner.split(",", 2)]
    y = int(interp.val(y_s))
    x = int(interp.val(x_s))
    txt = _clean_str(interp, txt_s)
    _, max_x = scr.getmaxyx()
    try:
        scr.addnstr(y, x, txt, max(0, max_x - x - 1))
    except Exception:
        pass


def button_cmd(interp, stmt):
    scr = _ensure_scr()
    inner = stmt[len("gui.button(") : -1]
    parts = [x.strip() for x in inner.split(",", 3)]
    btn_id = _clean_str(interp, parts[0])
    y = int(interp.val(parts[1]))
    x = int(interp.val(parts[2]))
    label = _clean_str(interp, parts[3])
    box = f"[ {label} ]"
    w = len(box)
    _buttons.append((btn_id, y, x, x + w - 1))
    _, max_x = scr.getmaxyx()
    try:
        scr.addnstr(y, x, box, max(0, max_x - x - 1), curses.A_REVERSE)
    except Exception:
        pass


def checkbox_cmd(interp, stmt):
    scr = _ensure_scr()
    inner = stmt[len("gui.checkbox(") : -1]
    parts = [x.strip() for x in inner.split(",", 4)]
    cb_id = _clean_str(interp, parts[0])
    y = int(interp.val(parts[1]))
    x = int(interp.val(parts[2]))
    label = _clean_str(interp, parts[3])
    if cb_id not in interp.vars and len(parts) > 4:
        raw = _clean_str(interp, parts[4])
        interp.vars[cb_id] = 1 if raw in ("1", "True", "true") else 0
    checked = str(interp.vars.get(cb_id, 0)).strip() in ("1", "True", "true")
    interp.vars[cb_id] = 1 if checked else 0
    mark = "X" if checked else " "
    box = f"[{mark}] {label}"
    w = len(box)
    _checkboxes.append((cb_id, y, x, x + w - 1))
    _, max_x = scr.getmaxyx()
    try:
        attr = curses.A_BOLD if checked else curses.A_NORMAL
        scr.addnstr(y, x, box, max(0, max_x - x - 1), attr)
    except Exception:
        pass


def poll_cmd(interp, stmt):
    scr = _ensure_scr()
    interp.vars["clicked"] = ""
    interp.vars["key"] = ""
    try:
        ch = scr.getch()
    except Exception:
        ch = -1
    if ch == -1:
        return
    if ch == curses.KEY_MOUSE:
        try:
            _, mx, my, _, bstate = curses.getmouse()
            interp.vars["mouse_x"] = mx
            interp.vars["mouse_y"] = my
            click_mask = (
                curses.BUTTON1_CLICKED
                | curses.BUTTON1_PRESSED
                | curses.BUTTON1_DOUBLE_CLICKED
            )
            if not (bstate & click_mask):
                return
            for btn_id, by, bx1, bx2 in _buttons:
                if my == by and bx1 <= mx <= bx2:
                    interp.vars["clicked"] = btn_id
                    return
            for cb_id, cy, cx1, cx2 in _checkboxes:
                if my == cy and cx1 <= mx <= cx2:
                    cur = str(interp.vars.get(cb_id, 0)).strip() in ("1", "True", "true")
                    interp.vars[cb_id] = 0 if cur else 1
                    interp.vars["clicked"] = cb_id
                    return
        except Exception:
            pass
    elif ch in (10, 13, curses.KEY_ENTER):
        interp.vars["key"] = "ENTER"
    elif ch == 27:
        interp.vars["key"] = "ESC"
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


def register(interp):
    interp.extensions["gui.start("] = start_cmd
    interp.extensions["gui.stop("] = stop_cmd
    interp.extensions["gui.clear("] = clear_cmd
    interp.extensions["gui.refresh("] = refresh_cmd
    interp.extensions["gui.timeout("] = timeout_cmd
    interp.extensions["gui.window("] = window_cmd
    interp.extensions["gui.text("] = text_cmd
    interp.extensions["gui.button("] = button_cmd
    interp.extensions["gui.checkbox("] = checkbox_cmd
    interp.extensions["gui.poll("] = poll_cmd
