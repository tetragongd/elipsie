import curses
import os
import shutil
import subprocess
import time

VAULT_FILE = os.path.expanduser("~/.local/share/ediary.vault")
RAM_DIR = "/dev/shm/Diary"

def secret_cmd(interp, stmt):
    inner = stmt[len("vault.secret("):-1]
    y_s, x_s, label_s = [x.strip() for x in inner.split(",", 2)]
    y = int(interp.val(y_s))
    x = int(interp.val(x_s))
    label = str(interp.val(label_s))
    stdscr = curses.initscr()
    h, cols = stdscr.getmaxyx()
    curses.noecho()
    try:
        curses.curs_set(1)
    except Exception:
        pass
    buf = []
    while True:
        masked = label + ("*" * len(buf))
        if 0 <= y < h and 0 <= x < cols:
            stdscr.move(y, x)
            stdscr.clrtoeol()
            stdscr.addnstr(y, x, masked, max(0, cols - x - 1))
            stdscr.refresh()
        ch = stdscr.getch()
        if ch in (10, 13, curses.KEY_ENTER):
            break
        elif ch == 27:
            buf = []
            break
        elif ch in (curses.KEY_BACKSPACE, 127, 8):
            if buf:
                buf.pop()
        elif 32 <= ch <= 126:
            buf.append(chr(ch))
    try:
        curses.curs_set(0)
    except Exception:
        pass
    interp.vars["pass"] = "".join(buf)

def open_cmd(interp, stmt):
    inner = stmt[len("vault.open("):-1].strip()
    pw = str(interp.val(inner))
    if not pw:
        interp.vars["unlocked"] = 0
        return

    os.makedirs(os.path.dirname(VAULT_FILE), mode=0o700, exist_ok=True)
    if os.path.exists(RAM_DIR):
        shutil.rmtree(RAM_DIR, ignore_errors=True)
    os.makedirs(RAM_DIR, mode=0o700, exist_ok=True)

    if not os.path.exists(VAULT_FILE):
        welcome = os.path.join(RAM_DIR, "welcome.txt")
        with open(welcome, "w", encoding="utf-8") as f:
            f.write("Welcome to your private Diary vault.\nEverything saved here is encrypted and wiped from RAM when closed.\n")
        interp.vars["unlocked"] = 1
        return

    tar_tmp = "/dev/shm/.diary_unlock.tar"
    try:
        dec = subprocess.run(
            ["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-pass", "stdin", "-in", VAULT_FILE, "-out", tar_tmp],
            input=pw.encode("utf-8"),
            capture_output=True,
        )
        if dec.returncode != 0:
            shutil.rmtree(RAM_DIR, ignore_errors=True)
            if os.path.exists(tar_tmp):
                os.remove(tar_tmp)
            interp.vars["unlocked"] = 0
            return
        subprocess.run(["tar", "-xf", tar_tmp, "-C", RAM_DIR], check=True)
        interp.vars["unlocked"] = 1
    except Exception:
        shutil.rmtree(RAM_DIR, ignore_errors=True)
        interp.vars["unlocked"] = 0
    finally:
        if os.path.exists(tar_tmp):
            os.remove(tar_tmp)

def browse_and_lock_cmd(interp, stmt):
    inner = stmt[len("vault.browse("):-1].strip()
    pw = str(interp.val(inner))
    if not os.path.isdir(RAM_DIR):
        return

    fm_cmd = ["xdg-open", RAM_DIR]
    try:
        desktop = subprocess.check_output(
            ["xdg-mime", "query", "default", "inode/directory"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        low = desktop.lower()
        if "nautilus" in low:
            fm_cmd = ["nautilus", "--new-window", RAM_DIR]
        elif "thunar" in low:
            fm_cmd = ["thunar", RAM_DIR]
        elif "dolphin" in low:
            fm_cmd = ["dolphin", "--new-window", RAM_DIR]
        elif "nemo" in low:
            fm_cmd = ["nemo", RAM_DIR]
        elif "pcmanfm" in low:
            fm_cmd = ["pcmanfm", RAM_DIR]
    except Exception:
        pass

    t0 = time.monotonic()
    subprocess.run(fm_cmd)
    elapsed = time.monotonic() - t0

    # If the file manager handed off to an existing background daemon and exited in < 1.5s,
    # wait for the user to press Enter in the ediary window before locking & wiping RAM.
    if elapsed < 1.5:
        stdscr = curses.initscr()
        stdscr.erase()
        stdscr.addnstr(2, 4, "Diary is open in your file manager!", 60)
        stdscr.addnstr(4, 4, "Press [ENTER] here when you are done to lock & hide it...", 60)
        stdscr.refresh()
        while True:
            ch = stdscr.getch()
            if ch in (10, 13, curses.KEY_ENTER):
                break

    tar_tmp = "/dev/shm/.diary_lock.tar"
    try:
        subprocess.run(["tar", "-cf", tar_tmp, "-C", RAM_DIR, "."], check=True)
        subprocess.run(
            ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-pass", "stdin", "-in", tar_tmp, "-out", VAULT_FILE],
            input=pw.encode("utf-8"),
            check=True,
            capture_output=True,
        )
        os.chmod(VAULT_FILE, 0o600)
    finally:
        if os.path.exists(tar_tmp):
            os.remove(tar_tmp)
        shutil.rmtree(RAM_DIR, ignore_errors=True)

def register(interp):
    interp.extensions["vault.secret("] = secret_cmd
    interp.extensions["vault.open("] = open_cmd
    interp.extensions["vault.browse("] = browse_and_lock_cmd
