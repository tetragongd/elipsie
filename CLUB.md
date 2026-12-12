# ElipsiE (`…` / `U+2026`) — Coding Club Quickstart Guide

Welcome to the **ElipsiE** coding club environment! Everything (`elipsie`, `etet`, `eplates`, `python3`, and `ffmpeg`) is already pre-installed in this Codespace terminal.

---

## 1. Try These Commands First

* **Play the `157 BPM` Rhythm Runner (`8 bars × 4 beats = 32 beats`):**
  ```bash
  eplates
  ```
  *(Controls: Tap `UP` or `W` on every beat—top lane wraps straight to bottom!)*

* **Open the Modal Text Editor (`etet`):**
  ```bash
  etet hello.elip
  ```
  * **`I`** -> Enter Insert mode to type
  * **`ESC`** -> Return to Normal mode
  * **`V`** -> Open Visual Shell (`downArrow` = new line, `enter` = duplicate line, `>` = wipe buffer)
  * **`V` -> `ZZautounmask`** -> Save file
  * **`V` -> `ZZnounmask`** -> Quit editor

* **Explore the Lore & Clues (`mysterieswithpenta`):**
  ```bash
  mysterieswithpenta
  ```

---

## 2. Write Your First `ElipsiE` Program

Create a file called `game` (using `etet game` or VS Code) and run it with `elipsie game`:

```elipsie
#!/usr/bin/env elipsie

block.info(
    val.score(0)
    val.player('Coder')
)

pr('Welcome to ElipsiE!')
pr(val.player)

/* Prefix math: operator comes BEFORE the variable */
+5 val.score
pr(val.score)

/* Conditionals: NEVER nest for case blocks—keep them flat! */
for case [[ == 5 ]] val.score(
    pr('Exact match: 5!')
) or else(
    pr('Not 5!')
)
```

---

## 3. Mini-Challenges for Today's Session

1. **Mod `eplates`:** Copy `/script/eplates` to `myplates` and change the BPM (`157` -> `120` or `180`) or alter the safe-lane sequence.
2. **Build a CLI App:** Write a 20-line guess-the-number game, tap-tempo counter, or custom terminal tool in `ElipsiE` (or Python/JS—any language works as long as it works!).
3. **Share Your Build:** Drop a screenshot or run your script live for the group before wrap-up.
