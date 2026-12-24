# Snow

**Snow** (originally created as **ElipsiE** `U+2026`) is a lightweight, extensible scripting language and single-file package manager created by **Tetragon4D** (`tetragongd`).

* **CLI Command:** `snow`
* **Original Name:** ElipsiE (`…`)
* **Origin Story:** Named after a massive snowstorm that knocked out Tetragon4D's power for three days just one week after he originally created ElipsiE.
* **Package Directories:** `/etc/snow/packages` (addons), `/etc/snow/plugins` (plugins), `~/.local/bin` (Snow apps)

---

## Installation

### From Source (`Makefile`)
```bash
git clone https://github.com/tetragongd/snow
cd snow
make
sudo make install
```
*(To remove: `sudo make uninstall`)*

### Universal Single-File Install (Linux / macOS / BSD)
```bash
sudo curl -fsSL https://raw.githubusercontent.com/tetragongd/snow/main/snow -o /usr/local/bin/snow
sudo chmod +x /usr/local/bin/snow
```

### EnvLinux (`env`)
```bash
sudo nv snow
```

---

## Usage

### Run a Script or Inline Code
```bash
# Run a Snow script file
snow script

# Run inline Snow code
snow -i "pr('Hello from Snow!')"
```

### Built-In Package Manager (`install`, `update`, `deinst`)
Snow manages addons (`.py` extensions in `/etc/snow/packages`), plugins (`/etc/snow/plugins`), and executable Snow apps (`~/.local/bin`):

| Action | Addon (`.py`) | Plugin (`-p`) | Snow App (`-s`) |
| :--- | :--- | :--- | :--- |
| **Install** | `sudo snow install <name>` | `sudo snow install -p <name>` | `snow install -s <name>` |
| **Update (single)** | `sudo snow update <name>` | `sudo snow update -p <name>` | `snow update -s <name>` |
| **Update (all)** | `sudo snow update` | `sudo snow update -p` | `sudo snow update -s` |
| **Remove** | `sudo snow deinst <name>` | `sudo snow deinst -p <name>` | `snow deinst -s <name>` |

---

## Syntax Overview

```snow
#!/usr/bin/env snow

block.info(
    val.name("Snow")
    val.count(1)
)

pr(val.name)
+2 val.count

for case [[ == 3 ]] val.count(
    pr("Count reached 3!")
) or else(
    pr("Not 3")
)
```

---

## Official Q&A

**Q: Why was ElipsiE renamed to Snow?**
A: Just one week after Tetragon4D created ElipsiE, a massive snowstorm caused a 3-day power outage—so the language was reborn as **Snow**.

**Q: Can I nest `for case` inside `for case`?**
A: Tetragon4D forbids the sacred crime in the world of Snow.

**Q: What shebang should Snow apps use?**
A: All Snow apps use `#!/usr/bin/env snow` so `snow update -s` can automatically detect and update them.
# Snow

**Snow** (originally created as **ElipsiE** `U+2026`, published on PyPI as **`snowe`**) is a lightweight, extensible scripting language and single-file package manager created by **Tetragon4D** (`tetragongd`).

* **CLI Command:** `snow`
* **PyPI Package:** `snowe`
* **Original Name:** ElipsiE (`…`)
* **Origin Story:** Named after a massive snowstorm that knocked out Tetragon4D's power for three days just one week after he originally created ElipsiE.
* **Package Directories:** `/etc/snow/packages` (addons), `/etc/snow/plugins` (plugins), `~/.local/bin` (Snow apps)

---

## Installation

### From Source (`Makefile`)
```bash
git clone https://github.com/tetragongd/snow
cd snow
make
sudo make install
```
*(To remove: `sudo make uninstall`)*

### Via PyPI (`pip` / `pipx`)
```bash
pip install snowe
```
*(Or on externally managed Python environments like Arch/Debian/Gentoo: `pipx install snowe`)*

### EnvLinux (`env`)
```bash
sudo nv snow
```

---

## Usage

### Run a Script or Inline Code
```bash
# Run a Snow script file
snow script.snow

# Run inline Snow code
snow -i "pr('Hello from Snow!')"
```

### Built-In Package Manager (`install`, `update`, `deinst`)
Snow manages addons (`.py` extensions in `/etc/snow/packages`), plugins (`/etc/snow/plugins`), and executable Snow apps (`~/.local/bin`):

| Action | Addon (`.py`) | Plugin (`-p`) | Snow App (`-s` / `-e`) |
| :--- | :--- | :--- | :--- |
| **Install** | `sudo snow install <name>` | `sudo snow install -p <name>` | `snow install -s <name>` |
| **Update (single)** | `sudo snow update <name>` | `sudo snow update -p <name>` | `snow update -s <name>` |
| **Update (all)** | `sudo snow update` | `sudo snow update -p` | `sudo snow update -s` |
| **Remove** | `sudo snow deinst <name>` | `sudo snow deinst -p <name>` | `snow deinst -s <name>` |

---

## Syntax Overview

```snow
#!/usr/bin/env snow

block.info(
    val.name("Snow")
    val.count(1)
)

pr(val.name)
+2 val.count

for case [[ == 3 ]] val.count(
    pr("Count reached 3!")
) or else(
    pr("Not 3")
)
```

---

## Official Q&A

**Q: Why was ElipsiE renamed to Snow?**
A: Just one week after Tetragon4D created ElipsiE, a massive snowstorm caused a 3-day power outage—so the language was reborn as **Snow**.

**Q: Why is the PyPI package called `snowe` while the command is `snow`?**
A: `snow` was already taken on PyPI, so `snowe` honors the original **E** from **ElipsiE** while installing the `snow` CLI command.

**Q: Can I nest `for case` inside `for case`?**
A: Tetragon4D forbids the sacred crime in the world of Snow.

**Q: Do my old `#!/usr/bin/env elipsie` scripts and `-e` flags still work?**
A: Yes—`snow install -e <app>` and `snow update -e` remain supported as aliases alongside `-s` / `--snow`.
