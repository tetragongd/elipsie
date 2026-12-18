import os
import struct
import sys
import zlib

MAGIC = b"ZE01"


def _collect_entries(target):
    """Collect (relative_path, data_bytes) pairs for a file or directory."""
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


def _build_archive(entries):
    """Serialize entries and compress into a ZE01 payload."""
    raw_buf = bytearray()
    raw_buf.extend(struct.pack("<I", len(entries)))

    for rel_path, data in entries:
        path_bytes = rel_path.encode("utf-8")
        raw_buf.extend(struct.pack("<H", len(path_bytes)))
        raw_buf.extend(path_bytes)
        raw_buf.extend(struct.pack("<Q", len(data)))
        raw_buf.extend(data)

    compressed = zlib.compress(bytes(raw_buf), level=6)
    return MAGIC + compressed


def _parse_archive(blob):
    """Verify ZE01 magic header, decompress, and yield (rel_path, data_bytes)."""
    if not blob.startswith(MAGIC):
        raise ValueError("Invalid archive: missing ZE01 magic header")

    raw_buf = zlib.decompress(blob[len(MAGIC):])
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


def pack(target, out="", vars_dict=None):
    """Pack a file or directory into a .ze archive."""
    if not target:
        msg = "Error: no target specified for -a"
        if vars_dict is not None:
            vars_dict["status"] = msg
        return msg

    if not out:
        out = f"{target.rstrip('/')}.ze"

    try:
        entries = _collect_entries(target)
        archive_blob = _build_archive(entries)
        with open(out, "wb") as f:
            f.write(archive_blob)
        msg = f"Archived {len(entries)} file(s) -> {out}"
    except Exception as exc:
        msg = f"Error: {exc}"

    if vars_dict is not None:
        vars_dict["status"] = msg
    return msg


def unpack(archive_path, dest_dir="", vars_dict=None):
    """Extract a .ze archive to dest_dir (defaults to current directory)."""
    if not archive_path:
        msg = "Error: no archive specified for -e"
        if vars_dict is not None:
            vars_dict["status"] = msg
        return msg

    if not dest_dir:
        dest_dir = "."

    try:
        with open(archive_path, "rb") as f:
            blob = f.read()
        entries = _parse_archive(blob)
        for rel_path, data in entries:
            safe_rel = os.path.normpath(rel_path).lstrip(os.sep)
            out_path = os.path.join(dest_dir, safe_rel)
            os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
            with open(out_path, "wb") as out_f:
                out_f.write(data)
        msg = f"Extracted {len(entries)} file(s) -> {dest_dir}"
    except Exception as exc:
        msg = f"Error: {exc}"

    if vars_dict is not None:
        vars_dict["status"] = msg
    return msg


def pack_pipe(vars_dict=None):
    """Read raw bytes from stdin, compress as ZE01 stream, and write to stdout."""
    raw = sys.stdin.buffer.read()
    compressed = zlib.compress(raw, level=6)
    sys.stdout.buffer.write(MAGIC + compressed)
    sys.stdout.buffer.flush()


def unpack_pipe(vars_dict=None):
    """Read ZE01 stream from stdin, decompress, and write raw bytes to stdout."""
    blob = sys.stdin.buffer.read()
    if not blob.startswith(MAGIC):
        sys.stderr.write("Error: invalid ZE01 stream\n")
        sys.exit(1)
    raw = zlib.decompress(blob[len(MAGIC):])
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()


# Optional ElipsiE plugin registration hook (if your interpreter uses register())
def register(env):
    env["z.pack"] = lambda target, out="": pack(target, out, env.get("vars"))
    env["z.unpack"] = lambda archive, dest="": unpack(archive, dest, env.get("vars"))
    env["z.pack_pipe"] = lambda: pack_pipe(env.get("vars"))
    env["z.unpack_pipe"] = lambda: unpack_pipe(env.get("vars"))
