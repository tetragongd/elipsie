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

def register(interp):
    interp.extensions["time.now("] = now
    interp.extensions["time.ms("] = ms
    interp.extensions["time.sleep("] = sleep_cmd
