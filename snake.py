#!/usr/bin/env python3
"""
Простая CLI змейка на Python
Управление: WASD или стрелки
Выход: Q
"""

import os
import sys
import random
import time
import select
import tty
import termios


class SnakeGame:
    def __init__(self, width=20, height=10):
        self.width = width
        self.height = height
        self.snake = [(width // 2, height // 2)]
        self.direction = (1, 0)  # Вправо
        self.food = None
        self.score = 0
        self.game_over = False
        self.speed = 0.15
        self.place_food()

    def place_food(self):
        """Размещает еду в случайной позиции, не занятой змейкой."""
        while True:
            pos = (random.randint(0, self.width - 1), random.randint(0, self.height - 1))
            if pos not in self.snake:
                self.food = pos
                break

    def get_input(self):
        """Получает ввод с клавиатуры без блокировки."""
        if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
            key = sys.stdin.read(1)
            return key
        return None

    def change_direction(self, key):
        """Меняет направление движения змейки."""
        directions = {
            'w': (0, -1), 'W': (0, -1), '\x1b[A': (0, -1),  # Вверх
            's': (0, 1), 'S': (0, 1), '\x1b[B': (0, 1),     # Вниз
            'a': (-1, 0), 'A': (-1, 0), '\x1b[D': (-1, 0),  # Влево
            'd': (1, 0), 'D': (1, 0), '\x1b[C': (1, 0),     # Вправо
        }
        if key in directions:
            new_dir = directions[key]
            # Нельзя двигаться в обратном направлении
            if (new_dir[0] + self.direction[0] != 0 or
                    new_dir[1] + self.direction[1] != 0):
                self.direction = new_dir

    def move(self):
        """Двигает змейку."""
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Проверка столкновения со стенами
        if (new_head[0] < 0 or new_head[0] >= self.width or
                new_head[1] < 0 or new_head[1] >= self.height):
            self.game_over = True
            return

        # Проверка столкновения с собой
        if new_head in self.snake:
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        # Проверка поедания еды
        if new_head == self.food:
            self.score += 10
            self.place_food()
            # Увеличиваем скорость немного
            self.speed = max(0.05, self.speed - 0.002)
        else:
            self.snake.pop()

    def render(self):
        """Отрисовывает игровое поле."""
        os.system('clear' if os.name != 'nt' else 'cls')

        # Верхняя граница
        print("+" + "-" * self.width + "+")
        print(f" Счёт: {self.score} | Длина: {len(self.snake)} | Скорость: {self.speed:.2f}s")

        for y in range(self.height):
            row = "|"
            for x in range(self.width):
                if (x, y) == self.snake[0]:
                    row += "█"  # Голова
                elif (x, y) in self.snake[1:]:
                    row += "▓"  # Тело
                elif (x, y) == self.food:
                    row += "●"  # Еда
                else:
                    row += " "
            row += "|"
            print(row)

        # Нижняя граница
        print("+" + "-" * self.width + "+")
        print(" Управление: WASD/Стрелки | Выход: Q")

    def run(self):
        """Запускает игровой цикл."""
        # Сохраняем настройки терминала
        old_settings = termios.tcgetattr(sys.stdin)
        try:
            tty.setcbreak(sys.stdin.fileno())

            while not self.game_over:
                self.render()

                # Проверяем ввод
                key = self.get_input()
                if key:
                    if key.lower() == 'q':
                        break
                    # Обработка escape-последовательностей стрелок
                    if key == '\x1b':
                        key += sys.stdin.read(2)
                    self.change_direction(key)

                self.move()
                time.sleep(self.speed)

            # Финальный экран
            self.render()
            print(f"\n Игра окончена! Ваш счёт: {self.score}")
            print(" Нажмите любую клавишу для выхода...")

        finally:
            # Восстанавливаем настройки терминала
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)


def main():
    print("=" * 40)
    print("       🐍 CLI ЗМЕЙКА 🐍")
    print("=" * 40)
    print()
    print(" Управление:")
    print("   W / ↑ - Вверх")
    print("   S / ↓ - Вниз")
    print("   A / ← - Влево")
    print("   D / → - Вправо")
    print("   Q     - Выход")
    print()
    print(" Нажмите любую клавишу для начала...")

    # Ждём нажатия клавиши
    old_settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setcbreak(sys.stdin.fileno())
        sys.stdin.read(1)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

    game = SnakeGame()
    game.run()


if __name__ == "__main__":
    main()
