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
    parts = [x.strip() for x in inner.split(",")]
    t0_s, bpm_s, prev_s = parts[0], parts[1], parts[2]
    chart_raw = str(interp.val(parts[3])).strip() if len(parts) > 3 else str(interp.vars.get("chart", "")).strip()
    t0_raw = str(interp.val(t0_s)).strip()
    if t0_raw.isdigit():
        t0 = int(t0_raw)
    else:
        t0 = int(time.monotonic() * 1000)
        interp.vars["t0"] = t0
    bpm = float(interp.val(bpm_s))
    prev_w = int(interp.val(prev_s))
    cur_plate = int(interp.vars.get("plate", 3))
    now_ms = int(time.monotonic() * 1000)
    el = max(0, now_ms - t0)
    beat_ms = 60000.0 / bpm
    w = int(el // beat_ms) + 1
    frac = (el - ((w - 1) * beat_ms)) / beat_ms
    if len(chart_raw) >= 32 and chart_raw.isdigit():
        seq = [int(ch) for ch in chart_raw[:32]]
        completed_safe = seq[min(31, max(0, prev_w - 1))]
    else:
        seq = [2, 1, 5, 4, 3]
        completed_safe = seq[(prev_w - 1) % 5]
    if w > prev_w:
        interp.vars["prev_wave"] = w
        if cur_plate != completed_safe:
            interp.vars["alive"] = 0
            interp.vars["hit"] = 1
    interp.vars["wave"] = w
    interp.vars["frac"] = round(frac, 4)
    interp.vars["safe"] = completed_safe



def register(interp):
    interp.extensions["time.now("] = now
    interp.extensions["time.ms("] = ms
    interp.extensions["time.sleep("] = sleep_cmd
    interp.extensions["time.beat("] = beat_cmd

