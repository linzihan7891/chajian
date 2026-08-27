#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇小游戏 - 终极稳定版
无需任何额外依赖，Python 自带 tkinter 即可运行
如果闪退，请查看桌面上的 error.log 文件获取错误原因
"""

import os
import sys
import traceback

# 全局错误日志 - 闪退时自动记录原因
LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snake_error.log")

def log_error():
    """把错误写入日志文件"""
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
    except Exception:
        pass

try:
    import tkinter as tk
    import tkinter.font as tkfont
    import random
except Exception:
    log_error()
    print("缺少 tkinter 支持，请重新安装 Python（勾选 tcl/tk）")
    input("按 Enter 退出...")
    sys.exit(1)

# 游戏配置
SNAKE_SIZE = 20
GAME_WIDTH = 600
GAME_HEIGHT = 400
FPS = 140  # 毫秒


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("贪吃蛇")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=GAME_WIDTH, height=GAME_HEIGHT,
                                bg="#111111", highlightthickness=0)
        self.canvas.pack()

        self.score_label = tk.Label(root, text="得分: 0",
                                    font=("TkDefaultFont", 14, "bold"),
                                    fg="#FFFFFF", bg="#333333")
        self.score_label.pack(fill=tk.X, ipady=4)

        # 使用系统默认字体，避免字体缺失
        self.font_big = ("TkDefaultFont", 30, "bold")
        self.font_mid = ("TkDefaultFont", 14)
        self.font_small = ("TkDefaultFont", 10)

        self.root.bind("<KeyPress>", self.on_key)

        self.reset()
        self.draw_welcome()

    def reset(self):
        self.snake = [[160, 120], [140, 120], [120, 120]]
        self.dir = "Right"
        self.next_dir = "Right"
        self.food = [0, 0]
        self.score = 0
        self.running = False
        self.over = False
        self.job = None
        self.spawn_food()

    def spawn_food(self):
        while True:
            x = random.randrange(0, GAME_WIDTH - SNAKE_SIZE, SNAKE_SIZE)
            y = random.randrange(0, GAME_HEIGHT - SNAKE_SIZE, SNAKE_SIZE)
            if [x, y] not in self.snake:
                self.food = [x, y]
                break

    def on_key(self, e):
        k = e.keysym
        if k == "Up" and self.dir != "Down":
            self.next_dir = "Up"; self.try_start()
        elif k == "Down" and self.dir != "Up":
            self.next_dir = "Down"; self.try_start()
        elif k == "Left" and self.dir != "Right":
            self.next_dir = "Left"; self.try_start()
        elif k == "Right" and self.dir != "Left":
            self.next_dir = "Right"; self.try_start()
        elif k == "space":
            self.pause()
        elif k.lower() == "r":
            self.restart()
        elif k.lower() == "q":
            self.root.destroy()

    def try_start(self):
        if not self.running and not self.over:
            self.running = True
            self.tick()

    def pause(self):
        if self.over:
            return
        if self.running:
            self.running = False
            if self.job:
                self.root.after_cancel(self.job)
            self.canvas.create_text(GAME_WIDTH // 2, GAME_HEIGHT // 2,
                                    text="已暂停", font=self.font_big,
                                    fill="#FFD700", tags="pause_msg")
            self.canvas.create_text(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 34,
                                    text="按空格继续", font=self.font_mid,
                                    fill="#FFFFFF", tags="pause_msg")
        else:
            self.running = True
            self.canvas.delete("pause_msg")
            self.tick()

    def restart(self):
        if self.job:
            self.root.after_cancel(self.job)
        self.reset()
        self.draw_welcome()

    def tick(self):
        if not self.running or self.over:
            return
        self.dir = self.next_dir
        hx, hy = self.snake[0]
        if self.dir == "Up": hy -= SNAKE_SIZE
        elif self.dir == "Down": hy += SNAKE_SIZE
        elif self.dir == "Left": hx -= SNAKE_SIZE
        else: hx += SNAKE_SIZE

        if hx < 0 or hx >= GAME_WIDTH or hy < 0 or hy >= GAME_HEIGHT:
            self.game_over(); return
        head = [hx, hy]
        if head in self.snake:
            self.game_over(); return

        self.snake.insert(0, head)
        if head == self.food:
            self.score += 10
            self.score_label.config(text="得分: " + str(self.score))
            self.spawn_food()
        else:
            self.snake.pop()

        self.draw()
        self.job = self.root.after(FPS, self.tick)

    def draw(self):
        self.canvas.delete("all")
        # 网格
        for x in range(0, GAME_WIDTH, SNAKE_SIZE):
            self.canvas.create_line(x, 0, x, GAME_HEIGHT, fill="#1C1C1C")
        for y in range(0, GAME_HEIGHT, SNAKE_SIZE):
            self.canvas.create_line(0, y, GAME_WIDTH, y, fill="#1C1C1C")
        # 食物
        fx, fy = self.food
        self.canvas.create_oval(fx + 3, fy + 3, fx + SNAKE_SIZE - 3, fy + SNAKE_SIZE - 3,
                                fill="#E53935", outline="#FF8A80", width=2)
        # 蛇
        for i, (sx, sy) in enumerate(self.snake):
            color = "#66BB6A" if i == 0 else "#2E7D32"
            self.canvas.create_rectangle(sx + 1, sy + 1, sx + SNAKE_SIZE - 1, sy + SNAKE_SIZE - 1,
                                         fill=color, outline="#A5D6A7", width=1)
            if i == 0:
                self.draw_eyes(sx, sy)

    def draw_eyes(self, sx, sy):
        o = 4
        if self.dir == "Right":
            self.canvas.create_oval(sx + 12, sy + o, sx + 15, sy + o + 3, fill="white")
            self.canvas.create_oval(sx + 12, sy + 12, sx + 15, sy + 15, fill="white")
        elif self.dir == "Left":
            self.canvas.create_oval(sx + 4, sy + o, sx + 7, sy + o + 3, fill="white")
            self.canvas.create_oval(sx + 4, sy + 12, sx + 7, sy + 15, fill="white")
        elif self.dir == "Up":
            self.canvas.create_oval(sx + o, sy + 4, sx + o + 3, sy + 7, fill="white")
            self.canvas.create_oval(sx + 12, sy + 4, sx + 15, sy + 7, fill="white")
        else:
            self.canvas.create_oval(sx + o, sy + 12, sx + o + 3, sy + 15, fill="white")
            self.canvas.create_oval(sx + 12, sy + 12, sx + 15, sy + 15, fill="white")

    def draw_welcome(self):
        self.canvas.delete("all")
        cx, cy = GAME_WIDTH // 2, GAME_HEIGHT // 2
        self.canvas.create_text(cx, cy - 40, text="贪吃蛇", font=self.font_big, fill="#4CAF50")
        self.canvas.create_text(cx, cy + 10, text="按方向键开始游戏", font=self.font_mid, fill="#FFFFFF")
        self.canvas.create_text(cx, cy + 40, text="空格=暂停  R=重开  Q=退出",
                                font=self.font_small, fill="#999999")

    def game_over(self):
        self.over = True
        self.running = False
        if self.job:
            self.root.after_cancel(self.job)
        cx, cy = GAME_WIDTH // 2, GAME_HEIGHT // 2
        self.canvas.create_text(cx, cy - 30, text="游戏结束", font=self.font_big, fill="#EF5350")
        self.canvas.create_text(cx, cy + 10, text="最终得分: " + str(self.score),
                                font=self.font_mid, fill="#FFFFFF")
        self.canvas.create_text(cx, cy + 40, text="按 R 重新开始  Q 退出",
                                font=self.font_small, fill="#999999")


def main():
    try:
        root = tk.Tk()
        # 窗口居中
        w, h = GAME_WIDTH + 16, GAME_HEIGHT + 56
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        root.resizable(False, False)
        SnakeGame(root)
        root.mainloop()
    except Exception:
        log_error()
        # 尝试用消息框提示，避免闪退无声
        try:
            import tkinter.messagebox as mb
            mb.showerror("错误", "游戏启动失败，请查看 snake_error.log 文件")
        except Exception:
            pass
        input("按 Enter 退出...")
        sys.exit(1)


if __name__ == "__main__":
    main()
