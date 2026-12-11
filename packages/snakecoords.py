import random

W, H = 30, 14
_snake = [(15, 7), (14, 7), (13, 7)]
_food = (20, 7)
_score = 0

def _spawn_food():
    global _food
    while True:
        pos = (random.randint(1, W - 2), random.randint(1, H - 2))
        if pos not in _snake:
            _food = pos
            return

def start_snake(interp, stmt):
    global _snake, _score
    _snake = [(15, 7), (14, 7), (13, 7)]
    _score = 0
    _spawn_food()
    interp.vars["alive"] = 1
    interp.vars["score"] = 0

def move_snake(interp, stmt):
    global _snake, _score
    inner = stmt[len("snake.move("):-1].strip()
    k = str(interp.val(inner)).strip().lower()
    dirs = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}
    if k not in dirs:
        return

    dx, dy = dirs[k]
    hx, hy = _snake[0]
    nx, ny = hx + dx, hy + dy

    if nx <= 0 or nx >= W - 1 or ny <= 0 or ny >= H - 1 or (nx, ny) in _snake[:-1]:
        interp.vars["alive"] = 0
        return

    _snake.insert(0, (nx, ny))
    if (nx, ny) == _food:
        _score += 1
        interp.vars["score"] = _score
        _spawn_food()
    else:
        _snake.pop()

def draw_snake(interp, stmt):
    scr_fn = interp.extensions.get("curses.draw(")
    if not scr_fn:
        return
    scr_fn(interp, f"curses.draw(2, 2, '{'+' + '-' * (W - 2) + '+'}')")
    for y in range(1, H - 1):
        row = [" "] * (W - 2)
        if _food[1] == y:
            row[_food[0] - 1] = "@"
        for idx, (sx, sy) in enumerate(_snake):
            if sy == y:
                row[sx - 1] = "O" if idx == 0 else "o"
        line = "|" + "".join(row) + "|"
        scr_fn(interp, f"curses.draw({2 + y}, 2, '{line}')")
    scr_fn(interp, f"curses.draw({2 + H - 1}, 2, '{'+' + '-' * (W - 2) + '+'}')")

def register(interp):
    interp.extensions["snake.start("] = start_snake
    interp.extensions["snake.move("] = move_snake
    interp.extensions["snake.draw("] = draw_snake
  
