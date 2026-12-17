import base64
import json
import os
import struct
import zlib

MAGIC = b"ZE01"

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
    inner = stmt[len("ze.pack("):-1]
    out_s, src_s = [x.strip() for x in inner.split(",", 1)]
    out_file = str(interp.val(out_s)).strip()
    src_path = str(interp.val(src_s)).strip()

    if not out_file or not src_path:
        print("Usage: ze pack <archive.ze> <file_or_folder>")
        return
    if not out_file.endswith(".ze"):
        out_file += ".ze"
    if not os.path.exists(src_path):
        print(f"Error: '{src_path}' does not exist.")
        return

    entries = _collect_entries(src_path)
    payload = json.dumps({"version": 1, "files": entries}).encode("utf-8")
    compressed = zlib.compress(payload, level=9)
    crc = zlib.crc32(compressed) & 0xFFFFFFFF

    with open(out_file, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<II", len(payload), crc))
        f.write(compressed)

    ratio = (len(compressed) / max(1, len(payload))) * 100.0
    print(f"[ze] Packed {len(entries)} file(s) -> {out_file} ({len(compressed)} B, {ratio:.1f}%)")

def list_cmd(interp, stmt):
    inner = stmt[len("ze.list("):-1].strip()
    in_file = str(interp.val(inner)).strip()
    if not os.path.isfile(in_file):
        print(f"Error: '{in_file}' not found.")
        return
    with open(in_file, "rb") as f:
        if f.read(4) != MAGIC:
            print("Error: Invalid .ze archive header.")
            return
        orig_len, expected_crc = struct.unpack("<II", f.read(8))
        compressed = f.read()

    if (zlib.crc32(compressed) & 0xFFFFFFFF) != expected_crc:
        print("Error: CRC32 checksum mismatch (corrupted .ze file)!")
        return

    data = json.loads(zlib.decompress(compressed).decode("utf-8"))
    files = data.get("files", [])
    print(f"=== {in_file} ({len(files)} file(s), {orig_len} B raw) ===")
    for item in files:
        print(f"  {item['size']:>8} B  {item['path']}")

def unpack_cmd(interp, stmt):
    inner = stmt[len("ze.unpack("):-1]
    parts = [x.strip() for x in inner.split(",", 1)]
    in_file = str(interp.val(parts[0])).strip()
    dest_dir = str(interp.val(parts[1])).strip() if len(parts) > 1 and parts[1] else "."
    if not dest_dir:
        dest_dir = "."

    if not os.path.isfile(in_file):
        print(f"Error: '{in_file}' not found.")
        return
    with open(in_file, "rb") as f:
        if f.read(4) != MAGIC:
            print("Error: Invalid .ze archive header.")
            return
        _, expected_crc = struct.unpack("<II", f.read(8))
        compressed = f.read()

    if (zlib.crc32(compressed) & 0xFFFFFFFF) != expected_crc:
        print("Error: CRC32 checksum mismatch!")
        return

    data = json.loads(zlib.decompress(compressed).decode("utf-8"))
    files = data.get("files", [])
    for item in files:
        rel = os.path.normpath(item["path"])
        if rel.startswith("..") or os.path.isabs(rel):
            continue
        out_path = os.path.join(dest_dir, rel)
        parent = os.path.dirname(out_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(out_path, "wb") as out_f:
            out_f.write(base64.b64decode(item["data"]))
    print(f"[ze] Extracted {len(files)} file(s) from {in_file} -> {dest_dir}")

def register(interp):
    interp.extensions["ze.pack("] = pack_cmd
    interp.extensions["ze.list("] = list_cmd
    interp.extensions["ze.unpack("] = unpack_cmd
