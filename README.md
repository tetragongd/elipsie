# ElipsiE (`…` / `U+2026`)

**ElipsiE** is a lightweight, extensible, zero-bloat scripting language and dual-track package manager written in pure Python (`~7 KB` single-file runtime), created in **2026** by **The T3tr4g0ns**.

> **Coding Club & Live Demo:** Check out **[CLUB.md](CLUB.md)** or **[Open in GitHub Codespaces](https://turbo-enigma-x5jv5pqxrj5jfpqjw.github.dev/)** for an instant pre-configured Debian shell!

Its name comes directly from the Unicode ellipsis character **`…` (`U+2026`)**—a nod to the year **2026** and the idea that simple, readable blocks can keep expanding indefinitely without bloating the core interpreter.

---

## Features

* **Single-File Core Runtime:** `/usr/local/bin/elipsie` runs with zero third-party Python dependencies.
* **Dual-Track Package Manager:**
  * Install Python runtime extensions (`packages/*.py`) into `/etc/elipsie/packages`.
  * Install standalone `ElipsiE` CLI/TUI apps (`packages/elipsie/*`) directly into `/usr/local/bin` with `-e` / `--elipsie`.
* **Declarative Auto-Dependencies (`block.dependencies`):** Scripts can declare their required runtime packages at the top of the file and auto-install/load them on startup.
* **Built-In CLI & Interactive One-Liner Mode:** Run `.elipsie` files, executable shebang scripts (`#!/usr/bin/env elipsie`), or inline code via `elipsie -i "..."`.

---

## Quick Installation

```bash
sudo curl -fsSL https://raw.githubusercontent.com/tetragongd/elipsie/main/elipsie/interpreter.py -o /usr/local/bin/elipsie
sudo chmod +x /usr/local/bin/elipsie
sudo mkdir -p /etc/elipsie/packages
```

*(Optional: To run `elipsie install` without `sudo` on a single-user machine, run `sudo chmod -R 777 /etc/elipsie && sudo chmod 777 /usr/local/bin`.)*

---

## Package & App Manager Commands

### Python Runtime Addons (`/etc/elipsie/packages`)
```bash
elipsie install <pkg>       # Install an addon from packages/<pkg>.py
elipsie update [pkg]        # Update one or all installed addons
elipsie deinst <pkg>        # Remove an installed addon
elipsie list                # List installed addons
```
### ElipsiE scripts ('/usr/local/bin')
Same syntax as the python runtime addons but use `-e`.

---

### Standalone `ElipsiE` Apps (`/usr/local/bin`)
```bash
elipsie install -e <app>    # Install an extensionless ElipsiE app from packages/elipsie/<app>
elipsie update -e [app]     # Update one or all installed ElipsiE apps
elipsie deinst -e <app>     # Remove an installed ElipsiE app
elipsie list -e             # List installed ElipsiE apps
```

---

## Language Syntax Overview

### 1. Shebang, Comments & Printing
```elipsie
#!/usr/bin/env elipsie

/* C-style block comments */
pr('Hello from ElipsiE!')
```

### 2. Auto-Dependencies (`installdeps` addon)
```elipsie
block.dependencies(
    curses
    exec
)
```

### 3. Variables & Prefix Math
```elipsie
block.info(
    val.name('Tetra')
    val.score(10)
)

+5 val.score
-2 val.score
pr(val.score)
```

### 4. Conditionals (`for case [[ op ]] ... or else`)
Supports `==`, `!=`, `<`, `<=`, `>`, and `>=`:
```elipsie
for case [[ == 13 ]] val.score(
    pr('Lucky 13!')
) or else(
    pr('Keep going!')
)
```

### 5. Loops (`while`)
```elipsie
while( val.score(
) [[ > 0 ]] (
    pr(val.score)
    -1 val.score
) or else (
    pr('Done!')
) )
```

### 6. Functions & CLI Arguments
CLI arguments automatically bind to `val.argc`, `val.arg1`, `val.arg2`, etc.:
```elipsie
fn(check_val
    pr(val.arg1)
)

fn.call(check_val > for case [[ == 'ok' ]] pr('Matched!') or else pr('Nope'))
```

---

## License

MIT License — Built by **Tetragon4D** (2026).
