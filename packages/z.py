import os
import struct
import sys
import zlib

def _get_magic(interp):
    magic = str(interp.vars.get("magic", ""))
    return magic.encode("utf-8") if magic else b""

def _get_ext(interp):
    ext = str(interp.vars.get("ext", "")).strip()
    if not ext:
        return ""
    return ext if ext.startswith(".") else f".{ext}"

def _collect_entries(target):
    entries = []
    if os.path.isfile(target):
        with open(target, "rb") as f:
            entries.append((os.path.basename(target), f.read()))
    elif os.path.isdir(target):
        base_parent = os.path.dirname(os.path.abspath(target))
        for root, _, files in os.walk(target):
            for fname in sorted(files):
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, base_parent)
                with open(full_path, "rb") as f:
                    entries.append((rel_path, f.read()))
    else:
        raise FileNotFoundError(f"Target not found: {target}")
    return entries

def _build_archive(entries, magic_bytes):
    raw_buf = bytearray()
    raw_buf.extend(struct.pack("<I", len(entries)))

    for rel_path, data in entries:
        path_bytes = rel_path.encode("utf-8")
        raw_buf.extend(struct.pack("<H", len(path_bytes)))
        raw_buf.extend(path_bytes)
        raw_buf.extend(struct.pack("<Q", len(data)))
        raw_buf.extend(data)

    compressed = zlib.compress(bytes(raw_buf), level=6)
    return magic_bytes + compressed

def _parse_archive(blob, magic_bytes):
    if magic_bytes and not blob.startswith(magic_bytes):
        raise ValueError(f"Invalid archive: missing {magic_bytes.decode('utf-8', errors='replace')} magic header")

    raw_buf = zlib.decompress(blob[len(magic_bytes):])
    offset = 0
    (count,) = struct.unpack_from("<I", raw_buf, offset)
    offset += 4

    entries = []
    for _ in range(count):
        (path_len,) = struct.unpack_from("<H", raw_buf, offset)
        offset += 2
        rel_path = raw_buf[offset : offset + path_len].decode("utf-8")
        offset += path_len
        (data_len,) = struct.unpack_from("<Q", raw_buf, offset)
        offset += 8
        data = raw_buf[offset : offset + data_len]
        offset += data_len
        entries.append((rel_path, data))

    return entries

def pack_cmd(interp, stmt):
    inner = stmt[len("z.pack("):-1].strip()
    parts = [x.strip() for x in inner.split(",", 1)]
    target = str(interp.val(parts[0])) if parts and parts[0] else ""
    out = str(interp.val(parts[1])) if len(parts) > 1 and parts[1] else ""

    if not target:
        interp.vars["status"] = "Error: no target specified for -a"
        return

    if not out:
        ext = _get_ext(interp)
        if not ext:
            interp.vars["status"] = "Error: no output path (-o) or val.ext specified"
            return
        out = f"{target.rstrip('/')}{ext}"

    try:
        magic_bytes = _get_magic(interp)
        entries = _collect_entries(target)
        archive_blob = _build_archive(entries, magic_bytes)
        with open(out, "wb") as f:
            f.write(archive_blob)
        interp.vars["status"] = f"Archived {len(entries)} file(s) -> {out}"
    except Exception as exc:
        interp.vars["status"] = f"Error: {exc}"

def unpack_cmd(interp, stmt):
    inner = stmt[len("z.unpack("):-1].strip()
    parts = [x.strip() for x in inner.split(",", 1)]
    archive_path = str(interp.val(parts[0])) if parts and parts[0] else ""
    dest_dir = str(interp.val(parts[1])) if len(parts) > 1 and parts[1] else ""

    if not archive_path:
        interp.vars["status"] = "Error: no archive specified for -d"
        return

    if not dest_dir:
        dest_dir = "."

    try:
        magic_bytes = _get_magic(interp)
        with open(archive_path, "rb") as f:
            blob = f.read()
        entries = _parse_archive(blob, magic_bytes)
        for rel_path, data in entries:
            safe_rel = os.path.normpath(rel_path).lstrip(os.sep)
            out_path = os.path.join(dest_dir, safe_rel)
            os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
            with open(out_path, "wb") as out_f:
                out_f.write(data)
        interp.vars["status"] = f"Extracted {len(entries)} file(s) -> {dest_dir}"
    except Exception as exc:
        interp.vars["status"] = f"Error: {exc}"

def pack_pipe_cmd(interp, stmt):
    magic_bytes = _get_magic(interp)
    raw = sys.stdin.buffer.read()
    compressed = zlib.compress(raw, level=6)
    sys.stdout.buffer.write(magic_bytes + compressed)
    sys.stdout.buffer.flush()

def unpack_pipe_cmd(interp, stmt):
    magic_bytes = _get_magic(interp)
    blob = sys.stdin.buffer.read()
    if magic_bytes and not blob.startswith(magic_bytes):
        sys.stderr.write(f"Error: invalid {magic_bytes.decode('utf-8', errors='replace')} stream\n")
        sys.exit(1)
    raw = zlib.decompress(blob[len(magic_bytes):])
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()

def register(interp):
    interp.extensions["z.pack("] = pack_cmd
    interp.extensions["z.unpack("] = unpack_cmd
    interp.extensions["z.pack_pipe("] = pack_pipe_cmd
    interp.extensions["z.unpack_pipe("] = unpack_pipe_cmd
