import re

def _silviric_action(interp, stmt):
    m = re.match(r"^silviric\.([a-zA-Z_]\w*)\((.*)\)$", stmt.strip(), re.DOTALL)
    if not m:
        return
    verb, raw_arg = m.group(1), m.group(2).strip()
    target = str(interp.val(raw_arg)).strip()
    if target:
        interp.emit(f"Silviric {verb}s {target}")
    else:
        interp.emit(f"Silviric {verb}s")

def register(interp):
    interp.extensions["silviric."] = _silviric_action
