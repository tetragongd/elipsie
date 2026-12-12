import datetime
import time

def now(interp, stmt):
    interp.emit(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

def ms(interp, stmt):
    inner = stmt[len("time.ms("):-1].strip()
    var_name = inner[4:] if inner.startswith("val.") else (inner or "ms")
    interp.vars[var_name] = int(time.monotonic() * 1000)

def sleep_cmd(interp, stmt):
    inner = stmt[len("time.sleep("):-1].strip()
    duration_ms = float(interp.val(inner))
    time.sleep(duration_ms / 1000.0)

def beat_cmd(interp, stmt):
    inner = stmt[len("time.beat("):-1]
    t0_s, bpm_s, prev_s = [x.strip() for x in inner.split(",", 2)]
    t0 = int(interp.val(t0_s))
    bpm = float(interp.val(bpm_s))
    prev_w = int(interp.val(prev_s))
    w_cols = int(interp.vars.get("cols", 80))
    end_x = max(26, w_cols - 6)
    span = end_x - 6
    now_ms = int(time.monotonic() * 1000)
    el = max(0, now_ms - t0)
    beat_ms = 60000.0 / bpm
    w = int(el // beat_ms) + 1
    frac = el - ((w - 1) * beat_ms)
    x = max(6, min(end_x, int(end_x - (frac / beat_ms) * span)))
    interp.vars["wave"] = w
    interp.vars["obsx"] = x
    interp.vars["beat_tick"] = 1 if w > prev_w else 0


def register(interp):
    interp.extensions["time.now("] = now
    interp.extensions["time.ms("] = ms
    interp.extensions["time.sleep("] = sleep_cmd
    interp.extensions["time.beat("] = beat_cmd

