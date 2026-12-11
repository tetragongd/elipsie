# ElipsiE

A minimal, extensionless scripting language and single-file package manager by **Tetragon4D** (`tetragongd/elipsie`).

---

## Want Your Name in `elipsie install`? (1-Minute PR Challenge)

1. Fork `tetragongd/elipsie`
2. Add **one single `.py` file** inside `packages/<yourpkg>.py` (Python stdlib only, zero external dependencies)
3. Open a Pull Request — if it's clean and single-file, it gets merged!

---

## Quick Install

1. Open GitHub and go to the **`tetragongd/elipsie`** repository (`https://github.com/tetragongd/elipsie`).
2. Download **`interpreter.py`**.
3. Move **`interpreter.py`** into any folder on your **`PATH`**:
   * **Linux / macOS:**
     ```bash
     chmod +x interpreter.py && sudo mv interpreter.py /usr/local/bin/elipsie
     ```
   * **Windows:** Put `interpreter.py` into any folder on your `PATH` (for example `C:\bin\interpreter.py`) and add a 1-line `elipsie.cmd` file next to it:
     ```bat
     @python "%~dp0interpreter.py" %*
     ```

---

## Usage

### Run a Script
Create an extensionless file with a shebang and make it executable:
```elipsie
#!/usr/bin/env elipsie

block.info(
    val.name(val.arg1)
)

for case [[ != '' ]] val.name(
    pr('Hello,')
    pr(val.name)
) or else(
    pr('Usage: hello <name>')
)
```
```bash
chmod +x hello
./hello Tetragon4D
```

### Run Inline Code (`-i`)
```bash
elipsie -i "pr('Hello from ElipsiE!')"
```

---

## Language Syntax

### Variables (`block.info` & `val.`)
All variables live in the `val.` namespace. CLI arguments are available automatically as `val.arg1`, `val.arg2`, ..., and `val.argc`.
```elipsie
block.info(
    val.count(3)
    val.msg('Done!')
)
```

### Prefix Math (`+1` / `-1`)
```elipsie
+1 val.count
-1 val.count
```

### Conditionals (`for case`)
```elipsie
for case [[ == 'dev' ]] val.arg1(
    pr('Developer mode')
) or else(
    pr('Standard mode')
)
```

### Loops (`while` with `or else`)
```elipsie
while( val.count(
) [[ > 0 ]] (
    pr(val.count)
    -1 val.count
) or else (
    pr(val.msg)
) )
```

### Functions & Output Piping (`fn` & `fn.call`)
Capture `pr(...)` output from a function and pipe it into a `for case` check using `>`:
```elipsie
fn(check
    pr(val.arg1)
)

fn.call(check >
    for case [[ == 'yes' ]]
        pr('Confirmed!')
    or else
        pr('Cancelled.')
)
```

---

## ElipsiE Packages

Install, update, list, and remove single-file extensions directly from `tetragongd/elipsie/packages/`:

```bash
elipsie install time       # Install a package
elipsie update            # Update all installed packages
elipsie update curses     # Update a single package
elipsie list              # List installed packages
elipsie deinst time       # Uninstall a package
```

Installed packages load automatically in every script without imports:
```elipsie
#!/usr/bin/env elipsie

time.now()
```

### Official Starter Packages
* **`time`** — `time.now()` prints the current timestamp.
* **`curses`** — Low-level TUI primitives (`curses.start()`, `curses.bar()`, `curses.draw()`, `curses.key()`, `curses.render()`, `curses.edit()`, `curses.read()`, `curses.write()`, `curses.stop()`).
* **`exec`** — `exec.file('<path> [args]')` (shebang-aware script runner) and `exec.cmd('<command>')`.

---

## Package Rules (One File = One Package)

1. Every package is **one single `.py` file** at `packages/<packagename>.py`.
2. **Zero dependencies:** Packages cannot depend on other ElipsiE packages or third-party `pip` libraries.
3. **Need helper code? Include it yourself** inside your own `packages/<packagename>.py` using Python's standard library only.
4. Define `register(interp)` to map your `object.action(` token(s) to handler functions `(interp, stmt)`.
5. Use `interp.emit(...)` for output so `fn.call(... > for case ...)` piping works with your extension.

### Minimal Package Example (`packages/time.py`)
```python
import datetime

def now(interp, stmt):
    interp.emit(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

def register(interp):
    interp.extensions["time.now("] = now
```

---

## The Zen of ElipsiE

> Explicit is better than implicit.  
> Action is better than abstraction.  
> Blocks are better than mystery.  
> Flat is better than deeply nested.  
> One file in `/usr/local/bin` beats a package manager ceremony.  
> Extensionless scripts are cleaner than `.elip` clutter.  
> `val.` makes state unmistakable.  
> `block.info(` keeps your data up front.  
> If it outputs, pipe it with `>`.  
> A loop without an `or else` is a trap waiting to happen.  
> Prefix math (`+1`, `-1`) says what it does before you read the variable.  
> Standard library over dependencies.  
> One file = one package; if you need helper code, include it yourself.  
> Shebangs over wrappers.  
> If the interpreter is ~250 lines, you actually own the language.  
> Keep `/script` executable, keep the syntax weird, and just write code.
