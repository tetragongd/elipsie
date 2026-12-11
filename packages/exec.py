import os
import sys
import shlex
import subprocess

def _split_args(inner):
    parts, buf, quote = [], [], None
    for ch in inner:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch == ",":
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return [p for p in parts if p]

def run_file(interp, stmt):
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

def run_cmd(interp, stmt):
    inner = stmt[len("exec.cmd("):-1].strip()
    if not inner:
        interp.emit("Usage: exec.cmd(<command> [, arg1, arg2, ...])")
        return

    parts = _split_args(inner)
    base = str(interp.val(parts[0])).strip()
    if len(parts) > 1:
        extras = " ".join(shlex.quote(str(interp.val(p)).strip()) for p in parts[1:])
        command = f"{base} {extras}"
    else:
        command = base

    in_stream = None if sys.stdin.isatty() else sys.stdin
    res = subprocess.run(command, shell=True, stdin=in_stream, capture_output=True, text=True)
    interp.vars["exit_code"] = res.returncode
    output = (res.stdout + res.stderr).rstrip("\n")
    if output:
        interp.emit(output)

def run_pipe(interp, stmt):
    inner = stmt[len("exec.pipe("):-1].strip()
    parts = _split_args(inner)
    if len(parts) < 2:
        interp.emit("Usage: exec.pipe(<input_text>, <command>)")
        return

    payload = str(interp.val(parts[0])) + "\n"
    command = str(interp.val(parts[1])).strip()

    res = subprocess.run(command, shell=True, input=payload, capture_output=True, text=True)
    interp.vars["exit_code"] = res.returncode
    output = (res.stdout + res.stderr).rstrip("\n")
    if output:
        interp.emit(output)

def register(interp):
    interp.extensions["exec.file("] = run_file
    interp.extensions["exec.cmd("] = run_cmd
    interp.extensions["exec.pipe("] = run_pipe
