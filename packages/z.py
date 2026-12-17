import base64
import json
import os
import struct
import zlib

def _get_magic(interp):
    raw = str(interp.vars.get("magic", "ZE01")).strip() or "ZE01"
    return raw.encode("utf-8")

def _collect_entries(target):
    entries = []
    target = os.path.normpath(target)
    if os.path.isfile(target):
        with open(target, "rb") as f:
            raw = f.read()
        entries.append({
            "path": os.path.basename(target),
            "size": len(raw),
            "data": base64.b64encode(raw).decode("ascii"),
        })
    elif os.path.isdir(target):
        base_parent = os.path.dirname(target)
        for root, _, files in os.walk(target):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, base_parent) if base_parent else full
                with open(full, "rb") as f:
                    raw = f.read()
                entries.append({
                    "path": rel,
                    "size": len(raw),
                    "data": base64.b64encode(raw).decode("ascii"),
                })
    return entries

def pack_cmd(interp, stmt):
    magic = _get_magic(interp)
    inner = stmt[len("z.pack("):-1]
    parts = [x.strip() for x in inner.split(",", 1)]
    src = str(interp.val(parts[0])).strip()
    out = str(interp.val(parts[1])).strip() if len(parts) > 1 else ""

    if not src or not os.path.exists(src):
        interp.vars["status"] = f"Error: '{src}' not found."
        return
    if not out:
        out = f"{os.path.basename(os.path.normpath(src))}.ze"
    elif not out.endswith(".ze"):
        out += ".ze"

    entries = _collect_entries(src)
    payload = json.dumps({"version": 1, "files": entries}).encode("utf-8")
    compressed = zlib.compress(payload, level=9)
    crc = zlib.crc32(compressed) & 0xFFFFFFFF

    with open(out, "wb") as f:
        f.write(magic)
        f.write(struct.pack("<II", len(payload), crc))
        f.write(compressed)

    interp.vars["status"] = f"Archived {len(entries)} file(s) -> {out}"

def unpack_cmd(interp, stmt):
    magic = _get_magic(interp)
    inner = stmt[len("z.unpack("):-1]
    parts = [x.strip() for x in inner.split(",", 1)]
    arc = str(interp.val(parts[0])).strip()
    dest = str(interp.val(parts[1])).strip() if len(parts) > 1 else ""
    if not dest:
        dest = "."

    if not arc or not os.path.isfile(arc):
        interp.vars["status"] = f"Error: '{arc}' not found."
        return

    with open(arc, "rb") as f:
        if f.read(len(magic)) != magic:
            interp.vars["status"] = f"Error: Invalid .ze header (expected {magic.decode('utf-8', errors='replace')})."
            return
        _, expected_crc = struct.unpack("<II", f.read(8))
        compressed = f.read()

    if (zlib.crc32(compressed) & 0xFFFFFFFF) != expected_crc:
        interp.vars["status"] = "Error: CRC32 mismatch."
        return

    data = json.loads(zlib.decompress(compressed).decode("utf-8"))
    files = data.get("files", [])
    for item in files:
        rel = os.path.normpath(item["path"])
        if rel.startswith("..") or os.path.isabs(rel):
            continue
        out_path = os.path.join(dest, rel)
        parent = os.path.dirname(out_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(out_path, "wb") as out_f:
            out_f.write(base64.b64decode(item["data"]))

    interp.vars["status"] = f"Extracted {len(files)} file(s) -> {dest}"

def register(interp):
    interp.extensions["z.pack("] = pack_cmd
    interp.extensions["z.unpack("] = unpack_cmd
