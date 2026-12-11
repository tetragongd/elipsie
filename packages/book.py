import os
import time
import json
import curses

_scr = None
_file = "mybook.book"
_pages = ["", "", "", ""]
_spread = 0
_side = 0
_cx = 0
_cy = 0
_editing = False
_status = "Left/Right: Flip | e: Edit Left | r: Edit Right | n: Add Pages | s: Save | q: Quit"

PAGE_W = 32
PAGE_H = 10

def _load_book(fname):
    global _file, _pages, _spread, _side, _cx, _cy
    _file = fname or "mybook.book"
    if os.path.isfile(_file):
        try:
            with open(_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and len(data) >= 2:
                _pages = [str(p) for p in data]
                if len(_pages) % 2 == 1:
                    _pages.append("")
                return
        except Exception:
            pass
    _pages = ["Chapter 1\n\nOnce upon a time...", "", "", ""]
    _spread = 0
    _side = 0
    _cx = 0
    _cy = 0

def _save_book():
    with open(_file, "w", encoding="utf-8") as f:
        json.dump(_pages, f, indent=2)

def _animate_flip(forward=True):
    if not _scr:
        return
    h, w = _scr.getmaxyx()
    frames = [
        [
            "+----------------------------------+-------------------------/",
            "|                                  |                        / ",
            "|                                  |                       /  ",
            "|                                  |                      /   ",
            "|                                  |                     /    ",
            "|                                  |                    /     ",
            "|                                  |                   /      ",
            "|                                  |                  /       ",
            "|                                  |                 /        ",
            "|                                  |                /         ",
            "|                                  |               /          ",
            "|                                  |              /           ",
            "+----------------------------------+-------------/            ",
        ],
        [
            "+-----------------------\\          +----------------------------------+",
            "|                        \\         |                                  |",
            "|                         \\        |                                  |",
            "|                          \\       |                                  |",
            "|                           \\      |                                  |",
            "|                            \\     |                                  |",
            "|                             \\    |                                  |",
            "|                              \\   |                                  |",
            "|                               \\  |                                  |",
            "|                                \\ |                                  |",
            "|                                 \\|                                  |",
            "|                                  |                                  |",
            "+----------------------------------+----------------------------------+",
        ],
    ]
    seq = frames if forward else list(reversed(frames))
    for fr in seq:
        _scr.erase()
        _scr.attron(curses.A_REVERSE)
        _scr.addnstr(0, 0, f" ebook | {_file} | Turning page... ".ljust(w - 1), w - 1)
        _scr.attroff(curses.A_REVERSE)
        for idx, line in enumerate(fr):
            if 2 + idx < h - 1:
                _scr.addnstr(2 + idx, 2, line, w - 3)
        _scr.refresh()
        time.sleep(0.06)

def start_book(interp, stmt):
    global _scr, _editing, _status
    inner = stmt[len("book.start("):-1].strip()
    fname = str(interp.val(inner)).strip() or "mybook.book"
    _load_book(fname)
    _editing = False
    _status = "Left/Right: Flip | e: Edit Left | r: Edit Right | n: +2 Pages | s: Save | q: Quit"
    interp.vars["running"] = 1

    os.environ.setdefault("ESCDELAY", "25")
    _scr = curses.initscr()
    curses.raw()
    curses.noecho()
    _scr.keypad(True)

def stop_book(interp, stmt):
    global _scr
    if _scr:
        _scr.keypad(False)
        curses.noraw()
        curses.echo()
        curses.endwin()
        _scr = None

def tick_book(interp, stmt):
    global _spread, _side, _cx, _cy, _editing, _status
    if not _scr:
        return
    h, w = _scr.getmaxyx()
    left_idx = _spread * 2
    right_idx = left_idx + 1

    _scr.erase()
    _scr.attron(curses.A_REVERSE)
    mode_tag = "WRITING (Esc to stop)" if _editing else "READING"
    _scr.addnstr(0, 0, f" ebook | {_file} | {mode_tag} | Pages {left_idx + 1}-{right_idx + 1} of {len(_pages)}".ljust(w - 1), w - 1)
    _scr.attroff(curses.A_REVERSE)

    _scr.addnstr(2, 2, "+----------------------------------+----------------------------------+", w - 3)
    for r in range(11):
        _scr.addnstr(3 + r, 2, "|                                  |                                  |", w - 3)
    _scr.addnstr(14, 2, "+----------------------------------+----------------------------------+", w - 3)

    left_lines = (_pages[left_idx] or "").split("\n")
    right_lines = (_pages[right_idx] or "").split("\n")

    for r in range(PAGE_H):
        if r < len(left_lines):
            _scr.addnstr(3 + r, 4, left_lines[r][:PAGE_W], PAGE_W)
        if r < len(right_lines):
            _scr.addnstr(3 + r, 39, right_lines[r][:PAGE_W], PAGE_W)

    _scr.addnstr(13, 4, f"Page {left_idx + 1}", 12)
    _scr.addnstr(13, 63, f"Page {right_idx + 1}", 12)

    _scr.attron(curses.A_REVERSE)
    _scr.addnstr(16, 0, f" {_status}".ljust(w - 1), w - 1)
    _scr.attroff(curses.A_REVERSE)

    if _editing:
        cur_lines = (_pages[left_idx + _side] or "").split("\n")
        _cy = max(0, min(_cy, len(cur_lines) - 1))
        _cx = max(0, min(_cx, len(cur_lines[_cy])))
        base_x = 4 if _side == 0 else 39
        _scr.move(3 + _cy, base_x + _cx)

    _scr.refresh()
    ch = _scr.getch()

    if not _editing:
        if ch == curses.KEY_RIGHT:
            if right_idx + 1 < len(_pages):
                _animate_flip(True)
                _spread += 1
        elif ch == curses.KEY_LEFT:
            if _spread > 0:
                _animate_flip(False)
                _spread -= 1
        elif ch == ord("e"):
            _editing = True
            _side = 0
            lines = (_pages[left_idx] or "").split("\n")
            _cy = len(lines) - 1
            _cx = len(lines[_cy])
            _status = "Writing Left Page | Arrows: Move | Enter: Newline | Esc: Done"
        elif ch == ord("r"):
            _editing = True
            _side = 1
            lines = (_pages[right_idx] or "").split("\n")
            _cy = len(lines) - 1
            _cx = len(lines[_cy])
            _status = "Writing Right Page | Arrows: Move | Enter: Newline | Esc: Done"
        elif ch == ord("n"):
            _pages.extend(["", ""])
            _animate_flip(True)
            _spread = (len(_pages) // 2) - 1
            _status = f"Added 2 new blank pages (Total: {len(_pages)})"
        elif ch == ord("s"):
            _save_book()
            _status = f"Saved book to {_file}!"
        elif ch in (ord("q"), 24):
            interp.vars["running"] = 0
    else:
        p_idx = left_idx + _side
        lines = (_pages[p_idx] or "").split("\n")
        if ch == 27:
            _editing = False
            _status = "Left/Right: Flip | e: Edit Left | r: Edit Right | n: +2 Pages | s: Save | q: Quit"
        elif ch == curses.KEY_UP and _cy > 0:
            _cy -= 1
            _cx = min(_cx, len(lines[_cy]))
        elif ch == curses.KEY_DOWN and _cy + 1 < len(lines):
            _cy += 1
            _cx = min(_cx, len(lines[_cy]))
        elif ch == curses.KEY_LEFT and _cx > 0:
            _cx -= 1
        elif ch == curses.KEY_RIGHT and _cx < len(lines[_cy]):
            _cx += 1
        elif ch in (10, 13, curses.KEY_ENTER):
            if len(lines) < PAGE_H:
                cur = lines[_cy]
                lines[_cy] = cur[:_cx]
                lines.insert(_cy + 1, cur[_cx:])
                _cy += 1
                _cx = 0
                _pages[p_idx] = "\n".join(lines)
        elif ch in (curses.KEY_BACKSPACE, 127, 8):
            if _cx > 0:
                cur = lines[_cy]
                lines[_cy] = cur[:_cx - 1] + cur[_cx:]
                _cx -= 1
                _pages[p_idx] = "\n".join(lines)
            elif _cy > 0:
                prev = lines[_cy - 1]
                curr = lines.pop(_cy)
                _cx = len(prev)
                lines[_cy - 1] = (prev + curr)[:PAGE_W]
                _cy -= 1
                _pages[p_idx] = "\n".join(lines)
        elif 32 <= ch <= 126:
            cur = lines[_cy]
            if len(cur) < PAGE_W:
                lines[_cy] = cur[:_cx] + chr(ch) + cur[_cx:]
                _cx += 1
                _pages[p_idx] = "\n".join(lines)

def register(interp):
    interp.extensions["book.start("] = start_book
    interp.extensions["book.tick("] = tick_book
    interp.extensions["book.stop("] = stop_book
