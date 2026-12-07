import pygame
import os
import math
from config import *
from entities import locations as локации
from systems import barriers as барьеры


def _draw_panel(surface, rect, bg_top=(20, 22, 40), bg_bottom=(12, 13, 26), border=GOLD, radius=8):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        r = int(bg_top[0] + (bg_bottom[0] - bg_top[0]) * ratio)
        g = int(bg_top[1] + (bg_bottom[1] - bg_top[1]) * ratio)
        b = int(bg_top[2] + (bg_bottom[2] - bg_top[2]) * ratio)
        pygame.draw.line(panel, (r, g, b, 240), (0, i), (rect.width, i))
    pygame.draw.rect(panel, border, panel.get_rect(), 2, border_radius=radius)
    surface.blit(panel, rect.topleft)


def draw_map(game):
    """Отрисовка карты с маркерами-точками."""
    # 1. Фон
    game.screen.fill((15, 15, 25))

    # Пытаемся загрузить фон карты (пергамент)
    map_path = "assets/ui/map_bg.png"
    if os.path.exists(map_path):
        if not hasattr(game, 'map_bg_cache'):
            img = pygame.image.load(map_path).convert()
            # Растягиваем на весь экран с сохранением пропорций (или без)
            game.map_bg_cache = pygame.transform.scale(img, (WIDTH, HEIGHT))
        game.screen.blit(game.map_bg_cache, (0, 0))
    else:
        # Если фона нет — просто темный экран
        pass

    # Легкое затемнение для читаемости
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    game.screen.blit(overlay, (0, 0))

    # Заголовок
    title = game.font_large.render("КАРТА МЕСТНОСТИ", True, GOLD)
    game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 30))

    # 2. Координаты локаций (X, Y) на экране
    # ВАЖНО: Подгоните эти числа под свою картинку!
    # 2. Координаты локаций (X, Y) на экране
    # ВАЖНО: Подгоните эти числа под свою картинку!
    game.map_points = {
        # Внутренние помещения
        "Главный зал": (WIDTH // 2 - 100, HEIGHT // 2 - 100),
        "Холл": (WIDTH // 2, HEIGHT // 2 - 50),
        "Библиотека": (WIDTH // 2 - 200, HEIGHT // 2 - 50),
        "Темница": (WIDTH // 2 + 100, HEIGHT // 2 + 100),
        "Кухня": (WIDTH // 2 + 200, HEIGHT // 2),
        "Коридор": (WIDTH // 2 + 50, HEIGHT // 2 - 150),
        "Лестница": (WIDTH // 2 - 50, HEIGHT // 2 + 150),
        "Убежище": (WIDTH // 2 - 150, HEIGHT // 2 + 100),

        # Внешние помещения (замок, сад, лес)
        "Мастерская": (WIDTH // 2 + 250, HEIGHT // 2 + 50),  # <--- ДОБАВИЛИ МАСТЕРСКУЮ
        "Сад": (WIDTH // 2 + 300, HEIGHT // 2 + 150),
        "Пруд": (WIDTH // 2 - 300, HEIGHT // 2 + 200),
        "Зачарованный лес": (WIDTH // 2 + 400, HEIGHT // 2 - 100),
    }

    инвентарь_словарь = {}
    for предмет in game.игрок["инвентарь"]:
        инвентарь_словарь[предмет] = инвентарь_словарь.get(предмет, 0) + 1

    game.доступные_локации = {}
    game.заблокированные_локации = {}

    mouse_pos = pygame.mouse.get_pos()
    game.map_hover_location = None
    game.map_hover_blocked = False
    game.map_hover_reason = None
    game.map_hover_hint = None

    # Пульсация для маркеров
    pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500

    # 3. Отрисовка маркеров
    for название, (x, y) in game.map_points.items():
        if название not in локации.локации:
            continue

        доступна, причина, подсказка = барьеры.проверить_доступность_локации(название, инвентарь_словарь)

        is_current = (название == game.текущая_локация)

        # Зона клика (круг радиусом 30 пикселей)
        click_radius = 30
        hover = (mouse_pos[0] - x) ** 2 + (mouse_pos[1] - y) ** 2 < click_radius ** 2

        if доступна:
            game.доступные_локации[название] = pygame.Rect(x - click_radius, y - click_radius, click_radius * 2,
                                                           click_radius * 2)

            if is_current:
                color = HEALTH_GREEN
                radius = 12
            elif hover:
                color = GOLD
                radius = 14 + int(4 * pulse)
            else:
                color = (200, 180, 100)  # Тусклое золото
                radius = 10
        else:
            game.заблокированные_локации[название] = {
                "rect": pygame.Rect(x - click_radius, y - click_radius, click_radius * 2, click_radius * 2),
                "причина": причина,
                "подсказка": подсказка
            }

            if hover:
                color = BLOOD_RED
                radius = 14
            else:
                color = (100, 40, 50)  # Тусклый красный
                radius = 10

        if hover:
            game.map_hover_location = название
            game.map_hover_blocked = not доступна
            if not доступна:
                game.map_hover_reason = причина
                game.map_hover_hint = подсказка

        # Рисуем свечение (несколько кругов с прозрачностью)
        for i in range(3, 0, -1):
            s = pygame.Surface((radius * 2 + i * 10, radius * 2 + i * 10), pygame.SRCALPHA)
            pygame.draw.circle(s, (*color, int(50 / i)), (s.get_width() // 2, s.get_height() // 2), radius + i * 3)
            game.screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))

        # Основной маркер
        pygame.draw.circle(game.screen, color, (x, y), radius)
        pygame.draw.circle(game.screen, BLACK, (x, y), radius, 2)

        # Название под маркером
        name_text = game.font_small.render(название, True, WHITE)
        # Тень для текста
        shadow_text = game.font_small.render(название, True, BLACK)
        tx = x - name_text.get_width() // 2
        ty = y + radius + 8

        game.screen.blit(shadow_text, (tx + 1, ty + 1))
        game.screen.blit(name_text, (tx, ty))

    # 4. Подсказка при наведении (Тултип)
    if game.map_hover_location:
        tip_x = mouse_pos[0] + 20
        tip_y = mouse_pos[1] + 20

        tip_width = 380  # Увеличили ширину для комфортного чтения
        from ui.widgets import разбить_текст_на_строки

        if game.map_hover_blocked:
            # Разбиваем длинный текст на строки
            reason_lines = разбить_текст_на_строки(game.map_hover_reason, tip_width - 30, game.font_small)
            hint_lines = разбить_текст_на_строки(f"Совет: {game.map_hover_hint}", tip_width - 30, game.font_small)

            # Считаем итоговую высоту (заголовок + текст причины + отступ + текст совета)
            tip_height = 40 + (len(reason_lines) * 20) + 10 + (len(hint_lines) * 20) + 10

            # Проверка, чтобы тултип не улетел за края экрана
            if tip_x + tip_width > WIDTH: tip_x = mouse_pos[0] - tip_width - 20
            if tip_y + tip_height > HEIGHT: tip_y = mouse_pos[1] - tip_height - 20

            tip_rect = pygame.Rect(tip_x, tip_y, tip_width, tip_height)
            _draw_panel(game.screen, tip_rect, bg_top=(40, 10, 10), bg_bottom=(20, 5, 5), border=BLOOD_RED)

            # Заголовок
            t1 = game.font_small.render(f"ЗАКРЫТО: {game.map_hover_location}", True, BLOOD_RED)
            game.screen.blit(t1, (tip_x + 15, tip_y + 10))

            # Причина (построчно)
            y_off = tip_y + 38
            for line in reason_lines:
                t2 = game.font_small.render(line, True, WHITE)
                game.screen.blit(t2, (tip_x + 15, y_off))
                y_off += 20

            y_off += 10  # Отступ перед советом

            # Совет (построчно)
            for line in hint_lines:
                t3 = game.font_small.render(line, True, GOLD)
                game.screen.blit(t3, (tip_x + 15, y_off))
                y_off += 20

        else:
            локация_данные = локации.локации.get(game.map_hover_location, {})
            уровень = локация_данные.get("уровень", "?")
            сложность = локация_данные.get("сложность", "")

            цвет_сложности = WHITE
            звезды = "?"
            if сложность == "легко":
                цвет_сложности = HEALTH_GREEN
                звезды = "1/5"
            elif сложность == "средне":
                цвет_сложности = HEALTH_YELLOW
                звезды = "3/5"
            elif сложность == "сложно":
                цвет_сложности = HEALTH_RED
                звезды = "5/5"

            # Для открытых локаций тоже можно сделать чуть шире
            tip_width = 250
            tip_height = 85

            if tip_x + tip_width > WIDTH: tip_x = mouse_pos[0] - tip_width - 20
            if tip_y + tip_height > HEIGHT: tip_y = mouse_pos[1] - tip_height - 20

            tip_rect = pygame.Rect(tip_x, tip_y, tip_width, tip_height)
            _draw_panel(game.screen, tip_rect, bg_top=(20, 30, 40), bg_bottom=(10, 15, 25), border=GOLD)

            t1 = game.font_small.render(game.map_hover_location, True, GOLD)
            t2 = game.font_small.render(f"Уровень: {уровень}", True, WHITE)
            t3 = game.font_small.render(f"Сложность: {звезды}", True, цвет_сложности)

            game.screen.blit(t1, (tip_x + 15, tip_y + 10))
            game.screen.blit(t2, (tip_x + 15, tip_y + 35))
            game.screen.blit(t3, (tip_x + 15, tip_y + 55))

    # 5. Кнопка "НАЗАД"
    back_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 70, 200, 45)
    hover_back = back_rect.collidepoint(mouse_pos)

    pygame.draw.rect(game.screen, (0, 0, 0, 100), back_rect.move(0, 2), border_radius=6)
    if hover_back:
        pygame.draw.rect(game.screen, GOLD, back_rect, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, BLACK)
    else:
        pygame.draw.rect(game.screen, (30, 30, 50), back_rect, border_radius=6)
        pygame.draw.rect(game.screen, GOLD, back_rect, 2, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, WHITE)

    game.screen.blit(back_text,
                     (back_rect.centerx - back_text.get_width() // 2, back_rect.centery - back_text.get_height() // 2))
    game.map_close_button = back_rect


def handle_map_click(game, pos):
    """Обработка кликов на карте."""
    if hasattr(game, 'map_close_button') and game.map_close_button.collidepoint(pos):
        if hasattr(game, 'previous_mode') and game.previous_mode == "эксплорейшн":
            game.режим = "эксплорейшн"
        else:
            game.режим = "игра"
        return

    # Проверка кликов по доступным локациям
    for название, rect in getattr(game, 'доступные_локации', {}).items():
        if rect.collidepoint(pos):
            print(f"🎯 КЛИК ПО ЛОКАЦИИ: {название}")

            инвентарь_словарь = {}
            for предмет in game.игрок["инвентарь"]:
                инвентарь_словарь[предмет] = инвентарь_словарь.get(предмет, 0) + 1

            if барьеры.is_barrier_open(название):
                game.change_location(название)
                return

            барьер_найден = False
            for локация_источник, барьеры_локации in барьеры.барьеры.items():
                for барьер_ключ, барьер in барьеры_локации.items():
                    if барьер["локация_назначения"] == название:
                        барьер_найден = True

                        успех, сообщение, новый_инвентарь = барьеры.открыть_локацию_через_барьер(
                            game.текущая_локация, название, инвентарь_словарь
                        )

                        if успех:
                            game.игрок["инвентарь"] = []
                            for предмет, колво in новый_инвентарь.items():
                                game.игрок["инвентарь"].extend([предмет] * колво)
                            game.add_to_log(сообщение)
                            барьеры.открытые_барьеры.add(название)
                            game.change_location(название)
                            return
                        else:
                            game.add_to_log(сообщение)
                            return

            if not барьер_найден:
                game.change_location(название)
                return

    # Клик по заблокированной
    for название, данные in getattr(game, 'заблокированные_локации', {}).items():
        if данные["rect"].collidepoint(pos):
            game.add_to_log(данные["причина"])
            if данные["подсказка"]:
                game.add_to_log(данные["подсказка"])
            return