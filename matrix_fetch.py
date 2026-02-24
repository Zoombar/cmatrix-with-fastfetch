#!/usr/bin/env python3
import subprocess
import random
import time
import sys
from blessed import Terminal

def check_fastfetch():
    try:
        subprocess.run(['fastfetch', '--version'], capture_output=True, check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def get_fastfetch_output():
    try:
        result = subprocess.run(['fastfetch'], capture_output=True, text=True, check=True)
        return result.stdout.splitlines()
    except Exception:
        return ["Fastfetch", "Error / Not Found"]

def main():
    # Проверка перед запуском
    if not check_fastfetch():
        print("Ошибка: fastfetch не найден! Установите его.")
        return

    term = Terminal()

    # Очистка и скрытие курсора
    print(term.clear + term.hide_cursor, end='')

    try:
        height, width = term.height, term.width
        if height < 20 or width < 60:
            print("Терминал слишком маленький!")
            return

        # 1. Подготовка данных Fastfetch
        ff_lines = get_fastfetch_output()
        ff_height = len(ff_lines)
        ff_width = max(len(line) for line in ff_lines)

        start_y = (height - ff_height) // 2
        start_x = (width - ff_width) // 2

        # Карта целевых символов
        target_map = {}
        for dy, line in enumerate(ff_lines):
            for dx, char in enumerate(line):
                if char != ' ':
                    ty = start_y + dy
                    tx = start_x + dx
                    if 0 <= ty < height and 0 <= tx < width:
                        target_map[(ty, tx)] = char

        # 2. Инициализация Матрицы
        columns = [random.randint(-10, 0) for _ in range(width)]
        speeds = [random.uniform(0.5, 2.0) for _ in range(width)]
        grid = [[' ' for _ in range(width)] for _ in range(height)]

        freeze_mode = False
        fade_counter = 0
        max_fade = 30

        with term.fullscreen(), term.hidden_cursor():
            start_time = time.time()
            duration_rain = 3.0

            while True:
                # Переход к фазе сборки
                if not freeze_mode and (time.time() - start_time) > duration_rain:
                    freeze_mode = True

                # Логика дождя
                for x in range(width):
                    if not freeze_mode:
                        columns[x] += speeds[x]
                        if columns[x] > height:
                            columns[x] = random.randint(-10, -5)
                            speeds[x] = random.uniform(0.5, 2.0)

                    head_y = int(columns[x])
                    if 0 <= head_y < height:
                        grid[head_y][x] = random.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")

                    if not freeze_mode:
                        tail_y = head_y - 10
                        if tail_y >= 0:
                            grid[tail_y][x] = ' '

                # Логика сборки текста
                if freeze_mode:
                    fade_counter += 1
                    for (ty, tx), char in target_map.items():
                        if columns[tx] >= ty or fade_counter > 5:
                            grid[ty][tx] = char

                    # Очистка фона
                    if fade_counter % 2 == 0:
                        for y in range(height):
                            for x in range(width):
                                if (y, x) not in target_map:
                                    if random.random() < 0.15:
                                        grid[y][x] = ' '

                    if fade_counter > max_fade:
                        time.sleep(1.0) # Пауза перед выходом
                        break

                # Отрисовка
                frame = ""
                for y in range(height):
                    for x in range(width):
                        char = grid[y][x]
                        if (y, x) in target_map and char != ' ':
                            frame += term.bold_green(char)
                        elif char != ' ':
                            frame += term.green(char)
                        else:
                            frame += ' '
                    frame += '\n'

                print(term.move(0, 0) + frame, end='')
                time.sleep(0.05)

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(term.normal_cursor + term.clear, end='')
        print(f"Ошибка: {e}")
        return
    finally:
        # Восстановление терминала
        print(term.normal_cursor + term.clear, end='')
        sys.stdout.flush()

    # 3. Запуск fastfetch после выхода из режима fullScreen
    subprocess.run(['fastfetch'])

if __name__ == "__main__":
    main()
