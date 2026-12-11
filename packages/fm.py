import os
import curses
import shutil
import subprocess

_scr = None
_cwd = os.getcwd()
_items = []
_sel = 0
_offset = 0
_status = "Enter: Open | Backspace: Up | n: File | m: Dir | r: Ren | x: +x | d: Del | q: Quit"

def _refresh_list():
    global _items, _sel, _offset
    try:
        entries = sorted(os.listdir(_cwd), key=lambda x: (not os.path.isdir(os.path.join(_cwd, x)), x.lower()))
    except PermissionError:
        entries = []
    _items = [".."] + entries
    _sel = max(0, min(_sel, len(_items) - 1))
    _offset = 0

def _prompt(prompt_txt):
    if not _scr:
        return ""
    h, w = _scr.getmaxyx()
    curses.echo()
    _scr.move(h - 1, 0)
    _scr.clrtoeol()
    _scr.addnstr(h - 1, 0, prompt_txt, w - 1)
    _scr.refresh()
    try:
        raw = _scr.getstr(h - 1, min(len(prompt_txt), w - 2), 64)
        res = raw.decode("utf-8", errors="replace").strip()
    except Exception:
        res = ""
    curses.noecho()
    return res

def start_fm(interp, stmt):
    global _scr, _cwd, _sel, _offset, _status
    _cwd = os.getcwd()
    _sel = 0
    _offset = 0
    _status = "Up/Down: Move | Enter: Open | Backspace: Up | n: New | d: Del | q: Quit"
    _refresh_list()
    interp.vars["running"] = 1

    _scr = curses.initscr()
    curses.raw()
    curses.noecho()
    _scr.keypad(True)

def stop_fm(interp, stmt):
    global _scr
    if _scr:
        _scr.keypad(False)
        curses.noraw()
        curses.echo()
        curses.endwin()
        _scr = None

def tick_fm(interp, stmt):
    global _cwd, _sel, _offset, _status
    if not _scr:
        return
    h, w = _scr.getmaxyx()
    list_rows = max(1, h - 3)

    if _sel < _offset:
        _offset = _sel
    if _sel >= _offset + list_rows:
        _offset = _sel - list_rows + 1

    _scr.erase()
    _scr.attron(curses.A_REVERSE)
    _scr.addnstr(0, 0, f" efile | {_cwd}".ljust(w - 1), w - 1)
    _scr.attroff(curses.A_REVERSE)

    for i in range(list_rows):
        idx = _offset + i
        if idx >= len(_items):
            break
        name = _items[idx]
        full = os.path.join(_cwd, name)
        label = f"if name == ".." or os.path.isdir(full):
            label = f" [DIR] {name}/"
        elif os.access(full, os.X_OK):
            label = f" [EXE] {name}*"
        else:
            label = f"       {name}"
"
        if idx == _sel:
            _scr.attron(curses.A_REVERSE)
            _scr.addnstr(i + 1, 0, label.ljust(w - 1), w - 1)
            _scr.attroff(curses.A_REVERSE)
        else:
            _scr.addnstr(i + 1, 0, label, w - 1)

    _scr.attron(curses.A_REVERSE)
    _scr.addnstr(h - 2, 0, f" {_status}".ljust(w - 1), w - 1)
    _scr.attroff(curses.A_REVERSE)
    _scr.refresh()

    ch = _scr.getch()
    if ch == curses.KEY_UP and _sel > 0:
        _sel -= 1
    elif ch == curses.KEY_DOWN and _sel + 1 < len(_items):
        _sel += 1
    elif ch in (curses.KEY_BACKSPACE, 127, 8, curses.KEY_LEFT):
        parent = os.path.dirname(_cwd)
        if parent and parent != _cwd:
            _cwd = parent
            _sel = 0
            _refresh_list()
    elif ch in (10, 13, curses.KEY_ENTER, curses.KEY_RIGHT):
        if not _items:
            return
        chosen = _items[_sel]
        target = os.path.dirname(_cwd) if chosen == ".." else os.path.join(_cwd, chosen)
        if os.path.isdir(target):
            try:
                os.listdir(target)
                _cwd = target
                _sel = 0
                _refresh_list()
                _status = f"Opened {_cwd}"
            except PermissionError:
                _status = "Permission denied"
        elif os.path.isfile(target):
            stop_fm(interp, stmt)
            editor = "/script/enano" if os.path.exists("/script/enano") else "nano"
            subprocess.run([editor, target])
            start_fm(interp, stmt)
            _status = f"Edited {chosen}"
    elif ch == ord("n"):
        name = _prompt("New file name: ")
        if name:
            path = os.path.join(_cwd, name)
            open(path, "a", encoding="utf-8").close()
            _refresh_list()
            _status = f"Created {name}"
    elif ch == ord("d"):
        if _items and _items[_sel] != "..":
            chosen = _items[_sel]
            target = os.path.join(_cwd, chosen)
            ans = _prompt(f"Delete '{chosen}'? (y/n): ")
            if ans.lower() == "y":
                try:
                    if os.path.isdir(target):
                        shutil.rmtree(target)
                    else:
                        os.remove(target)
                    _refresh_list()
                    _status = f"Deleted {chosen}"
                except Exception as e:
                    _status = f"Error: {e}"
        elif ch == ord("r"):
        if _items and _items[_sel] != "..":
            chosen = _items[_sel]
            new_name = _prompt(f"Rename '{chosen}' to: ")
            if new_name:
                try:
                    os.rename(os.path.join(_cwd, chosen), os.path.join(_cwd, new_name))
                    _refresh_list()
                    _status = f"Renamed -> {new_name}"
                except Exception as e:
                    _status = f"Error: {e}"
        elif ch == ord("x"):
        if _items and _items[_sel] != "..":
            chosen = _items[_sel]
            target = os.path.join(_cwd, chosen)
            if os.path.isfile(target):
                try:
                    mode = os.stat(target).st_mode
                    if mode & 0o111:
                        os.chmod(target, mode & ~0o111)
                        _status = f"Removed +x from {chosen}"
                    else:
                        os.chmod(target, mode | 0o755)
                        _status = f"Made {chosen} executable (+x)"
                except Exception as e:
                    _status = f"Error: {e}"
        elif ch in (ord("q"), 24):
        interp.vars["running"] = 0
    elif ch == ord("m"):
        name = _prompt("New folder name: ")
        if name:
            try:
                os.makedirs(os.path.join(_cwd, name), exist_ok=True)
                _refresh_list()
                _status = f"Created dir {name}/"
            except Exception as e:
                _status = f"Error: {e}"


def register(interp):
    interp.extensions["fm.start("] = start_fm
    interp.extensions["fm.tick("] = tick_fm
    interp.extensions["fm.stop("] = stop_fm
