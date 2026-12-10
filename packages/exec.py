import os
import shlex
import subprocess

def run_file(interp, stmt):
    # Usage: exec.file(val.arg1) or exec.file('/script/hello arg1 arg2')
    inner = stmt[len("exec.file("):-1].strip()
    raw = str(interp.val(inner)).strip()
    if not raw:
        interp.emit("Usage: exec.file(<filepath> [args...])")
        return

    parts = shlex.split(raw)
    filepath = parts[0]
    extra_args = parts[1:]

    if not os.path.exists(filepath):
        interp.emit(f"exec.file: '{filepath}' not found")
        return

    interp_cmd = []
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        first_line = f.readline().strip()
        if first_line.startswith("#!"):
            interp_cmd = shlex.split(first_line[2:].strip())

    if not interp_cmd:
        interp_cmd = ["/bin/sh"]

    cmd = interp_cmd + [filepath] + extra_args
    res = subprocess.run(cmd, capture_output=True, text=True)

    interp.vars["exit_code"] = res.returncode
    output = (res.stdout + res.stderr).rstrip("\n")
    if output:
        interp.emit(output)

def register(interp):
    interp.extensions["exec.file("] = run_file
