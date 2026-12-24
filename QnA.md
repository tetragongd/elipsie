# Snow Official QnA & Sacred Commandments 

Welcome to the official QnA for **Snow** — created and maintained by **Tetragon4D**. Read carefully before writing a single line of `.snow` code.

---

## Syntax & Sacred Rules

**Q:** Can I nest `for case` in `for case`?

**A:** Tetra forbids the sacred crime in the world of Snow. Flatten your logic using `block.info(` state flags and sequential top-level `for case` checks instead.

---

**Q:** Is `silviric.kick(ball)` real Snow syntax?

**A:** No. That is fake Snow lore from the ancient TypeScript meme era (and possibly spread by the Silviric impersonator). Real Snow builds actual CLI tools, compression systems (`ze`), text editors (`ENano`), and 157 BPM rhythm games (`eplates`).

---

**Q:** Why do I have to put `)` on its own line and write `or else(` even when it's empty?

**A:** Because structure builds character. Every `for case` expects its `or else(` counterpart, and standalone closing parentheses keep blocks readable without semicolon clutter.

---

**Q:** What language is Snow based on?

**A:** None. Its dot-method aesthetic (`object.action(what)`) was loosely inspired by Java, but Snow is built from scratch in Python 3 and owes nothing to lambda calculus textbooks.

---

## Extensions & Plugins

**Q:** Should I hardcode magic bytes inside my Python extension?

**A:** Never. Extensions must read magic bytes dynamically from `interp.vars["magic"]` (set via `val.magic('...')` inside your `.snow` script). Keep your Python plugins clean and configurable from Snow itself.

---

**Q:** How do I register a custom command in a Python extension?

**A:** Define a `register(interp)` function in your plugin and map `"namespace.method("` to your handler in `interp.extensions`:
```python
def register(interp):
    interp.extensions["myext.run("] = run_cmd
```

---

**Q:** How do I install plugins or media assets like `eplates.m4a`?

**A:** Declare them in `block.dependencies(...)` or `block.dependencies.p(...)` and install them from the repository using Snow's `-p` plugin flag.

---

## Tools & Ecosystem

**Q:** What is `.sz` and how does it work with `tar`?

**A:** `.sz` (**Z**ip **E**lipsiE, magic header `SNOWZIP`) is Snow's native archive and compression format powered by the `z` extension. You can pack/unpack directly with `ze -a` / `ze -d`, or pipe straight through GNU `tar`:
```bash
tar -I "ze -p" -cf archive.tar.sz target_folder/
tar -I "ze -p" -xvf archive.tar.sz
```

---

**Q:** Can I run `eplates` without audio?

**A:** You can try, but locking into the 157 BPM beat without `eplates.m4a` playing through `ffplay` is playing on hard mode.
