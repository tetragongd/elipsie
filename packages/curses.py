import curses

_stdscr = None

def start_cmd(interp, stmt):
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

def stop_cmd(interp, stmt):
    global _stdscr
    if _stdscr is not None:
        try:
            _stdscr.keypad(False)
            curses.nocbreak()
            curses.echo()
            curses.endwin()
        except Exception:
            pass
        _stdscr = None

def size_cmd(interp, stmt):
    if _stdscr is None:
        return
    h, cols = _stdscr.getmaxyx()
    usable_h = max(15, h - 5)
    step_y = max(3, usable_h // 5)
    interp.vars["rows"] = h
    interp.vars["cols"] = cols
    interp.vars["l3_row"] = 2 + 2 * step_y + 1
    interp.vars["stat_row"] = max(16, h - 3)
    interp.vars["hud_row"] = max(17, h - 1)

def erase_cmd(interp, stmt):
    if _stdscr is not None:
        _stdscr.erase()

def refresh_cmd(interp, stmt):
    if _stdscr is not None:
        _stdscr.refresh()

def timeout_cmd(interp, stmt):
    if _stdscr is not None:
        inner = stmt[len("curses.timeout("):-1].strip()
        ms = int(interp.val(inner))
        _stdscr.timeout(ms)

def bar_cmd(interp, stmt):
    if _stdscr is None:
        return
    inner = stmt[len("curses.bar("):-1]
    y_s, txt_s = [x.strip() for x in inner.split(",", 1)]
    y = int(interp.val(y_s))
    txt = str(interp.val(txt_s))
    h, cols = _stdscr.getmaxyx()
    if 0 <= y < h:
        padded = txt.ljust(max(0, cols - 1))[:max(0, cols - 1)]
        try:
            _stdscr.addnstr(y, 0, padded, max(0, cols - 1), curses.A_REVERSE)
        except Exception:
            pass

def draw_cmd(interp, stmt):
    if _stdscr is None:
        return
    prefix = "curses.draw(" if stmt.startswith("curses.draw(") else "curses.text("
    inner = stmt[len(prefix):-1]
    y_s, x_s, txt_s = [x.strip() for x in inner.split(",", 2)]
    y = int(interp.val(y_s))
    x = int(interp.val(x_s))
    txt = str(interp.val(txt_s))
    h, cols = _stdscr.getmaxyx()
    if 0 <= y < h and 0 <= x < cols:
        try:
            _stdscr.addnstr(y, x, txt, max(0, cols - x - 1))
        except Exception:
            pass

def prompt_cmd(interp, stmt):
    if _stdscr is None:
        interp.vars["prompt"] = ""
        interp.vars["input"] = ""
        return
    inner = stmt[len("curses.prompt("):-1].strip()
    parts = [x.strip() for x in inner.split(",", 2)]
    h, cols = _stdscr.getmaxyx()
    if len(parts) == 3:
        y = int(interp.val(parts[0]))
        x = int(interp.val(parts[1]))
        label = str(interp.val(parts[2]))
    else:
        y = max(0, h - 1)
        x = 0
        label = str(interp.val(parts[0])) if parts[0] else ":"
    try:
        _stdscr.timeout(-1)
        _stdscr.move(y, x)
        _stdscr.clrtoeol()
        _stdscr.addnstr(y, x, label, max(0, cols - x - 1))
        curses.echo()
        try:
            curses.curs_set(1)
        except Exception:
            pass
        raw = _stdscr.getstr(y, min(cols - 1, x + len(label)), max(1, cols - x - len(label) - 1))
        res = raw.decode("utf-8", errors="replace")
    except Exception:
        res = ""
    finally:
        curses.noecho()
        try:
            curses.curs_set(0)
        except Exception:
            pass
    interp.vars["prompt"] = res
    interp.vars["input"] = res

def key_cmd(interp, stmt):
    if _stdscr is None:
        interp.vars["key"] = ""
        return
    try:
        ch = _stdscr.getch()
    except Exception:
        ch = -1
    if ch == -1:
        interp.vars["key"] = ""
    elif ch == curses.KEY_UP:
        interp.vars["key"] = "UP"
    elif ch == curses.KEY_DOWN:
        interp.vars["key"] = "DOWN"
    elif ch == curses.KEY_LEFT:
        interp.vars["key"] = "LEFT"
    elif ch == curses.KEY_RIGHT:
        interp.vars["key"] = "RIGHT"
    elif ch == 24:
        interp.vars["key"] = "CTRL_X"
    elif 32 <= ch <= 126:
        interp.vars["key"] = chr(ch)
    else:
        interp.vars["key"] = str(ch)

def highway_cmd(interp, stmt):
    if _stdscr is None:
        return
    inner = stmt[len("curses.highway("):-1]
    w_s, frac_s, p_s = [x.strip() for x in inner.split(",", 2)]
    w = int(interp.val(w_s))
    frac = float(interp.val(frac_s))
    player_plate = int(interp.val(p_s))
    h, cols = _stdscr.getmaxyx()
    end_x = max(26, cols - 6)
    step = 20
    max_waves = max(1, (end_x - 6) // step + 1)
    usable_h = max(15, h - 5)
    step_y = max(3, usable_h // 5)
    fullplate = "=" * max(10, cols - 8)
    safe_seq = [2, 1, 5, 4, 3]

    for lane in range(1, 6):
        lane_y = 2 + (lane - 1) * step_y
        plate_y = lane_y + 1
        try:
            _stdscr.addnstr(plate_y, 4, fullplate, max(0, cols - 5))
            for idx in range(max_waves):
                wn = w + idx
                if wn > 32:
                    break
                x = int(6 + (idx + (1.0 - frac)) * step)
                if 6 <= x <= end_x - 2:
                    if lane != safe_seq[(wn - 1) % 5]:
                        glyph = "##" if idx == 0 else "[]"
                        _stdscr.addnstr(plate_y, x, glyph, 2)
            if lane == player_plate:
                _stdscr.addnstr(plate_y, 6, "@", 1)
        except Exception:
            pass

def register(interp):
    interp.extensions["curses.start("] = start_cmd
    interp.extensions["curses.stop("] = stop_cmd
    interp.extensions["curses.size("] = size_cmd
    interp.extensions["curses.erase("] = erase_cmd
    interp.extensions["curses.refresh("] = refresh_cmd
    interp.extensions["curses.render("] = refresh_cmd
    interp.extensions["curses.timeout("] = timeout_cmd
    interp.extensions["curses.bar("] = bar_cmd
    interp.extensions["curses.draw("] = draw_cmd
    interp.extensions["curses.text("] = draw_cmd
    interp.extensions["curses.prompt("] = prompt_cmd
    interp.extensions["curses.key("] = key_cmd
    interp.extensions["curses.highway("] = highway_cmd
