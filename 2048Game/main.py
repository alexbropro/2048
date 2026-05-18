import json
import os
import random

SAVE_FILE = os.path.join(os.path.abspath(os.path.dirname(__file__)), "2048_save.json")
GRID_OPTIONS = {
    16: (4, 4),
    64: (8, 8),
    128: (16, 8),
}
GameEnd = False
score = 0
grid = []
rows = 4
cols = 4
UI = ["W", "S", "A", "D"]


def set_grid_dimensions(size):
    global rows, cols
    rows, cols = GRID_OPTIONS[size]


def select_grid_size():
    while True:
        choice = input("Choose grid size (16, 64, or 128): ").strip()
        if not choice.isdigit():
            print("Please enter 16, 64, or 128.")
            continue
        size = int(choice)
        if size in GRID_OPTIONS:
            return size
        print("Invalid choice. Only 16, 64, or 128 are supported.")


def save_game():
    data = {
        "grid": grid,
        "rows": rows,
        "cols": cols,
        "score": score,
    }
    try:
        with open(SAVE_FILE, "w") as file:
            json.dump(data, file)
    except OSError as error:
        print("Warning: could not save game:", error)


def load_game():
    global grid, score, rows, cols
    if not os.path.exists(SAVE_FILE):
        return False
    try:
        with open(SAVE_FILE, "r") as file:
            data = json.load(file)
        if not all(key in data for key in ("grid", "rows", "cols", "score")):
            return False
        grid = data["grid"]
        rows = int(data["rows"])
        cols = int(data["cols"])
        score = int(data["score"])
        if len(grid) != rows * cols:
            return False
        return True
    except (OSError, ValueError, json.JSONDecodeError):
        return False


def delete_save():
    try:
        os.remove(SAVE_FILE)
    except OSError:
        pass


def initialize_grid(size):
    global grid
    set_grid_dimensions(size)
    grid = [0] * size


def NewGame():
    global score, GameEnd
    score = 0
    GameEnd = False
    size = select_grid_size()
    initialize_grid(size)
    AddRandom()
    AddRandom()
    save_game()
    print_grid()
    run_game_loop()


def print_grid():
    print(f"Grid: {rows} x {cols} | Score: {score}")
    for row in range(rows):
        line = grid[row * cols:(row + 1) * cols]
        print(" ".join(f"{value:5}" if value != 0 else "    ." for value in line))
    print()


def compress_line(line):
    result = [value for value in line if value != 0]
    result += [0] * (len(line) - len(result))
    return result


def merge_line(line):
    global score
    line = compress_line(line)
    for i in range(len(line) - 1):
        if line[i] != 0 and line[i] == line[i + 1]:
            line[i] *= 2
            line[i + 1] = 0
            score += line[i]
    return compress_line(line)


def move_left():
    moved = False
    for row in range(rows):
        start = row * cols
        original = grid[start:start + cols]
        merged = merge_line(original)
        if merged != original:
            moved = True
            grid[start:start + cols] = merged
    return moved


def move_right():
    moved = False
    for row in range(rows):
        start = row * cols
        original = grid[start:start + cols]
        merged = list(reversed(merge_line(list(reversed(original)))))
        if merged != original:
            moved = True
            grid[start:start + cols] = merged
    return moved


def move_up():
    moved = False
    for col in range(cols):
        original = [grid[col + row * cols] for row in range(rows)]
        merged = merge_line(original)
        if merged != original:
            moved = True
            for row in range(rows):
                grid[col + row * cols] = merged[row]
    return moved


def move_down():
    moved = False
    for col in range(cols):
        original = [grid[col + row * cols] for row in range(rows)]
        merged = list(reversed(merge_line(list(reversed(original)))))
        if merged != original:
            moved = True
            for row in range(rows):
                grid[col + row * cols] = merged[row]
    return moved


def Movement(MUI):
    if MUI == "W":
        return move_up()
    if MUI == "S":
        return move_down()
    if MUI == "A":
        return move_left()
    if MUI == "D":
        return move_right()
    return False


def GameOver():
    if any(value == 0 for value in grid):
        return False
    for row in range(rows):
        for col in range(cols - 1):
            if grid[row * cols + col] == grid[row * cols + col + 1]:
                return False
    for col in range(cols):
        for row in range(rows - 1):
            if grid[row * cols + col] == grid[(row + 1) * cols + col]:
                return False
    return True


def AddRandom():
    empty = [i for i, value in enumerate(grid) if value == 0]
    if not empty:
        return
    index = random.choice(empty)
    grid[index] = 2 if random.random() < 0.9 else 4


def run_game_loop():
    global GameEnd
    while not GameEnd:
        print("Enter W/A/S/D to move, or Q to save and quit.")
        MUI = input().upper().strip()
        if MUI == "Q":
            save_game()
            print(f"Game saved to {SAVE_FILE}. Exiting.")
            break
        if MUI in UI:
            if Movement(MUI):
                AddRandom()
                save_game()
                print_grid()
                if GameOver():
                    GameEnd = True
                    delete_save()
                    print("Game Over! Final Score:", score)
            else:
                print("Move did not change the board. Try another direction.")
        else:
            print("Incorrect input. Use W/A/S/D or Q.")


def start():
    print("Welcome to 2048 Game!")
    print("A save file is stored as 2048_save.json in this folder.")
    if load_game():
        choice = input("Saved game found. Load it? (Y/N): ").strip().upper()
        if choice == "Y":
            print_grid()
            run_game_loop()
            return
    NewGame()


if __name__ == "__main__":
    start()
