import time

def now_cmd(interp, stmt):
    t0 = int(time.monotonic() * 1000)
    interp.vars["t0"] = t0

def seek_beat_cmd(interp, stmt):
    inner = stmt[len("time.seek_beat("):-1]
    beat_s, bpm_s = [x.strip() for x in inner.split(",", 1)]
    raw_b = str(interp.val(beat_s)).strip()
    b = max(1, int(raw_b)) if raw_b.isdigit() else 1
    bpm = float(interp.val(bpm_s))
    offset_sec = (b - 1) * (60.0 / bpm)
    now_ms = int(time.monotonic() * 1000)
    interp.vars["t0"] = now_ms
    interp.vars["start_beat"] = b
    interp.vars["wave"] = b
    interp.vars["prev_wave"] = b
    interp.vars["seek_sec"] = f"{offset_sec:.3f}"
    if int(interp.vars.get("full_mode", 0)) == 1:
        interp.vars["max_beats"] = 578
    else:
        interp.vars["max_beats"] = b + 31
    if b >= 354:
        interp.vars["plate"] = [3, 4, 5, 1, 2][(b - 354) % 5]
    else:
        interp.vars["plate"] = [2, 1, 5, 4, 3][(b - 1) % 5]
    audio_path = str(interp.vars.get("audio_file", "/home/tetragon4/platesfull.m4a"))
    interp.vars["ffplay_full"] = (
        f"ffplay -nodisp -autoexit -ss {offset_sec:.3f} {audio_path} "
        f">/dev/null 2>&1 & echo $! > /tmp/eplates_bgm.pid"
    )


def elapsed_cmd(interp, stmt):
    inner = stmt[len("time.elapsed("):-1].strip()
    t0 = int(interp.val(inner))
    now_ms = int(time.monotonic() * 1000)
    interp.vars["elapsed"] = max(0, now_ms - t0)

def sleep_cmd(interp, stmt):
    inner = stmt[len("time.sleep("):-1].strip()
    ms = int(interp.val(inner))
    time.sleep(ms / 1000.0)

def beat_cmd(interp, stmt):
    inner = stmt[len("time.beat("):-1]
    t0_s, bpm_s, prev_s = [x.strip() for x in inner.split(",", 2)]
    t0_raw = str(interp.val(t0_s)).strip()
    if t0_raw.isdigit():
        t0 = int(t0_raw)
    else:
        t0 = int(time.monotonic() * 1000)
        interp.vars["t0"] = t0
    bpm = float(interp.val(bpm_s))
    prev_w = int(interp.val(prev_s))
    start_beat = int(interp.vars.get("start_beat", 1))
    cur_plate = int(interp.vars.get("plate", 3))
    now_ms = int(time.monotonic() * 1000)
    el = max(0, now_ms - t0)
    beat_ms = 60000.0 / bpm
    offset = int(el // beat_ms)
    w = start_beat + offset
    frac = (el - (offset * beat_ms)) / beat_ms

    def safe_for(beat_num):
        if beat_num >= 354:
            return [3, 4, 5, 1, 2][(beat_num - 354) % 5]
        return [2, 1, 5, 4, 3][(beat_num - 1) % 5]

    completed_safe = safe_for(prev_w)
    if w > prev_w:
        interp.vars["prev_wave"] = w
        if cur_plate != completed_safe:
            interp.vars["alive"] = 0
            interp.vars["hit"] = 1
    interp.vars["wave"] = w
    interp.vars["beat_count"] = w - start_beat + 1
    interp.vars["frac"] = round(frac, 4)
    interp.vars["safe"] = completed_safe

def register(interp):
    interp.extensions["time.now("] = now_cmd
    interp.extensions["time.elapsed("] = elapsed_cmd
    interp.extensions["time.sleep("] = sleep_cmd
    interp.extensions["time.beat("] = beat_cmd
    interp.extensions["time.seek_beat("] = seek_beat_cmd
