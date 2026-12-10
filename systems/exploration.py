"""
Модуль для коридорных данжей (подземелий)
С пошаговым движением и проверкой линии видимости (Line of Sight)
"""

import pygame
import random
import math
import os
from collections import deque
from config import *

# Константы для исследования
EXPLORE_WIDTH = 2016
EXPLORE_HEIGHT = 3024

# Цвета для данжа
COLOR_DUNGEON = (20, 20, 30)
COLOR_WALL = (40, 40, 50)
COLOR_FLOOR = (60, 60, 70)
COLOR_PATH = (80, 70, 60)
COLOR_MOB = (150, 50, 50)
COLOR_MOB_BORDER = (200, 100, 100)
COLOR_BOSS = (200, 50, 50)
COLOR_BOSS_BORDER = (255, 200, 50)
COLOR_PLAYER = (50, 100, 200)
COLOR_OBSTACLE = (80, 60, 40)


# ===== ФУНКЦИЯ ЛИНИИ ВИДИМОСТИ =====
def has_line_of_sight(collision_map, x1, y1, x2, y2, step=15):
    """Проверяет, есть ли прямая видимость между двумя точками (не мешают ли стены)."""
    dx = x2 - x1
    dy = y2 - y1
    distance = math.hypot(dx, dy)

    if distance == 0:
        return True

    steps = int(distance / step)
    if steps == 0:
        steps = 1

    for i in range(1, steps):
        t = i / steps
        check_x = int(x1 + dx * t)
        check_y = int(y1 + dy * t)

        try:
            color = collision_map.get_at((check_x, check_y))
            if color[0] < 50 and color[1] < 50 and color[2] < 50:
                return False
        except:
            return False

    return True


