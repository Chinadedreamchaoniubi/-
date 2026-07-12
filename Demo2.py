import tkinter as tk
from tkinter import messagebox
import random
import time
from collections import deque

CELL_SIZE = 20
VIEW_WIDTH = 20
VIEW_HEIGHT = 20
WORLD_WIDTH = 40
WORLD_HEIGHT = 40
UPDATE_DELAY = 120

class SnakeGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("贪吃蛇")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            self.root,
            width=CELL_SIZE * VIEW_WIDTH,
            height=CELL_SIZE * VIEW_HEIGHT,
            bg="#000000",
        )
        self.canvas.pack()

        self.start_frame = tk.Frame(self.root, bg="#000000")
        self.start_frame.place(
            x=0,
            y=0,
            width=CELL_SIZE * VIEW_WIDTH,
            height=CELL_SIZE * VIEW_HEIGHT,
        )

        start_label = tk.Label(
            self.start_frame,
            text="贪吃蛇",
            font=(None, 24, "bold"),
            fg="#FFFFFF",
            bg="#000000",
        )
        start_label.pack(pady=(40, 10))

        start_button = tk.Button(
            self.start_frame,
            text="开始游戏",
            width=12,
            height=2,
            command=self.start_game,
        )
        start_button.pack(pady=10)

        instruction_label = tk.Label(
            self.start_frame,
            text="方向键移动，Q/E切换颜色，空格键重来，/ 打开指令台",
            fg="#FFFFFF",
            bg="#000000",
        )
        instruction_label.pack(pady=(10, 0))

        self.direction = "Right"
        self.next_direction = "Right"
        self.snake = [(WORLD_WIDTH // 2, WORLD_HEIGHT // 2), (WORLD_WIDTH // 2 - 1, WORLD_HEIGHT // 2), (WORLD_WIDTH // 2 - 2, WORLD_HEIGHT // 2)]
        self.enemy_snake = []
        self.enemy_direction = None
        self.enemy_next_direction = None
        self.enemy_alive = False
        self.enemy_spawn_time = time.time() + 10
        self.extra_food = []
        self.food = None
        self.gold_food = None
        self.gold_spawn_time = time.time() + 30
        self.gold_expire_time = None
        self.score = 0
        self.running = False
        self.paused = False
        self.started = False
        self.snake_color = "#00FF00"
        self.pending_growth = 0
        self.slow_growth_remaining = 0
        self.slow_growth_last = time.time()
        self.invincible = False
        self.console_open = False
        self.console_text = ""
        self.console_message = ""
        self.console_message_expire = 0

        self.draw_start_screen()

        self.root.bind("<Key>", self.on_key_press)
        self.root.mainloop()

    def start_game(self):
        self.start_frame.destroy()
        self.running = True
        self.started = True
        self.reset_game()

    def reset_game(self):
        self.direction = "Right"
        self.next_direction = "Right"
        self.snake = [(WORLD_WIDTH // 2, WORLD_HEIGHT // 2), (WORLD_WIDTH // 2 - 1, WORLD_HEIGHT // 2), (WORLD_WIDTH // 2 - 2, WORLD_HEIGHT // 2)]
        self.enemy_snake = []
        self.enemy_direction = None
        self.enemy_next_direction = None
        self.enemy_alive = False
        self.enemy_spawn_time = time.time() + 10
        self.extra_food = []
        self.food = None
        self.gold_food = None
        self.gold_spawn_time = time.time() + 30
        self.gold_expire_time = None
        self.score = 0
        self.running = True
        self.pending_growth = 0
        self.slow_growth_remaining = 0
        self.slow_growth_last = time.time()
        self.invincible = False
        self.console_open = False
        self.console_text = ""
        self.console_message = ""
        self.console_message_expire = 0
        self.place_food()
        self.draw()
        self.root.after(UPDATE_DELAY, self.game_loop)

    def get_viewport(self):
        head_x, head_y = self.snake[0]
        view_x = max(0, min(head_x - VIEW_WIDTH // 2, WORLD_WIDTH - VIEW_WIDTH))
        view_y = max(0, min(head_y - VIEW_HEIGHT // 2, WORLD_HEIGHT - VIEW_HEIGHT))
        return view_x, view_y

    def draw_grid(self):
        for i in range(VIEW_WIDTH + 1):
            x = i * CELL_SIZE
            self.canvas.create_line(x, 0, x, VIEW_HEIGHT * CELL_SIZE, fill="#222222")
        for j in range(VIEW_HEIGHT + 1):
            y = j * CELL_SIZE
            self.canvas.create_line(0, y, VIEW_WIDTH * CELL_SIZE, y, fill="#222222")

    def draw_start_screen(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(
            0,
            0,
            CELL_SIZE * VIEW_WIDTH,
            CELL_SIZE * VIEW_HEIGHT,
            fill="#000000",
        )
        self.canvas.create_text(
            CELL_SIZE * VIEW_WIDTH // 2,
            CELL_SIZE * VIEW_HEIGHT // 2,
            text="按开始按钮进入游戏",
            fill="#FFFFFF",
            font=(None, 16, "bold"),
        )

    def place_food(self):
        available = [
            (x, y)
            for x in range(WORLD_WIDTH)
            for y in range(WORLD_HEIGHT)
            if (x, y) not in self.snake
            and (x, y) not in self.enemy_snake
            and (x, y) not in self.extra_food
            and (self.gold_food is None or (x, y) != self.gold_food)
        ]
        self.food = random.choice(available)
        self.food_type = "gold" if random.random() < 0.2 else "normal"

    def on_key_press(self, event):
        key = event.keysym
        if self.console_open:
            if key == "Escape":
                self.console_open = False
                if self.running:
                    self.paused = False
            elif key == "Return":
                self.handle_console_command()
            elif key == "BackSpace":
                self.console_text = self.console_text[:-1]
            elif event.char and event.char.isprintable():
                self.console_text += event.char
            return

        if key == "slash":
            self.console_open = True
            self.console_text = ""
            if self.running:
                self.paused = True
            return

        if key == "Up" and self.direction != "Down":
            self.next_direction = "Up"
        elif key == "Down" and self.direction != "Up":
            self.next_direction = "Down"
        elif key == "Left" and self.direction != "Right":
            self.next_direction = "Left"
        elif key == "Right" and self.direction != "Left":
            self.next_direction = "Right"
        elif key == "space":
            if not self.running:
                self.reset_game()
        elif key == "q" or key == "Q":
            self.snake_color = "#FFD700"
        elif key == "e" or key == "E":
            self.snake_color = "#00FF00"

    def game_loop(self):
        if not self.running:
            return
        if self.paused:
            self.draw()
            self.root.after(UPDATE_DELAY, self.game_loop)
            return
        self.update_slow_growth()
        self.update_gold_apple()
        self.direction = self.next_direction
        self.move_snake()
        if not self.running:
            return
        self.update_enemy()
        self.draw()
        if self.running:
            self.root.after(UPDATE_DELAY, self.game_loop)

    def update_slow_growth(self):
        if self.slow_growth_remaining <= 0:
            return
        now = time.time()
        elapsed = now - self.slow_growth_last
        while elapsed >= 1.0 and self.slow_growth_remaining > 0:
            self.pending_growth += 1
            self.slow_growth_remaining -= 1
            self.slow_growth_last += 1.0
            elapsed = now - self.slow_growth_last

    def update_gold_apple(self):
        now = time.time()
        if self.gold_food is None and now >= self.gold_spawn_time:
            self.gold_food = self.spawn_gold_food()
            self.gold_expire_time = now + 10
        elif self.gold_food is not None and now >= self.gold_expire_time:
            self.gold_food = None
            self.gold_expire_time = None
            self.gold_spawn_time = now + 30

    def spawn_gold_food(self):
        available = [
            (x, y)
            for x in range(WORLD_WIDTH)
            for y in range(WORLD_HEIGHT)
            if (x, y) not in self.snake
            and (x, y) not in self.enemy_snake
            and (x, y) not in self.extra_food
            and (self.food is None or (x, y) != self.food)
        ]
        if not available:
            return None
        return random.choice(available)

    def move_snake(self):
        head_x, head_y = self.snake[0]
        if self.direction == "Up":
            head_y -= 1
        elif self.direction == "Down":
            head_y += 1
        elif self.direction == "Left":
            head_x -= 1
        elif self.direction == "Right":
            head_x += 1

        new_head = (head_x, head_y)
        if head_x < 0 or head_x >= WORLD_WIDTH or head_y < 0 or head_y >= WORLD_HEIGHT:
            if self.invincible:
                self.auto_turn_from_wall()
                head_x, head_y = self.snake[0]
                if self.direction == "Up":
                    head_y -= 1
                elif self.direction == "Down":
                    head_y += 1
                elif self.direction == "Left":
                    head_x -= 1
                elif self.direction == "Right":
                    head_x += 1
                new_head = (head_x, head_y)
            else:
                self.game_over()
                return

        if new_head in self.snake:
            if self.invincible:
                if not self.is_head_fully_surrounded():
                    safe_dir = self.find_safe_direction()
                    if safe_dir:
                        self.direction = safe_dir
                        self.next_direction = safe_dir
                        dx, dy = {
                            "Up": (0, -1),
                            "Down": (0, 1),
                            "Left": (-1, 0),
                            "Right": (1, 0),
                        }[self.direction]
                        head_x, head_y = self.snake[0][0] + dx, self.snake[0][1] + dy
                        new_head = (head_x, head_y)
                        if new_head in self.snake and not self.is_head_fully_surrounded():
                            self.game_over()
                            return
                    else:
                        self.game_over()
                        return
            else:
                self.game_over()
                return

        if self.enemy_alive and new_head in self.enemy_snake:
            if self.invincible:
                self.convert_enemy_to_apples()
                return
            self.game_over()
            return

        self.snake.insert(0, new_head)
        if new_head in self.extra_food:
            self.extra_food.remove(new_head)
            self.score += 1
        elif new_head == self.food:
            self.score += 1
            self.place_food()
        elif self.gold_food is not None and new_head == self.gold_food:
            self.score += 2
            self.slow_growth_remaining += 10
            self.slow_growth_last = time.time()
            self.gold_food = None
            self.gold_expire_time = None
            self.gold_spawn_time = time.time() + 30
        elif self.pending_growth > 0:
            self.pending_growth -= 1
        else:
            self.snake.pop()

    def draw(self):
        self.canvas.delete("all")
        self.draw_grid()
        view_x, view_y = self.get_viewport()

        for idx, (x, y) in enumerate(self.snake):
            if view_x <= x < view_x + VIEW_WIDTH and view_y <= y < view_y + VIEW_HEIGHT:
                vx = x - view_x
                vy = y - view_y
                if idx == 0:
                    self.draw_head(vx, vy, self.direction)
                elif idx == len(self.snake) - 1:
                    tail_color = "#003300" if self.snake_color == "#00FF00" else "#663300"
                    self.draw_cell(vx, vy, tail_color)
                else:
                    self.draw_cell(vx, vy, self.snake_color)

        if self.enemy_alive:
            for idx, (x, y) in enumerate(self.enemy_snake):
                if view_x <= x < view_x + VIEW_WIDTH and view_y <= y < view_y + VIEW_HEIGHT:
                    vx = x - view_x
                    vy = y - view_y
                    if idx == 0:
                        self.draw_head(vx, vy, self.enemy_direction, color="#FF88FF")
                    elif idx == len(self.enemy_snake) - 1:
                        self.draw_cell(vx, vy, "#550055")
                    else:
                        self.draw_cell(vx, vy, "#880088")

        for fx, fy in self.extra_food:
            if view_x <= fx < view_x + VIEW_WIDTH and view_y <= fy < view_y + VIEW_HEIGHT:
                self.draw_cell(fx - view_x, fy - view_y, "#FF4500")

        if self.food:
            fx, fy = self.food
            if view_x <= fx < view_x + VIEW_WIDTH and view_y <= fy < view_y + VIEW_HEIGHT:
                self.draw_cell(fx - view_x, fy - view_y, "#FF0000")
            self.draw_apple_arrow(view_x, view_y, fx, fy, "#FF0000")

        if self.gold_food:
            gfx, gfy = self.gold_food
            if view_x <= gfx < view_x + VIEW_WIDTH and view_y <= gfy < view_y + VIEW_HEIGHT:
                self.draw_cell(gfx - view_x, gfy - view_y, "#FFD700")
            self.draw_apple_arrow(view_x, view_y, gfx, gfy, "#FFFF00")

        self.canvas.create_text(
            60,
            10,
            text=f"得分: {self.score}",
            fill="#FFFFFF",
            font=(None, 12, "bold"),
            anchor="n",
        )

        if self.gold_food and self.gold_expire_time:
            remaining = int(max(0, self.gold_expire_time - time.time()))
            self.canvas.create_text(
                CELL_SIZE * VIEW_WIDTH - 10,
                10,
                text=f"金苹果消失: {remaining}s",
                fill="#FFFF00",
                font=(None, 12, "bold"),
                anchor="ne",
            )

        if self.console_message and time.time() < self.console_message_expire:
            self.canvas.create_text(
                CELL_SIZE * VIEW_WIDTH // 2,
                CELL_SIZE * VIEW_HEIGHT - 20,
                text=self.console_message,
                fill="#FFFF00",
                font=(None, 12, "bold"),
                justify="center",
            )

        if self.console_open:
            self.draw_console_overlay()

    def draw_head(self, x, y, direction, color="#FFFFFF"):
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#111111")
        eye_r = CELL_SIZE * 0.12
        cx = x1 + CELL_SIZE / 2
        cy = y1 + CELL_SIZE / 2
        if direction == "Up":
            e1 = (cx - CELL_SIZE * 0.18, y1 + CELL_SIZE * 0.25)
            e2 = (cx + CELL_SIZE * 0.18, y1 + CELL_SIZE * 0.25)
        elif direction == "Down":
            e1 = (cx - CELL_SIZE * 0.18, y2 - CELL_SIZE * 0.25)
            e2 = (cx + CELL_SIZE * 0.18, y2 - CELL_SIZE * 0.25)
        elif direction == "Left":
            e1 = (x1 + CELL_SIZE * 0.25, cy - CELL_SIZE * 0.18)
            e2 = (x1 + CELL_SIZE * 0.25, cy + CELL_SIZE * 0.18)
        else:  # Right
            e1 = (x2 - CELL_SIZE * 0.25, cy - CELL_SIZE * 0.18)
            e2 = (x2 - CELL_SIZE * 0.25, cy + CELL_SIZE * 0.18)
        self.canvas.create_oval(e1[0] - eye_r, e1[1] - eye_r, e1[0] + eye_r, e1[1] + eye_r, fill="#000000")
        self.canvas.create_oval(e2[0] - eye_r, e2[1] - eye_r, e2[0] + eye_r, e2[1] + eye_r, fill="#000000")

    def spawn_enemy(self):
        length = random.randint(3, 6)
        direction = random.choice(["Up", "Down", "Left", "Right"])
        head_x = random.randint(length, WORLD_WIDTH - length - 1)
        head_y = random.randint(length, WORLD_HEIGHT - length - 1)
        snake = [(head_x, head_y)]
        for i in range(1, length):
            if direction == "Up":
                snake.append((head_x, head_y + i))
            elif direction == "Down":
                snake.append((head_x, head_y - i))
            elif direction == "Left":
                snake.append((head_x + i, head_y))
            else:
                snake.append((head_x - i, head_y))
        if any(segment in self.snake or segment in self.extra_food or segment == self.food or segment == self.gold_food for segment in snake):
            return None
        return snake, direction

    def update_enemy(self):
        now = time.time()
        if not self.enemy_alive and now >= self.enemy_spawn_time:
            spawned = self.spawn_enemy()
            if spawned:
                self.enemy_snake, self.enemy_direction = spawned
                self.enemy_next_direction = self.enemy_direction
                self.enemy_alive = True
            else:
                self.enemy_spawn_time = now + 2
                return

        if not self.enemy_alive:
            return

        self.choose_enemy_direction()
        self.enemy_direction = self.enemy_next_direction
        self.move_enemy()

    def choose_enemy_direction(self):
        head = self.enemy_snake[0]
        target = self.snake[0]
        blocked = set(self.enemy_snake[:-1])
        blocked.update(self.snake[1:])
        blocked.update(self.extra_food)
        if self.food is not None:
            blocked.add(self.food)
        if self.gold_food is not None:
            blocked.add(self.gold_food)

        path = self.find_path(head, target, blocked)
        if path and len(path) > 1:
            self.enemy_next_direction = self.get_direction_from_move(head, path[1])
            return

        self.enemy_next_direction = self.choose_random_safe_enemy_direction()

    def find_path(self, start, goal, blocked):
        queue = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            x, y = path[-1]
            if (x, y) == goal:
                return path
            for direction, (dx, dy) in [("Up", (0, -1)), ("Down", (0, 1)), ("Left", (-1, 0)), ("Right", (1, 0))]:
                nx, ny = x + dx, y + dy
                neighbor = (nx, ny)
                if nx < 0 or nx >= WORLD_WIDTH or ny < 0 or ny >= WORLD_HEIGHT:
                    continue
                if neighbor in visited:
                    continue
                if neighbor in blocked and neighbor != goal:
                    continue
                visited.add(neighbor)
                queue.append(path + [neighbor])
        return None

    def get_direction_from_move(self, source, dest):
        sx, sy = source
        dx, dy = dest
        if dx == sx and dy == sy - 1:
            return "Up"
        if dx == sx and dy == sy + 1:
            return "Down"
        if dx == sx - 1 and dy == sy:
            return "Left"
        if dx == sx + 1 and dy == sy:
            return "Right"
        return self.enemy_direction or "Up"

    def choose_random_safe_enemy_direction(self):
        head_x, head_y = self.enemy_snake[0]
        fallback = self.enemy_direction or "Up"
        directions = ["Up", "Down", "Left", "Right"]
        random.shuffle(directions)
        for direction in directions:
            if direction == "Up" and self.enemy_direction == "Down":
                continue
            if direction == "Down" and self.enemy_direction == "Up":
                continue
            if direction == "Left" and self.enemy_direction == "Right":
                continue
            if direction == "Right" and self.enemy_direction == "Left":
                continue
            nx, ny = head_x, head_y
            if direction == "Up":
                ny -= 1
            elif direction == "Down":
                ny += 1
            elif direction == "Left":
                nx -= 1
            elif direction == "Right":
                nx += 1
            if nx < 0 or nx >= WORLD_WIDTH or ny < 0 or ny >= WORLD_HEIGHT:
                continue
            if (nx, ny) in self.enemy_snake[:-1]:
                continue
            return direction
        return fallback

    def move_enemy(self):
        head_x, head_y = self.enemy_snake[0]
        if self.enemy_direction == "Up":
            head_y -= 1
        elif self.enemy_direction == "Down":
            head_y += 1
        elif self.enemy_direction == "Left":
            head_x -= 1
        elif self.enemy_direction == "Right":
            head_x += 1

        new_head = (head_x, head_y)
        if new_head in self.snake:
            self.convert_enemy_to_apples()
            return
        if new_head in self.enemy_snake[:-1] or head_x < 0 or head_x >= WORLD_WIDTH or head_y < 0 or head_y >= WORLD_HEIGHT:
            self.enemy_alive = False
            self.enemy_spawn_time = time.time() + 5
            return

        self.enemy_snake.insert(0, new_head)
        self.enemy_snake.pop()

    def convert_enemy_to_apples(self):
        self.extra_food.extend(self.enemy_snake)
        self.enemy_alive = False
        self.enemy_spawn_time = time.time() + 20

    def draw_cell(self, x, y, color):
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#111111")

    def draw_apple_arrow(self, view_x, view_y, fx, fy, color):
        center_x = VIEW_WIDTH * CELL_SIZE / 2
        center_y = VIEW_HEIGHT * CELL_SIZE / 2
        target_x = (fx - view_x + 0.5) * CELL_SIZE
        target_y = (fy - view_y + 0.5) * CELL_SIZE
        dx = target_x - center_x
        dy = target_y - center_y
        if dx == 0 and dy == 0:
            return
        length = (dx * dx + dy * dy) ** 0.5
        dx /= length
        dy /= length
        edge_x = center_x + dx * (VIEW_WIDTH * CELL_SIZE / 2 - 10)
        edge_y = center_y + dy * (VIEW_HEIGHT * CELL_SIZE / 2 - 10)
        self.canvas.create_line(
            center_x,
            center_y,
            edge_x,
            edge_y,
            fill=color,
            width=3,
            arrow=tk.LAST,
        )

    def draw_console_overlay(self):
        width = VIEW_WIDTH * CELL_SIZE
        height = VIEW_HEIGHT * CELL_SIZE
        self.canvas.create_rectangle(
            20,
            height - 100,
            width - 20,
            height - 20,
            fill="#111111",
            outline="#FFFFFF",
            width=2,
        )
        self.canvas.create_text(
            width // 2,
            height - 80,
            text="输入指令：/无敌 或 /wudi 或 /变长N格",
            fill="#FFFFFF",
            font=(None, 12, "bold"),
            justify="center",
        )
        self.canvas.create_text(
            width // 2,
            height - 50,
            text=self.console_text + "|",
            fill="#FFFF00",
            font=(None, 14, "bold"),
            justify="center",
        )

    def auto_turn_from_wall(self):
        if self.direction == "Up":
            self.direction = "Right"
            self.next_direction = "Right"
        elif self.direction == "Down":
            self.direction = "Left"
            self.next_direction = "Left"
        elif self.direction == "Left":
            self.direction = "Up"
            self.next_direction = "Up"
        elif self.direction == "Right":
            self.direction = "Down"
            self.next_direction = "Down"

    def is_head_fully_surrounded(self):
        head_x, head_y = self.snake[0]
        neighbors = [
            (head_x - 1, head_y - 1),
            (head_x, head_y - 1),
            (head_x + 1, head_y - 1),
            (head_x - 1, head_y),
            (head_x + 1, head_y),
            (head_x - 1, head_y + 1),
            (head_x, head_y + 1),
            (head_x + 1, head_y + 1),
        ]
        for nx, ny in neighbors:
            if nx < 0 or nx >= WORLD_WIDTH or ny < 0 or ny >= WORLD_HEIGHT:
                continue
            if (nx, ny) not in self.snake and (nx, ny) not in self.enemy_snake:
                return False
        return True

    def find_safe_direction(self):
        directions = ["Up", "Down", "Left", "Right"]
        for direction in directions:
            if direction == "Up" and self.direction == "Down":
                continue
            if direction == "Down" and self.direction == "Up":
                continue
            if direction == "Left" and self.direction == "Right":
                continue
            if direction == "Right" and self.direction == "Left":
                continue
            head_x, head_y = self.snake[0]
            if direction == "Up":
                head_y -= 1
            elif direction == "Down":
                head_y += 1
            elif direction == "Left":
                head_x -= 1
            elif direction == "Right":
                head_x += 1
            if 0 <= head_x < WORLD_WIDTH and 0 <= head_y < WORLD_HEIGHT:
                if (head_x, head_y) not in self.snake and (head_x, head_y) not in self.enemy_snake:
                    return direction
        return None

    def handle_console_command(self):
        command = self.console_text.strip().lower()
        if command in ("wudi", "无敌"):
            self.invincible = True
            self.set_console_message("已启用无敌模式")
        elif command in ("变长_格", "变长", "grow"):
            self.apply_growth_command(1)
        elif command.startswith("变长_"):
            amount_str = command[3:]
            if amount_str.isdigit() and int(amount_str) > 0:
                self.apply_growth_command(int(amount_str))
            else:
                self.set_console_message("命令格式错误，应为变长N格或变长_N")
        elif command.startswith("变长") and command.endswith("格"):
            amount_str = command[2:-1]
            if amount_str.isdigit() and int(amount_str) > 0:
                self.apply_growth_command(int(amount_str))
            else:
                self.set_console_message("命令格式错误，应为变长N格或变长_N")
        elif command in ("exit", "退出", "cancel", "取消"):
            self.set_console_message("已取消指令台")
        else:
            self.set_console_message("未知指令：" + self.console_text)
        self.console_open = False
        self.console_text = ""
        if self.running:
            self.paused = False

    def apply_growth_command(self, amount):
        self.pending_growth += amount
        self.score += amount
        self.set_console_message(f"已变长{amount}格，得分+{amount}")

    def set_console_message(self, message):
        self.console_message = message
        self.console_message_expire = time.time() + 2.0

    def game_over(self):
        self.running = False
        self.canvas.delete("all")
        self.canvas.create_rectangle(
            10,
            10,
            CELL_SIZE * VIEW_WIDTH - 10,
            CELL_SIZE * VIEW_HEIGHT - 10,
            fill="#000000",
            outline="#FFFFFF",
            width=3,
        )
        self.canvas.create_text(
            CELL_SIZE * VIEW_WIDTH // 2,
            CELL_SIZE * VIEW_HEIGHT // 2 - 25,
            text="你死了 OVO",
            fill="#FF4444",
            font=(None, 26, "bold"),
            justify="center",
        )
        self.canvas.create_text(
            CELL_SIZE * VIEW_WIDTH // 2,
            CELL_SIZE * VIEW_HEIGHT // 2 + 5,
            text=f"得分: {self.score}",
            fill="#FFFFFF",
            font=(None, 16, "bold"),
            justify="center",
        )
        self.canvas.create_text(
            CELL_SIZE * VIEW_WIDTH // 2,
            CELL_SIZE * VIEW_HEIGHT // 2 + 35,
            text="按 空格 重来",
            fill="#FFFF00",
            font=(None, 14, "bold"),
            justify="center",
        )
        self.canvas.update()


if __name__ == "__main__":
    SnakeGame()
