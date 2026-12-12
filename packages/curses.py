import curses
import os

_stdscr = None

def start_cmd(interp, stmt):
    global _stdscr
    _stdscr = curses.initscr()
    curses.noecho()
    curses.cbreak()
    _stdscr.keypad(True)
    try:
        curses.curs_set(0)
    except Exception:
        pass

def stop_cmd(interp, stmt):
    global _stdscr
    if _stdscr:
        try:
            _stdscr.keypad(False)
            curses.nocbreak()
            curses.echo()
            curses.endwin()
        except Exception:
            pass
        _stdscr = None

def clear_cmd(interp, stmt):
    if _stdscr:
        _stdscr.clear()

def refresh_cmd(interp, stmt):
    if _stdscr:
        _stdscr.refresh()

def timeout_cmd(interp, stmt):
    inner = stmt[len("curses.timeout("):-1].strip()
    ms = int(interp.val(inner))
    if _stdscr:
        _stdscr.timeout(ms)

def draw_cmd(interp, stmt):
    inner = stmt[len("curses.draw("):-1]
    r_s, c_s, t_s = [x.strip() for x in inner.split(",", 2)]
    r = int(interp.val(r_s))
    c = int(interp.val(c_s))
    txt = str(interp.val(t_s))
    if _stdscr:
        try:
            h, w = _stdscr.getmaxyx()
            if 0 <= r < h and 0 <= c < w:
                _stdscr.addnstr(r, c, txt, max(0, w - c - 1))
        except Exception:
            pass

def size_cmd(interp, stmt):
    if _stdscr:
        h, w = _stdscr.getmaxyx()
        interp.vars["rows"] = h
        interp.vars["cols"] = w
        interp.vars["fullplate"] = "=" * max(10, w - 8)
        usable_h = max(15, h - 5)
        step_y = max(3, usable_h // 5)
        for i in range(5):
            lane_y = 2 + i * step_y
            interp.vars[f"l{i+1}_row"] = lane_y
            interp.vars[f"p{i+1}_row"] = lane_y + 1
        interp.vars["stat_row"] = max(17, h - 3)
        interp.vars["hud_row"] = max(18, h - 1)

def drawfile_cmd(interp, stmt):
    inner = stmt[len("curses.drawfile("):-1]
    r_s, c_s, p_s = [x.strip() for x in inner.split(",", 2)]
    r = int(interp.val(r_s))
    c = int(interp.val(c_s))
    path = str(interp.val(p_s))
    txt = ""
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            txt = f.read().rstrip("\r\n")
    if _stdscr:
        try:
            h, w = _stdscr.getmaxyx()
            if 0 <= r < h and 0 <= c < w:
                _stdscr.addnstr(r, c, txt, max(0, w - c - 1))
        except Exception:
            pass

def erase_cmd(interp, stmt):
    if _stdscr:
        _stdscr.erase()

def bar_cmd(interp, stmt):
    inner = stmt[len("curses.bar("):-1]
    r_s, t_s = [x.strip() for x in inner.split(",", 1)]
    r_val = str(interp.val(r_s)).strip()
    if _stdscr:
        try:
            h, w = _stdscr.getmaxyx()
            r = int(r_val) if r_val.isdigit() else max(0, h - 1)
            txt = str(interp.val(t_s))
            if 0 <= r < h:
                _stdscr.addnstr(r, 0, txt.ljust(w), max(0, w - 1), curses.A_REVERSE)
        except Exception:
            pass


def key_cmd(interp, stmt):
    if not _stdscr:
        interp.vars["key"] = ""
        return
    k = _stdscr.getch()
    if k == -1:
        interp.vars["key"] = ""
    elif k == curses.KEY_UP:
        interp.vars["key"] = "UP"
    elif k == curses.KEY_DOWN:
        interp.vars["key"] = "DOWN"
    elif k == curses.KEY_LEFT:
        interp.vars["key"] = "LEFT"
    elif k == curses.KEY_RIGHT:
        interp.vars["key"] = "RIGHT"
    elif k in (10, 13, curses.KEY_ENTER):
        interp.vars["key"] = "ENTER"
    elif k in (8, 127, curses.KEY_BACKSPACE):
        interp.vars["key"] = "BACKSPACE"
    elif k == 27:
        interp.vars["key"] = "ESC"
    elif k == 24:
        interp.vars["key"] = "CTRL_X"
    elif k == 32:
        interp.vars["key"] = "SPACE"
    elif 33 <= k <= 126:
        interp.vars["key"] = chr(k)
    else:
        interp.vars["key"] = ""

def register(interp):
    interp.extensions["curses.start("] = start_cmd
    interp.extensions["curses.stop("] = stop_cmd
    interp.extensions["curses.clear("] = clear_cmd
    interp.extensions["curses.refresh("] = refresh_cmd
    interp.extensions["curses.timeout("] = timeout_cmd
    interp.extensions["curses.draw("] = draw_cmd
    interp.extensions["curses.drawfile("] = drawfile_cmd
    interp.extensions["curses.bar("] = bar_cmd
    interp.extensions["curses.key("] = key_cmd
    interp.extensions["curses.erase("] = erase_cmd
    interp.extensions["curses.size("] = size_cmd