class Mob:
    """Класс для мобов на карте"""

    def __init__(self, x, y, enemy_name, level=1, collision_map=None):
        self.x = x
        self.y = y
        self.enemy_name = enemy_name
        self.level = level
        self.collision_map = collision_map
        self.size = int(32 * 2.5)  # 80 пикселей
        self.tile_size = 48
        self.aggro_range = 8
        self.animation_offset = 0
        self.animation_speed = 0.1
        self.animation_timer = random.uniform(0, 6.28)
        self.is_alive = True

        # ===== ПАРАМЕТРЫ ПОКАЧИВАНИЯ =====
        self.walk_sway = 0
        self.walk_sway_timer = random.uniform(0, 6.28)

        self.map_sprite = None
        try:
            from entities import enemies as враги
            enemy_data = враги.враги.get(enemy_name, {})
            sprite_path = enemy_data.get("спрайт")
            if sprite_path:
                img = pygame.image.load(sprite_path).convert_alpha()
                self.map_sprite = pygame.transform.scale(img, (self.size, self.size))
        except Exception:
            pass

    def is_wall(self, x, y):
        if not self.collision_map: return False
        if x < 0 or x >= self.collision_map.get_width() or y < 0 or y >= self.collision_map.get_height(): return True
        try:
            color = self.collision_map.get_at((int(x), int(y)))
            return color[0] < 50 and color[1] < 50 and color[2] < 50
        except: return True

    def get_tile(self):
        return (self.x // self.tile_size, self.y // self.tile_size)

    def move_to_tile(self, target_tile_x, target_tile_y):
        new_pixel_x = target_tile_x * self.tile_size + self.tile_size // 2
        new_pixel_y = target_tile_y * self.tile_size + self.tile_size // 2
        if not self.is_wall(new_pixel_x, new_pixel_y):
            self.x = new_pixel_x
            self.y = new_pixel_y
            return True
        return False

    def update_animation(self):
        self.animation_timer += self.animation_speed
        self.animation_offset = math.sin(self.animation_timer) * 3

        # Покачивание (синусоида от -4 до 4 пикселей)
        self.walk_sway_timer += 0.04
        self.walk_sway = math.sin(self.walk_sway_timer) * 4

    def get_rect(self):
        return pygame.Rect(self.x - self.size // 2, self.y - self.size // 2, self.size, self.size)

    def check_collision(self, player_rect):
        return self.get_rect().colliderect(player_rect)

    def draw(self, screen, camera_x, camera_y):
        # Применяем смещение walk_sway к screen_x
        screen_x = self.x - camera_x + self.walk_sway
        screen_y = self.y - camera_y + self.animation_offset
        view_w, view_h = screen.get_size()

        if -self.size <= screen_x <= view_w + self.size and -self.size <= screen_y <= view_h + self.size:
            if self.map_sprite:
                rect = self.map_sprite.get_rect(center=(screen_x, screen_y))
                screen.blit(self.map_sprite, rect)
            else:
                pygame.draw.rect(screen, COLOR_MOB, (screen_x - self.size // 2, screen_y - self.size // 2, self.size, self.size))
                pygame.draw.rect(screen, COLOR_MOB_BORDER, (screen_x - self.size // 2, screen_y - self.size // 2, self.size, self.size), 2)
                eye_size = 6
                pygame.draw.circle(screen, (255, 255, 255), (screen_x - 8, screen_y - 8), eye_size)
                pygame.draw.circle(screen, (255, 255, 255), (screen_x + 8, screen_y - 8), eye_size)
                pygame.draw.circle(screen, (0, 0, 0), (screen_x - 8, screen_y - 8), eye_size // 2)
                pygame.draw.circle(screen, (0, 0, 0), (screen_x + 8, screen_y - 8), eye_size // 2)


class Boss:
    """Класс для босса на карте"""

    def __init__(self, x, y, boss_name, collision_map=None):
        self.x = x
        self.y = y
        self.boss_name = boss_name
        self.collision_map = collision_map
        self.size = int(64 * 2.5)  # 160 пикселей
        self.tile_size = 48
        self.aggro_range = 15
        self.animation_offset = 0
        self.animation_speed = 0.08
        self.animation_timer = random.uniform(0, 6.28)
        self.defeated = False

        # ===== ПАРАМЕТРЫ ПОКАЧИВАНИЯ =====
        self.walk_sway = 0
        self.walk_sway_timer = random.uniform(0, 6.28)

        self.map_sprite = None
        try:
            from entities import enemies as враги
            enemy_data = враги.враги.get(boss_name, {})
            sprite_path = enemy_data.get("спрайт")
            if sprite_path:
                img = pygame.image.load(sprite_path).convert_alpha()
                self.map_sprite = pygame.transform.scale(img, (self.size, self.size))
        except Exception:
            pass

    def is_wall(self, x, y):
        if not self.collision_map: return False
        if x < 0 or x >= self.collision_map.get_width() or y < 0 or y >= self.collision_map.get_height(): return True
        try:
            color = self.collision_map.get_at((int(x), int(y)))
            return color[0] < 50 and color[1] < 50 and color[2] < 50
        except: return True

    def get_tile(self):
        return (self.x // self.tile_size, self.y // self.tile_size)

    def move_to_tile(self, target_tile_x, target_tile_y):
        new_pixel_x = target_tile_x * self.tile_size + self.tile_size // 2
        new_pixel_y = target_tile_y * self.tile_size + self.tile_size // 2
        if not self.is_wall(new_pixel_x, new_pixel_y):
            self.x = new_pixel_x
            self.y = new_pixel_y
            return True
        return False

    def update_animation(self):
        self.animation_timer += self.animation_speed
        self.animation_offset = math.sin(self.animation_timer) * 3

        # Покачивание для босса (помедленнее и посильнее)
        self.walk_sway_timer += 0.02
        self.walk_sway = math.sin(self.walk_sway_timer) * 6

    def get_rect(self):
        return pygame.Rect(self.x - self.size // 2, self.y - self.size // 2, self.size, self.size)

    def check_collision(self, player_rect):
        return self.get_rect().colliderect(player_rect)

    def draw(self, screen, camera_x, camera_y):
        if self.defeated: return
        screen_x = self.x - camera_x + self.walk_sway
        screen_y = self.y - camera_y + self.animation_offset
        view_w, view_h = screen.get_size()

        if -self.size <= screen_x <= view_w + self.size and -self.size <= screen_y <= view_h + self.size:
            if self.map_sprite:
                rect = self.map_sprite.get_rect(center=(screen_x, screen_y))
                screen.blit(self.map_sprite, rect)
            else:
                pygame.draw.rect(screen, COLOR_BOSS, (screen_x - self.size // 2, screen_y - self.size // 2, self.size, self.size))
                pygame.draw.rect(screen, COLOR_BOSS_BORDER, (screen_x - self.size // 2, screen_y - self.size // 2, self.size, self.size), 3)
                crown_points = [(screen_x, screen_y - self.size // 2 - 10), (screen_x - 15, screen_y - self.size // 2), (screen_x + 15, screen_y - self.size // 2)]
                pygame.draw.polygon(screen, (255, 200, 50), crown_points)
                eye_size = 10
                pygame.draw.circle(screen, (255, 255, 255), (screen_x - 12, screen_y - 12), eye_size)
                pygame.draw.circle(screen, (255, 255, 255), (screen_x + 12, screen_y - 12), eye_size)
                pygame.draw.circle(screen, (0, 0, 0), (screen_x - 12, screen_y - 12), eye_size // 2)
                pygame.draw.circle(screen, (0, 0, 0), (screen_x + 12, screen_y - 12), eye_size // 2)

            font = pygame.font.Font(None, 16)
            name_text = font.render(self.boss_name.replace('_', ' '), True, (255, 200, 50))
            name_x = screen_x - name_text.get_width() // 2
            name_y = screen_y - self.size // 2 - 25
            for ox, oy in [(name_x - 1, name_y), (name_x + 1, name_y), (name_x, name_y - 1), (name_x, name_y + 1)]:
                screen.blit(name_text, (ox, oy))
            screen.blit(name_text, (name_x, name_y))


# ... (Класс ExplorationZone оставьте как был, он в порядке) ...


class ExplorationZone:
    """Класс для управления данжем"""

    def __init__(self, width, height, background_color=None, collision_map_path=None, visual_map_path=None):
        self.width = width
        self.height = height
        self.background_color = background_color or COLOR_DUNGEON
        self.tile_size = 48
        self.collision_map = None
        self.visual_map = None
        self.visual_map_path = visual_map_path
        self.scaled_visual_map = None

        if collision_map_path:
            try:
                self.collision_map = pygame.image.load(collision_map_path).convert()
                self.width = self.collision_map.get_width()
                self.height = self.collision_map.get_height()
                print(f"✅ Загружена карта коллизий: {self.width}x{self.height}")
            except Exception as e:
                print(f"❌ Ошибка загрузки карты коллизий: {e}")

        if visual_map_path:
            try:
                self.visual_map = pygame.image.load(visual_map_path).convert()
                print(f"✅ Загружена визуальная карта: {self.visual_map.get_size()}")
            except Exception as e:
                print(f"⚠️ Визуальная карта не загружена: {e}")

        self.mobs = []
        self.bosses = []
        self.obstacles = []

        if self.collision_map:
            self.player_x, self.player_y = self._find_start_position()
        else:
            self.player_x = width // 2
            self.player_y = height // 2

        self._align_to_grid()
        self.player_size = int(32 * 2.5)  # 80 пикселей

        self.is_moving = False
        self.move_progress = 0
        self.move_speed = 0.15
        self.start_x = self.player_x
        self.start_y = self.player_y
        self.target_x = self.player_x
        self.target_y = self.player_y

        self.is_player_turn = True
        self.enemies_moved = False
        self.camera_x = 0
        self.camera_y = 0
        self.in_battle = False

        # ===== МАРКЕРЫ =====
        self.chest_pos = None
        self.exit_pos = None
        if self.collision_map:
            self.chest_pos = self._find_marker_pos((0, 255, 255))  # голубой = сундук
            self.exit_pos = self._find_marker_pos((255, 0, 128))     # розовый = выход

        self.player_animation_offset = 0
        self.player_animation_timer = 0
        # ===== ОЧЕРЕДЬ ХОДОВ МОБОВ =====
        self.enemy_turn_queue = []  # Список мобов, которые должны сходить
        self.enemy_turn_timer = 0  # Задержка между ходами (для визуала)
        self.enemy_turn_delay = 5  # 5 кадров между ходами (можно уменьшить до 2-3)

        # Спрайт игрока
        self.player_sprite = None
        try:
            img = pygame.image.load("assets/player/player.png").convert_alpha()
            self.player_sprite = pygame.transform.scale(img, (self.player_size, self.player_size))
        except Exception as e:
            print(f"⚠️ Спрайт игрока не загружен: {e}")

    def _find_marker_pos(self, color, tolerance=30):
        """Ищет координаты маркера по цвету на карте коллизий."""
        if not self.collision_map:
            return None

        for y in range(self.height):
            for x in range(self.width):
                try:
                    c = self.collision_map.get_at((x, y))
                    if (abs(c[0] - color[0]) < tolerance and
                        abs(c[1] - color[1]) < tolerance and
                        abs(c[2] - color[2]) < tolerance):
                        return (x // self.tile_size, y // self.tile_size)
                except:
                    continue
        return None

    def _align_to_grid(self):
        self.player_x = (self.player_x // self.tile_size) * self.tile_size + self.tile_size // 2
        self.player_y = (self.player_y // self.tile_size) * self.tile_size + self.tile_size // 2

    def _find_start_position(self):
        print("🔍 Поиск стартовой позиции...")
        for y in range(self.height):
            for x in range(self.width):
                try:
                    color = self.collision_map.get_at((x, y))
                    if color[1] > 200 and color[0] < 100 and color[2] < 100:
                        tile_x = x // self.tile_size
                        tile_y = y // self.tile_size
                        center_x = tile_x * self.tile_size + self.tile_size // 2
                        center_y = tile_y * self.tile_size + self.tile_size // 2
                        print(f"   ✅ Стартовая позиция: ({center_x}, {center_y})")
                        return center_x, center_y
                except: continue
        return self.width // 2, self.height // 2

    def is_wall(self, x, y):
        if not self.collision_map: return False
        if x < 0 or x >= self.width or y < 0 or y >= self.height: return True
        try:
            color = self.collision_map.get_at((int(x), int(y)))
            return color[0] < 50 and color[1] < 50 and color[2] < 50
        except: return True

    def get_player_tile(self):
        return (self.player_x // self.tile_size, self.player_y // self.tile_size)

    def try_move_to_tile(self, target_tile_x, target_tile_y):
        if self.is_moving or not self.is_player_turn: return False
        if target_tile_x < 0 or target_tile_x >= self.width // self.tile_size: return False
        if target_tile_y < 0 or target_tile_y >= self.height // self.tile_size: return False

        target_pixel_x = target_tile_x * self.tile_size + self.tile_size // 2
        target_pixel_y = target_tile_y * self.tile_size + self.tile_size // 2
        if self.is_wall(target_pixel_x, target_pixel_y): return False

        self.start_x = self.player_x
        self.start_y = self.player_y
        self.target_x = target_pixel_x
        self.target_y = target_pixel_y
        self.is_moving = True
        self.move_progress = 0
        return True

    def update_movement(self):
        if not self.is_moving: return
        self.move_progress += self.move_speed
        if self.move_progress >= 1:
            self.player_x = self.target_x
            self.player_y = self.target_y
            self.is_moving = False
            self.move_progress = 0
            self.is_player_turn = False
            self.enemies_moved = False
            self.enemy_turn_queue = []  # <--- ОЧИЩАЕМ ОЧЕРЕДЬ
            self.enemy_turn_timer = 0  # <--- СБРАСЫВАЕМ ТАЙМЕР
        else:
            t = self.move_progress
            t = 1 - (1 - t) ** 2
            self.player_x = self.start_x + (self.target_x - self.start_x) * t
            self.player_y = self.start_y + (self.target_y - self.start_y) * t

    def move_enemy_towards_player(self, enemy):
        """Двигает моба к игроку. Моб может встать на клетку игрока — тогда начнётся бой."""
        aggro_range = getattr(enemy, 'aggro_range', 8)
        enemy_tile = enemy.get_tile()
        player_tile = self.get_player_tile()

        dx_cells = abs(enemy_tile[0] - player_tile[0])
        dy_cells = abs(enemy_tile[1] - player_tile[1])

        if dx_cells == 0 and dy_cells == 0:
            return False

        if dx_cells > aggro_range or dy_cells > aggro_range:
            return False

        if not has_line_of_sight(self.collision_map, enemy.x, enemy.y, self.player_x, self.player_y):
            return False

        if isinstance(enemy, Boss) and enemy.defeated:
            return False

        # ===== ДИАГОНАЛЬ =====
        dx = 0
        dy = 0
        if player_tile[0] > enemy_tile[0]:
            dx = 1
        elif player_tile[0] < enemy_tile[0]:
            dx = -1

        if player_tile[1] > enemy_tile[1]:
            dy = 1
        elif player_tile[1] < enemy_tile[1]:
            dy = -1

        candidates = []
        if dx != 0 and dy != 0:
            candidates.append((dx, dy))
        if dx != 0:
            candidates.append((dx, 0))
        if dy != 0:
            candidates.append((0, dy))

        for step_x, step_y in candidates:
            new_tile_x = enemy_tile[0] + step_x
            new_tile_y = enemy_tile[1] + step_y

            max_tile_x = self.width // self.tile_size
            max_tile_y = self.height // self.tile_size
            if new_tile_x < 0 or new_tile_x >= max_tile_x or new_tile_y < 0 or new_tile_y >= max_tile_y:
                continue

            test_pixel_x = new_tile_x * self.tile_size + self.tile_size // 2
            test_pixel_y = new_tile_y * self.tile_size + self.tile_size // 2
            if self.is_wall(test_pixel_x, test_pixel_y):
                continue

            if step_x != 0 and step_y != 0:
                side1_pixel_x = (enemy_tile[0] + step_x) * self.tile_size + self.tile_size // 2
                side1_pixel_y = enemy_tile[1] * self.tile_size + self.tile_size // 2
                side2_pixel_x = enemy_tile[0] * self.tile_size + self.tile_size // 2
                side2_pixel_y = (enemy_tile[1] + step_y) * self.tile_size + self.tile_size // 2
                if self.is_wall(side1_pixel_x, side1_pixel_y) or self.is_wall(side2_pixel_x, side2_pixel_y):
                    continue

            if (new_tile_x, new_tile_y) != player_tile:
                occupied = False
                for other in self.mobs:
                    if other != enemy and other.is_alive and other.get_tile() == (new_tile_x, new_tile_y):
                        occupied = True
                        break
                if not occupied:
                    for other in self.bosses:
                        if other != enemy and not other.defeated and other.get_tile() == (new_tile_x, new_tile_y):
                            occupied = True
                            break
                if occupied:
                    continue

            if dx_cells <= 3 and dy_cells <= 3:
                enemy_name = getattr(enemy, 'enemy_name', None) or getattr(enemy, 'boss_name', '???')
                print(f"🚶 {enemy_name} двигается с ({enemy_tile[0]}, {enemy_tile[1]}) на ({new_tile_x}, {new_tile_y})")
            enemy.move_to_tile(new_tile_x, new_tile_y)
            return True

        # ===== BFS =====
        path = self._find_path(enemy_tile, player_tile)
        if path:
            next_tile = path[0]
            test_pixel_x = next_tile[0] * self.tile_size + self.tile_size // 2
            test_pixel_y = next_tile[1] * self.tile_size + self.tile_size // 2

            if (next_tile != player_tile):
                occupied = False
                for other in self.mobs:
                    if other != enemy and other.is_alive and other.get_tile() == next_tile:
                        occupied = True
                        break
                if not occupied:
                    for other in self.bosses:
                        if other != enemy and not other.defeated and other.get_tile() == next_tile:
                            occupied = True
                            break
                if occupied:
                    return False

            if not self.is_wall(test_pixel_x, test_pixel_y):
                if dx_cells <= 3 and dy_cells <= 3:
                    enemy_name = getattr(enemy, 'enemy_name', None) or getattr(enemy, 'boss_name', '???')
                    print(
                        f"🧭 {enemy_name} (BFS) двигается с ({enemy_tile[0]}, {enemy_tile[1]}) на ({next_tile[0]}, {next_tile[1]})")
                enemy.move_to_tile(next_tile[0], next_tile[1])
                return True

        return False

    def _find_path(self, start, goal):
        if start == goal:
            return []

        queue = deque([(start, [])])
        visited = {start}

        max_tile_x = self.width // self.tile_size
        max_tile_y = self.height // self.tile_size

        while queue:
            (x, y), path = queue.popleft()

            for dx, dy in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
                nx, ny = x + dx, y + dy

                if (nx, ny) in visited:
                    continue
                if nx < 0 or nx >= max_tile_x or ny < 0 or ny >= max_tile_y:
                    continue

                pixel_x = nx * self.tile_size + self.tile_size // 2
                pixel_y = ny * self.tile_size + self.tile_size // 2
                if self.is_wall(pixel_x, pixel_y):
                    continue

                if dx != 0 and dy != 0:
                    side1_x = (x + dx) * self.tile_size + self.tile_size // 2
                    side1_y = y * self.tile_size + self.tile_size // 2
                    side2_x = x * self.tile_size + self.tile_size // 2
                    side2_y = (y + dy) * self.tile_size + self.tile_size // 2
                    if self.is_wall(side1_x, side1_y) or self.is_wall(side2_x, side2_y):
                        continue

                if (nx, ny) != goal:
                    occupied = False
                    for mob in self.mobs:
                        if mob.is_alive and mob.get_tile() == (nx, ny):
                            occupied = True
                            break
                    for boss in self.bosses:
                        if not boss.defeated and boss.get_tile() == (nx, ny):
                            occupied = True
                            break
                    if occupied:
                        continue

                new_path = path + [(nx, ny)]
                if (nx, ny) == goal:
                    return new_path

                visited.add((nx, ny))
                queue.append(((nx, ny), new_path))

        return []

    def update_enemies_turn(self):
        if self.is_player_turn or self.is_moving:
            return
        if self.in_battle:
            return

        # ===== ЕСЛИ ОЧЕРЕДЬ ПУСТА — СОБИРАЕМ ЗААГРЕННЫХ =====
        if not self.enemy_turn_queue:
            # Если мы только что закончили ход (все сходили) — возвращаем ход игроку
            if self.enemies_moved:
                self.is_player_turn = True
                self.enemies_moved = False
                return

            # Собираем только тех, кто в радиусе агро и видит игрока
            for boss in self.bosses:
                if not boss.defeated and self._is_in_aggro(boss):
                    self.enemy_turn_queue.append(boss)

            for mob in self.mobs:
                if mob.is_alive and self._is_in_aggro(mob):
                    self.enemy_turn_queue.append(mob)

            # Перемешиваем, чтобы ходили в случайном порядке
            import random
            random.shuffle(self.enemy_turn_queue)

            self.enemies_moved = True

        # ===== ДВИГАЕМ ПО ОДНОМУ =====
        if self.enemy_turn_queue:
            # Задержка между ходами (чтобы было видно, что они ходят по очереди)
            if self.enemy_turn_timer > 0:
                self.enemy_turn_timer -= 1
                return

            # Берем первого из очереди
            enemy = self.enemy_turn_queue.pop(0)

            # Проверяем, жив ли он
            if isinstance(enemy, Boss) and enemy.defeated:
                return
            if hasattr(enemy, 'is_alive') and not enemy.is_alive:
                return

            # Двигаем его
            self.move_enemy_towards_player(enemy)

            # Ставим задержку перед следующим
            self.enemy_turn_timer = self.enemy_turn_delay

    def _is_in_aggro(self, enemy):
        """Проверяет, видит ли враг игрока."""
        enemy_tile = enemy.get_tile()
        player_tile = self.get_player_tile()

        dx = abs(enemy_tile[0] - player_tile[0])
        dy = abs(enemy_tile[1] - player_tile[1])

        aggro_range = getattr(enemy, 'aggro_range', 8)

        if dx > aggro_range or dy > aggro_range:
            return False

        if not has_line_of_sight(self.collision_map, enemy.x, enemy.y, self.player_x, self.player_y):
            return False

        return True

    def update_animations(self):
        self.player_animation_timer += 0.1
        self.player_animation_offset = math.sin(self.player_animation_timer) * 2
        for mob in self.mobs:
            if mob.is_alive: mob.update_animation()
        for boss in self.bosses:
            boss.update_animation()

    def update(self, keys):
        if self.in_battle:
            return

        self.update_animations()
        self.update_movement()

        if not self.is_moving and self.is_player_turn:
            move_x, move_y = 0, 0
            if keys[pygame.K_w] or keys[pygame.K_UP]: move_y = -1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]: move_y = 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]: move_x = -1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: move_x = 1
            if move_x != 0 or move_y != 0:
                player_tile = self.get_player_tile()
                self.try_move_to_tile(player_tile[0] + move_x, player_tile[1] + move_y)

        if not self.is_moving and not self.is_player_turn:
            self.update_enemies_turn()

        view_w, view_h = pygame.display.get_surface().get_size()

        target_cam_x = self.player_x - view_w // 2
        target_cam_y = self.player_y - view_h // 2

        if self.width > view_w:
            self.camera_x = max(0, min(target_cam_x, self.width - view_w))
        else:
            self.camera_x = (self.width - view_w) // 2

        if self.height > view_h:
            self.camera_y = max(0, min(target_cam_y, self.height - view_h))
        else:
            self.camera_y = (self.height - view_h) // 2

    def check_encounters(self):
        if self.in_battle:
            return None

        player_tile = self.get_player_tile()

        # ===== ПРОВЕРКА ВЫХОДА =====
        if self.exit_pos and player_tile == self.exit_pos:
            return ("exit", None)

        for mob in self.mobs:
            if mob.is_alive and mob.get_tile() == player_tile:
                return ("mob", mob)

        for boss in self.bosses:
            if not boss.defeated and boss.get_tile() == player_tile:
                return ("boss", boss)

        return None

    def add_mob(self, mob): self.mobs.append(mob)
    def add_boss(self, boss): self.bosses.append(boss)
    def add_obstacle(self, x, y, width, height): self.obstacles.append(pygame.Rect(x, y, width, height))

    def draw(self, screen):
        view_w, view_h = screen.get_size()
        if not self.scaled_visual_map:
            try:
                path = self.visual_map_path or "assets/dungeon/forest_visual.png"
                if os.path.exists(path):
                    raw_img = pygame.image.load(path).convert()
                    map_w, map_h = self.collision_map.get_size()
                    self.scaled_visual_map = pygame.transform.scale(raw_img, (map_w, map_h))
                    print(f"✅ Визуальная карта растянута до {map_w}x{map_h}")
            except: self.scaled_visual_map = None

        if self.scaled_visual_map:
            cam_x_int = int(self.camera_x)
            cam_y_int = int(self.camera_y)
            area_rect = pygame.Rect(cam_x_int, cam_y_int, view_w, view_h)
            map_w, map_h = self.collision_map.get_size()

            if area_rect.right > map_w: area_rect.width = map_w - area_rect.x
            if area_rect.bottom > map_h: area_rect.height = map_h - area_rect.y

            screen.blit(self.scaled_visual_map, (0, 0), area=area_rect)
        else:
            screen.fill(self.background_color)
            if self.collision_map:
                for y in range(0, self.height, 20):
                    for x in range(0, self.width, 20):
                        if self.is_wall(x, y):
                            screen_x, screen_y = x - self.camera_x, y - self.camera_y
                            if 0 <= screen_x <= view_w and 0 <= screen_y <= view_h:
                                pygame.draw.rect(screen, COLOR_WALL, (screen_x, screen_y, 20, 20))

        # ===== МАРКЕРЫ (сундук и выход) =====
        if self.chest_pos:
            chest_x = self.chest_pos[0] * self.tile_size + self.tile_size // 2
            chest_y = self.chest_pos[1] * self.tile_size + self.tile_size // 2
            screen_x = chest_x - self.camera_x
            screen_y = chest_y - self.camera_y

            if -50 <= screen_x <= view_w + 50 and -50 <= screen_y <= view_h + 50:
                pygame.draw.rect(screen, (200, 150, 50), (screen_x - 20, screen_y - 15, 40, 30))
                pygame.draw.rect(screen, (255, 215, 0), (screen_x - 20, screen_y - 15, 40, 30), 3)
                pygame.draw.rect(screen, (150, 100, 30), (screen_x - 20, screen_y - 15, 40, 10))
                pygame.draw.rect(screen, (255, 215, 0), (screen_x - 20, screen_y - 15, 40, 10), 2)
                pygame.draw.circle(screen, (255, 255, 0), (screen_x, screen_y - 5), 4)

        if self.exit_pos:
            exit_x = self.exit_pos[0] * self.tile_size + self.tile_size // 2
            exit_y = self.exit_pos[1] * self.tile_size + self.tile_size // 2
            screen_x = exit_x - self.camera_x
            screen_y = exit_y - self.camera_y

            if -50 <= screen_x <= view_w + 50 and -50 <= screen_y <= view_h + 50:
                pygame.draw.rect(screen, (50, 150, 50), (screen_x - 20, screen_y - 25, 40, 50))
                pygame.draw.rect(screen, (100, 255, 100), (screen_x - 20, screen_y - 25, 40, 50), 3)
                pygame.draw.circle(screen, (255, 215, 0), (screen_x + 10, screen_y), 4)

        for mob in self.mobs:
            if mob.is_alive: mob.draw(screen, self.camera_x, self.camera_y)
        for boss in self.bosses: boss.draw(screen, self.camera_x, self.camera_y)

        player_screen_x = self.player_x - self.camera_x
        player_screen_y = self.player_y - self.camera_y
        offset_x, offset_y = 10, 0

        if self.player_sprite:
            rect = self.player_sprite.get_rect(center=(player_screen_x + offset_x, player_screen_y + offset_y))
            screen.blit(self.player_sprite, rect)
        else:
            pygame.draw.rect(screen, COLOR_PLAYER, (player_screen_x - self.player_size // 2 + offset_x,
                                                    player_screen_y - self.player_size // 2 + offset_y,
                                                    self.player_size, self.player_size))
            pygame.draw.rect(screen, (100, 150, 255), (player_screen_x - self.player_size // 2 + offset_x,
                                                       player_screen_y - self.player_size // 2 + offset_y,
                                                       self.player_size, self.player_size), 2)
        self._draw_minimap(screen)

    def _draw_minimap(self, screen):
        """Рисует красивую мини-карту со скруглениями и обводкой."""
        minimap_size = 200
        view_w, view_h = screen.get_size()

        # Позиция в правом верхнем углу с отступом
        minimap_x = view_w - minimap_size - 20
        minimap_y = 20

        # ===== СОЗДАЕМ ХОЛСТ ДЛЯ МИНИ-КАРТЫ =====
        minimap_surf = pygame.Surface((minimap_size, minimap_size), pygame.SRCALPHA)

        # 1. Фон (градиент)
        for i in range(minimap_size):
            ratio = i / minimap_size
            r = int(15 + 10 * ratio)
            g = int(15 + 5 * ratio)
            b = int(25 + 10 * ratio)
            pygame.draw.line(minimap_surf, (r, g, b, 230), (0, i), (minimap_size, i))

        # 2. Стены (рисуем на холсте, а не на экране)
        scale_x = minimap_size / self.width
        scale_y = minimap_size / self.height

        if self.collision_map:
            for y in range(0, self.height, 20):
                for x in range(0, self.width, 20):
                    if self.is_wall(x, y):
                        mini_x = x * scale_x
                        mini_y = y * scale_y
                        pygame.draw.rect(minimap_surf, (60, 60, 80), (mini_x, mini_y, 2, 2))

        # 3. Маркеры (сундук, выход)
        if self.chest_pos:
            cx = int(self.chest_pos[0] * self.tile_size * scale_x)
            cy = int(self.chest_pos[1] * self.tile_size * scale_y)
            pygame.draw.circle(minimap_surf, (255, 215, 0), (cx, cy), 4)
            pygame.draw.circle(minimap_surf, (0, 0, 0), (cx, cy), 4, 1)

        if self.exit_pos:
            ex = int(self.exit_pos[0] * self.tile_size * scale_x)
            ey = int(self.exit_pos[1] * self.tile_size * scale_y)
            pygame.draw.circle(minimap_surf, (0, 255, 0), (ex, ey), 4)
            pygame.draw.circle(minimap_surf, (0, 0, 0), (ex, ey), 4, 1)

        # 4. Мобы
        for mob in self.mobs:
            if mob.is_alive:
                mx = int(mob.x * scale_x)
                my = int(mob.y * scale_y)
                pygame.draw.circle(minimap_surf, (200, 50, 50), (mx, my), 2)

        # 5. Босс
        for boss in self.bosses:
            if not boss.defeated:
                bx = int(boss.x * scale_x)
                by = int(boss.y * scale_y)
                pygame.draw.circle(minimap_surf, (255, 100, 100), (bx, by), 5)
                pygame.draw.circle(minimap_surf, (255, 200, 50), (bx, by), 5, 2)

        # 6. Игрок (с пульсацией)
        px = int(self.player_x * scale_x)
        py = int(self.player_y * scale_y)
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
        radius = int(4 + 2 * pulse)
        pygame.draw.circle(minimap_surf, (100, 150, 255), (px, py), radius)
        pygame.draw.circle(minimap_surf, (255, 255, 255), (px, py), radius, 1)

        # ===== МАСКА ДЛЯ СКРУГЛЕНИЯ =====
        # Создаем маску (прозрачный фон, белый прямоугольник со скруглением)
        mask = pygame.Surface((minimap_size, minimap_size), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, minimap_size, minimap_size), border_radius=15)

        # Применяем маску (всё, что за пределами скругленного прямоугольника, станет прозрачным)
        minimap_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        # ===== ОБВОДКА =====
        # Рисуем обводку прямо на холсте (до вывода на экран)
        pygame.draw.rect(minimap_surf, (255, 215, 0), (0, 0, minimap_size, minimap_size), 3, border_radius=15)

        # Декоративные уголки (рисуем поверх, но внутри холста)
        corner = 8
        pygame.draw.rect(minimap_surf, (255, 215, 0), (2, 2, corner, corner), 2, border_radius=2)
        pygame.draw.rect(minimap_surf, (255, 215, 0), (minimap_size - corner - 2, 2, corner, corner), 2,
                         border_radius=2)
        pygame.draw.rect(minimap_surf, (255, 215, 0), (2, minimap_size - corner - 2, corner, corner), 2,
                         border_radius=2)
        pygame.draw.rect(minimap_surf, (255, 215, 0),
                         (minimap_size - corner - 2, minimap_size - corner - 2, corner, corner), 2, border_radius=2)

        # ===== ВЫВОДИМ НА ЭКРАН =====
        screen.blit(minimap_surf, (minimap_x, minimap_y))

    def _is_tile_free(self, tile_x, tile_y):
        max_tile_x = self.width // self.tile_size
        max_tile_y = self.height // self.tile_size
        if tile_x < 0 or tile_x >= max_tile_x or tile_y < 0 or tile_y >= max_tile_y:
            return False

        pixel_x = tile_x * self.tile_size + self.tile_size // 2
        pixel_y = tile_y * self.tile_size + self.tile_size // 2
        if self.is_wall(pixel_x, pixel_y):
            return False

        for mob in self.mobs:
            if mob.is_alive:
                mx, my = mob.get_tile()
                if math.hypot(mx - tile_x, my - tile_y) < 5:
                    return False

        for boss in self.bosses:
            if not boss.defeated:
                bx, by = boss.get_tile()
                if math.hypot(bx - tile_x, by - tile_y) < 5:
                    return False

        px, py = self.get_player_tile()
        if math.hypot(px - tile_x, py - tile_y) < 5:
            return False

        return True

    def _find_free_tile_near(self, start_tile_x, start_tile_y):
        if self._is_tile_free(start_tile_x, start_tile_y):
            return start_tile_x, start_tile_y

        for radius in range(1, 50):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    if abs(dx) != radius and abs(dy) != radius:
                        continue

                    test_x = start_tile_x + dx
                    test_y = start_tile_y + dy

                    if self._is_tile_free(test_x, test_y):
                        return test_x, test_y

        return start_tile_x, start_tile_y

    def load_enemies_from_map(self, dungeon_type="forest"):
        if not self.collision_map:
            return

        print(f"\n👾 ЗАГРУЗКА ВРАГОВ ДЛЯ {dungeon_type.upper()}")

        # ===== БЕРЕМ КОНФИГ ИЗ enemies.py =====
        from entities import enemies as враги_модуль

        # Если для данжа нет конфига, выходим
        if dungeon_type not in враги_модуль.DUNGEON_SPAWN_CONFIG:
            print(f"❌ Нет конфига спавна для данжа: {dungeon_type}")
            return

        color_enemies = враги_модуль.DUNGEON_SPAWN_CONFIG[dungeon_type]

        enemy_count, boss_count = 0, 0
        occupied_tiles = set()

        for y in range(0, self.height, 5):
            for x in range(0, self.width, 5):
                try:
                    color = self.collision_map.get_at((x, y))
                    r, g, b = color[0], color[1], color[2]

                    if (r < 30 and g < 30 and b < 30) or (r > 220 and g > 220 and b > 220):
                        continue

                    for target_color, data in color_enemies.items():
                        if (abs(r - target_color[0]) < 60 and
                                abs(g - target_color[1]) < 60 and
                                abs(b - target_color[2]) < 60):

                            tile_x = x // self.tile_size
                            tile_y = y // self.tile_size

                            if (tile_x, tile_y) in occupied_tiles:
                                break

                            pixel_x = tile_x * self.tile_size + self.tile_size // 2
                            pixel_y = tile_y * self.tile_size + self.tile_size // 2
                            if self.is_wall(pixel_x, pixel_y):
                                break

                            occupied_tiles.add((tile_x, tile_y))

                            if data["type"] == "boss":
                                boss_name = data["enemies"][0]  # Берем первого из списка (там обычно один босс)
                                self.add_boss(Boss(pixel_x, pixel_y, boss_name, self.collision_map))
                                boss_count += 1
                                print(f"👑 Босс {boss_name} создан на ({tile_x}, {tile_y})")
                            else:
                                enemy_name = random.choice(data["enemies"])
                                level = random.randint(data["level_range"][0], data["level_range"][1])

                                self.add_mob(Mob(pixel_x, pixel_y, enemy_name, level, self.collision_map))
                                enemy_count += 1
                                print(f"👾 Моб {enemy_name} (ур. {level}) создан на ({tile_x}, {tile_y})")

                            break
                except:
                    continue

        print(f"\n✅ ЗАГРУЗКА ЗАВЕРШЕНА! Мобов: {enemy_count}, Боссов: {boss_count}")