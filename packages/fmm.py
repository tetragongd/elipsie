import os
import curses
import subprocess

_scr = None
_cwd = os.getcwd()
_items = []
_sel = 0
_offset = 0

def _refresh_list():
    global _items, _sel, _offset
    try:
        entries = os.listdir(_cwd)
    except PermissionError:
        entries = []
    dirs = sorted([e for e in entries if os.path.isdir(os.path.join(_cwd, e))])
    files = sorted([e for e in entries if not os.path.isdir(os.path.join(_cwd, e))])
    _items = [".."] + [d + "/" for d in dirs] + files
    if _sel >= len(_items):
        _sel = max(0, len(_items) - 1)
    if _offset > _sel:
        _offset = _sel

def start_fmm(interp, stmt):
    global _scr, _cwd, _sel, _offset
    inner = stmt[len("fmm.start("):-1].strip()
    target = str(interp.val(inner)).strip() if inner else ""
    if target and os.path.isdir(target):
        _cwd = os.path.abspath(target)
    else:
        _cwd = os.getcwd()

    _sel = 0
    _offset = 0
    _refresh_list()
    interp.vars["running"] = 1

    os.environ.setdefault("ESCDELAY", "25")
    _scr = curses.initscr()
    curses.raw()
    curses.noecho()
    _scr.keypad(True)

def stop_fmm(interp, stmt):
    global _scr
    if _scr:
        _scr.keypad(False)
        curses.noraw()
        curses.echo()
        curses.endwin()
        _scr = None

def _suspend():
    if _scr:
        _scr.keypad(False)
        curses.noraw()
        curses.echo()
        curses.endwin()

def _resume():
    if _scr:
        curses.raw()
        curses.noecho()
        _scr.keypad(True)
        _scr.refresh()

def tick_fmm(interp, stmt):
    global _cwd, _sel, _offset
    if not _scr:
        return

    h, w = _scr.getmaxyx()
    view_h = max(1, h - 4)

    if _sel < _offset:
        _offset = _sel
    elif _sel >= _offset + view_h:
        _offset = _sel - view_h + 1

    _scr.erase()
    _scr.attron(curses.A_REVERSE)
    _scr.addnstr(0, 0, f" fmm: {_cwd} ".ljust(w - 1), w - 1)
    _scr.attroff(curses.A_REVERSE)

    for idx in range(view_h):
        item_idx = _offset + idx
        if item_idx >= len(_items):
            break
        name = _items[item_idx]
        if item_idx == _sel:
            _scr.attron(curses.A_REVERSE)
        _scr.addnstr(2 + idx, 1, f" {name} ".ljust(w - 2), w - 2)
        if item_idx == _sel:
            _scr.attroff(curses.A_REVERSE)

    _scr.attron(curses.A_REVERSE)
    _scr.addnstr(h - 1, 0, " [Up/Down/W/S] Move  [Enter] Launch/Open  [Left/Bksp] Up  [Q] Quit ".ljust(w - 1), w - 1)
    _scr.attroff(curses.A_REVERSE)

    _scr.refresh()
    ch = _scr.getch()

    if ch in (ord("q"), 24):
        interp.vars["running"] = 0

    elif ch in (curses.KEY_UP, ord("w")):
        if _sel > 0:
            _sel -= 1

    elif ch in (curses.KEY_DOWN, ord("s")):
        if _sel + 1 < len(_items):
            _sel += 1

    elif ch in (curses.KEY_LEFT, curses.KEY_BACKSPACE, 127, 8):
        parent = os.path.dirname(_cwd)
        if parent and parent != _cwd:
            _cwd = parent
            _sel = 0
            _offset = 0
            _refresh_list()

    elif ch in (10, 13, curses.KEY_ENTER, curses.KEY_RIGHT):
        if not _items:
            return
        choice = _items[_sel]
        if choice == "..":
            parent = os.path.dirname(_cwd)
            if parent and parent != _cwd:
                _cwd = parent
                _sel = 0
                _offset = 0
                _refresh_list()
        elif choice.endswith("/"):
            new_dir = os.path.join(_cwd, choice[:-1])
            if os.path.isdir(new_dir):
                _cwd = new_dir
                _sel = 0
                _offset = 0
                _refresh_list()
        else:
            full_path = os.path.join(_cwd, choice)
            interp.vars["selected"] = full_path
            _suspend()
            try:
                if os.access(full_path, os.X_OK):
                    subprocess.run([full_path])
                else:
                    subprocess.run(["elipsie", full_path])
            except Exception as e:
                print(f"Error: {e}")
            input("\n[Press Enter to return]")
            _resume()
            _refresh_list()

def register(interp):
    interp.extensions["fmm.start("] = start_fmm
    interp.extensions["fmm.tick("] = tick_fmm
    interp.extensions["fmm.stop("] = stop_fmm
