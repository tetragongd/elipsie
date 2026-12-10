import datetime

def now(interp, stmt):
    interp.emit(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

def register(interp):
    interp.extensions["time.now("] = now
