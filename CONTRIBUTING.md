# Contributing to ElipsiE (`…` / `U+2026`)

Thanks for checking out **ElipsiE**! Whether you want to write a single-file Python runtime extension, build a terminal game, or create a CLI utility, pull requests are always welcome.

---

## Ways to Contribute

### 1. Add a Python Runtime Addon (`packages/<name>.py`)
Runtime addons live in `packages/` and extend `ElipsiE` with new syntax or primitives using **Python standard library modules only** (zero third-party `pip` dependencies).

Every addon only needs a `register(interp)` function:

```python
def my_command(interp, stmt):
    # Extract inner argument from my.cmd(...)
    inner = stmt[len("my.cmd("):-1].strip()
    val = interp.val(inner)
    interp.emit(f"Result: {val}")

def register(interp):
    interp.extensions["my.cmd("] = my_command
```

**Guidelines for `packages/*.py`:**
* Keep it self-contained in a single `.py` file.
* Stick to the Python standard library (`os`, `sys`, `curses`, `json`, `random`, `subprocess`, `socket`, etc.).
* Store return values in `interp.vars["..."]` so scripts can read them via `val.<name>`.

---

### 2. Add an `ElipsiE` App or Game (`packages/elipsie/<name>`)
Standalone apps and games live in `packages/elipsie/` with **no file extension** so users can install them directly to `/usr/local/bin` (or ~/.local/bin) via `elipsie install -e <name>`.

**Template:**
```elipsie
#!/usr/bin/env elipsie

/* myapp - Short description of what your app or game does */

block.dependencies(
    curses
    exec
)

pr('Hello from myapp!')
```

**Guidelines for `packages/elipsie/*`:**
* Start with `#!/usr/bin/env elipsie`.
* Declare any required addons at the top using `block.dependencies( ... )`.
* Keep `for case [[ op ]] ... or else( )` blocks flat (avoid nesting `for case` inside another `for case`).
* If using `curses`, always ensure `curses.stop()` runs before exiting so the user's terminal resets cleanly.

---

### 3. Improve the Core Interpreter (`interpreter.py`)
* Keep `interpreter.py` lightweight, readable, and dependency-free.
* Test your changes against existing apps (`ebook`, `earcade`, `efilem`, `enotes`) before opening a PR.

---

## Submitting a Pull Request

1. Fork `tetragongd/elipsie` and create a feature branch (`git checkout -b add-my-package`).
2. Test your addon or script locally using `elipsie`.
3. Add your new package or app to the table in `README.md`.
4. Open a Pull Request describing what you built and how to run it!
