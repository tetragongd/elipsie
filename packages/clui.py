import os
import curses

_scr = None
_lines = []
_file = ""
_mode = "COMMAND"
_cx = 0
_cy = 0
_offset = 0
_cmd = ""
_status = ""

def start_cmd(interp, stmt):
    global _scr, _lines, _file, _mode, _cx, _cy, _offset, _cmd, _status
    os.chdir("/")
    _lines, _file, _mode = [], "", "COMMAND"
    _cx = _cy = _offset = 0
    _cmd = _status = ""
    interp.vars["running"] = 1

    os.environ.setdefault("ESCDELAY", "25")
    _scr = curses.initscr()
    curses.raw()
    curses.noecho()
    _scr.keypad(True)

def stop_cmd(interp, stmt):
    global _scr
    if _scr:
        _scr.keypad(False)
        curses.noraw()
        curses.echo()
        curses.endwin()
        _scr = None

def tick_cmd(interp, stmt):
    global _lines, _file, _mode, _cx, _cy, _offset, _cmd, _status
    if not _scr:
        return
    h, w = _scr.getmaxyx()
    text_rows = max(1, h - 1)

    if _cy < _offset:
        _offset = _cy
    if _cy >= _offset + text_rows:
        _offset = _cy - text_rows + 1

    _scr.erase()
    for y in range(text_rows):
        r = y + _offset
        if r < len(_lines):
            _scr.addnstr(y, 0, f"{r + 1}> {_lines[r]}", w - 1)

    if _mode == "COMMAND":
        bottom = _status if (_status and not _cmd) else _cmd
        _scr.addnstr(h - 1, 0, bottom, w - 1)
        col = 0 if (_status and not _cmd) else min(len(_cmd), w - 1)
        _scr.move(h - 1, col)
    else:
        _scr.addnstr(h - 1, 0, "-- INSERT (Esc for command line) --", w - 1)
        gutter = f"{_cy + 1}> "
        sy = min(max(0, _cy - _offset), text_rows - 1)
        sx = min(len(gutter) + _cx, w - 1)
        _scr.move(sy, sx)

    _scr.refresh()
    ch = _scr.getch()

    if _mode == "COMMAND":
        if ch in (10, 13, curses.KEY_ENTER):
            _status = ""
            if _cmd.startswith(">d "):
                target = _cmd[3:]
                try:
                    os.chdir(target)
                    _status = os.getcwd()
                except Exception:
                    _status = "Error: Directory not found"
            elif _cmd == ">d":
                os.chdir("/")
                _status = "/"
            elif _cmd.startswith("> "):
                fname = _cmd[2:]
                if not os.path.isfile(fname):
                    _status = "Error: File not found (use touch first)"
                else:
                    _file = fname
                    with open(fname, "r", encoding="utf-8", errors="replace") as f:
                        _lines = f.read().splitlines() or [""]
                    _cx = _cy = _offset = 0
            elif _cmd == "insert":
                if not _file:
                    _status = "Error: No file open"
                else:
                    _mode = "INSERT"
            elif _cmd.startswith("line "):
                arg = _cmd[5:]
                if not _file:
                    _status = "Error: No file open"
                elif arg.isdigit() and 1 <= int(arg) <= len(_lines):
                    _cy = int(arg) - 1
                    _cx = 0
                else:
                    _status = "Error: Line out of range"
            elif _cmd == "write":
                if not _file:
                    _status = "Error: No file open"
                else:
                    try:
                        with open(_file, "w", encoding="utf-8") as f:
                            f.write("\n".join(_lines) + "\n")
                        _status = "Written"
                    except Exception:
                        _status = "Error: Could not write file"
            elif _cmd == "quit":
                interp.vars["running"] = 0
            elif _cmd:
                _status = "Unknown command"
            _cmd = ""
        elif ch in (curses.KEY_BACKSPACE, 127, 8):
            _cmd = _cmd[:-1]
        elif 32 <= ch <= 126:
            _status = ""
            _cmd += chr(ch)
    else:
        if ch == 27:
            _mode = "COMMAND"
            _cmd = _status = ""
        elif ch in (10, 13, curses.KEY_ENTER):
            line = _lines[_cy]
            _lines[_cy] = line[:_cx]
            _lines.insert(_cy + 1, line[_cx:])
            _cy += 1
            _cx = 0
        elif ch in (curses.KEY_BACKSPACE, 127, 8):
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
        elif ch == curses.KEY_RIGHT:
            if _cx < len(_lines[_cy]):
                _cx += 1
        elif ch == curses.KEY_LEFT:
            if _cx > 0:
                _cx -= 1
        elif 32 <= ch <= 126:
            line = _lines[_cy]
            _lines[_cy] = line[:_cx] + chr(ch) + line[_cx:]
            _cx += 1

def register(interp):
    interp.extensions["cursescmd.start("] = start_cmd
    interp.extensions["cursescmd.tick("] = tick_cmd
    interp.extensions["cursescmd.stop("] = stop_cmd
