import pygame
from config import *
from entities import locations as локации
from systems import time_system as время


# ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====

def _draw_bar(surface, x, y, width, height, percent, fill_color, bg_color=(40, 40, 50), border_color=(60, 60, 80)):
    """Универсальная полоса прогресса со скруглением."""
    # Фон
    pygame.draw.rect(surface, bg_color, (x, y, width, height), border_radius=4)

    # Заполнение
    if percent > 0:
        fill_w = int(width * min(1.0, percent))
        if fill_w > 0:
            pygame.draw.rect(surface, fill_color, (x, y, fill_w, height), border_radius=4)

    # Рамка
    pygame.draw.rect(surface, border_color, (x, y, width, height), 1, border_radius=4)


def _draw_bar_with_text(surface, x, y, width, height, percent, fill_color, text, font):
    """Полоса прогресса с текстом внутри."""
    _draw_bar(surface, x, y, width, height, percent, fill_color)

    # Текст
    text_surf = font.render(text, True, WHITE)
    surface.blit(text_surf, (x + width // 2 - text_surf.get_width() // 2,
                             y + height // 2 - text_surf.get_height() // 2))


# ===== СТАТУС-БАР =====

def draw_status(game):
    """Отрисовка красивого статус-бара героя."""
    panel_x = 380
    panel_y = HEIGHT - 180
    panel_w = 450
    panel_h = 180

    # Фон панели
    panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    for i in range(panel_h):
        ratio = i / max(1, panel_h - 1)
        r = int(15 + 15 * ratio)
        g = int(15 + 10 * ratio)
        b = int(30 + 20 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 230), (0, i), (panel_w, i))

    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    # Декоративные уголки
    corner = 12
    for cx, cy in [(0, 0), (panel_w - corner, 0), (0, panel_h - corner), (panel_w - corner, panel_h - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)

    game.screen.blit(panel_surf, (panel_x, panel_y))

    # ===== ЗАГОЛОВОК =====
    title = game.font_medium.render("ГЕРОЙ", True, GOLD)
    game.screen.blit(title, (panel_x + 15, panel_y + 8))

    name_text = game.font_small.render(f"{game.игрок['имя']} | {game.игрок['класс'] or 'Без класса'}", True, WHITE)
    game.screen.blit(name_text, (panel_x + 15, panel_y + 32))

    # Время
    время_строка = время.показать_время()
    день = время.получить_день()
    час = время.получить_час()

    if 6 <= час < 12:
        цвет_времени = (255, 200, 100)
    elif 12 <= час < 18:
        цвет_времени = (255, 255, 200)
    elif 18 <= час < 22:
        цвет_времени = (255, 150, 50)
    else:
        цвет_времени = (100, 150, 255)

    время_текст = game.font_small.render(f"{время_строка} | День {день}", True, цвет_времени)
    время_x = panel_x + panel_w - время_текст.get_width() - 15
    game.screen.blit(время_текст, (время_x, panel_y + 10))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 15, panel_y + 52),
                     (panel_x + panel_w - 15, panel_y + 52), 1)

    # ===== ЛЕВАЯ ЧАСТЬ: HP, MP =====
    left_x = panel_x + 15
    bar_x = left_x + 35
    bar_w = 175 - 35

    # HP
    hp_y = panel_y + 62
    hp_label = game.font_small.render("HP", True, HEALTH_GREEN)
    game.screen.blit(hp_label, (left_x, hp_y))

    if game.игрок['макс_здоровье'] <= 0:
        game.игрок['макс_здоровье'] = 100

    hp_percent = game.игрок['здоровье'] / game.игрок['макс_здоровье']
    if hp_percent > 0.6:
        hp_color = HEALTH_GREEN
    elif hp_percent > 0.3:
        hp_color = HEALTH_YELLOW
    else:
        hp_color = HEALTH_RED

    hp_text = f"{game.игрок['здоровье']}/{game.игрок['макс_здоровье']}"
    _draw_bar_with_text(game.screen, bar_x, hp_y, bar_w, 18, hp_percent, hp_color, hp_text, game.font_small)

    # MP
    mana_y = hp_y + 26
    mana_label = game.font_small.render("MP", True, (120, 180, 255))
    game.screen.blit(mana_label, (left_x, mana_y))

    max_mana = game.игрок.get('макс_мана', 50)
    cur_mana = game.игрок.get('мана', 0)
    mana_percent = cur_mana / max_mana if max_mana > 0 else 0

    mana_text = f"{cur_mana}/{max_mana}"
    _draw_bar_with_text(game.screen, bar_x, mana_y, bar_w, 18, mana_percent, (80, 150, 255), mana_text, game.font_small)

    # ===== ПРАВАЯ ЧАСТЬ: ГОЛОД, ЖАЖДА =====
    right_x = panel_x + panel_w - 190
    r_bar_x = right_x + 55
    r_bar_w = 155 - 55

    # Голод
    hunger_y = panel_y + 62
    hunger_label = game.font_small.render("Голод", True, (200, 180, 150))
    game.screen.blit(hunger_label, (right_x, hunger_y))

    сытость = game.игрок.get("сытость", 100)
    hunger_percent = сытость / 100

    if сытость > 70:
        hunger_color = HEALTH_GREEN
    elif сытость > 40:
        hunger_color = HEALTH_YELLOW
    else:
        hunger_color = HEALTH_RED

    _draw_bar_with_text(game.screen, r_bar_x, hunger_y, r_bar_w, 18, hunger_percent, hunger_color, f"{сытость}%",
                        game.font_small)

    # Жажда
    thirst_y = hunger_y + 26
    thirst_label = game.font_small.render("Жажда", True, (100, 200, 255))
    game.screen.blit(thirst_label, (right_x, thirst_y))

    жажда = game.игрок.get("жажда", 100)
    thirst_percent = жажда / 100

    if жажда > 70:
        thirst_color = (100, 200, 255)
    elif жажда > 40:
        thirst_color = HEALTH_YELLOW
    else:
        thirst_color = HEALTH_RED

    _draw_bar_with_text(game.screen, r_bar_x, thirst_y, r_bar_w, 18, thirst_percent, thirst_color, f"{жажда}%",
                        game.font_small)

    # ===== НИЖНЯЯ ЧАСТЬ: УРОВЕНЬ, ОПЫТ, ЗОЛОТО =====
    bottom_y = panel_y + 145
    level_text = game.font_small.render(f"LVL {game.игрок['уровень']}", True, GOLD)
    game.screen.blit(level_text, (left_x, bottom_y))

    exp_bar_x = left_x + 60
    exp_bar_w = panel_w - 80 - 170

    exp_need = game.игрок['опыта_до_след_уровня']
    exp_percent = game.игрок['опыт'] / exp_need if exp_need > 0 else 0

    # Фон для опыта
    pygame.draw.rect(game.screen, (40, 40, 50), (exp_bar_x, bottom_y, exp_bar_w, 16), border_radius=4)

    # Заполнение с градиентом (симуляция фиолетово-золотого)
    if exp_percent > 0:
        fill_w = int(exp_bar_w * min(1.0, exp_percent))
        if fill_w > 0:
            # Рисуем несколько линий для градиента
            for i in range(fill_w):
                ratio = i / max(1, fill_w - 1)
                r = int(150 + 105 * ratio)
                g = int(50 + 165 * ratio)
                b = int(200 - 100 * ratio)
                pygame.draw.line(game.screen, (r, g, b),
                                 (exp_bar_x + i, bottom_y + 1),
                                 (exp_bar_x + i, bottom_y + 15))
            # Обрезаем углы (рисуем поверх фона, чтобы скруглить)

    pygame.draw.rect(game.screen, (60, 60, 80), (exp_bar_x, bottom_y, exp_bar_w, 16), 1, border_radius=4)

    exp_text = game.font_small.render(f"{game.игрок['опыт']}/{exp_need}", True, WHITE)
    game.screen.blit(exp_text, (exp_bar_x + exp_bar_w // 2 - exp_text.get_width() // 2, bottom_y))

    coins_text = game.font_small.render(f"Gold: {game.игрок.get('монета', 0)}", True, GOLD)
    game.screen.blit(coins_text, (panel_x + panel_w - coins_text.get_width() - 15, bottom_y))


# ===== ЛОКАЦИЯ =====

def draw_location(game):
    """Отрисовка описания локации с фоном."""
    if game.режим == "видео_переход":
        return

    if game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    # Затемнение
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))
    game.screen.blit(s, (0, 0))

    # Заголовок локации
    title_text = game.font_large.render(game.текущая_локация, True, GOLD)
    game.screen.blit(title_text, (10, 10))

    if game.show_description:
        локация = локации.локации[game.текущая_локация]
        lines = локация["описание"].split('\n')

        y = 50
        for line in lines:
            if line:
                # Разбиваем длинную строку, чтобы она не улетала за край экрана
                from ui.widgets import разбить_текст_на_строки
                wrapped = разбить_текст_на_строки(line.strip(), WIDTH // 2 - 40, game.font_small)
                for w_line in wrapped:
                    desc_text = game.font_small.render(w_line, True, WHITE)
                    game.screen.blit(desc_text, (15, y))
                    y += 22

        game.description_timer += 1
        if game.description_timer >= game.description_duration:
            game.show_description = False
            game.description_timer = 0

    if game.transition_active and game.transition_alpha > 0:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(game.transition_alpha)))
        game.screen.blit(overlay, (0, 0))


def draw_actions(game):
    """Отрисовка горизонтальной панели действий с иконками."""
    локация = локации.локации[game.текущая_локация]
    game.buttons = []

    icon_size = 64
    icon_spacing = 12
    panel_padding = 12

    icon_list = []

    if game.текущая_локация == "Зачарованный лес":
        icon_list = [
            ("ц", "inventory", "Инвентарь"),
            ("о", "skills", "Навыки"),
            ("с", "exit", "Выход"),
        ]
    else:
        if not локация.get("хаб", False):
            icon_list.append(("й", "search", "Обыск"))

        icon_list += [
            ("ц", "inventory", "Инвентарь"),
            ("у", "map", "Карта"),
            ("о", "skills", "Навыки"),
        ]

        if локация.get("хаб", False):
            icon_list += [("о_хаб", "rest", "Отдохнуть"), ("я", "chest", "Сундук")]

        if локация.get("торговец", False):
            icon_list.append(("т", "trade", "Торговец"))
        if локация.get("верстак", False):
            icon_list.append(("в", "craft", "Верстак"))
        if game.текущая_локация == "Пруд":
            icon_list.append(("в_пруд", "examine", "Осмотреть"))
        if game.текущая_локация == "Сад":
            icon_list.append(("о_лес", "explore", "Исследовать лес"))
        if game.текущая_локация == "Темница":
            icon_list.append(("о_склеп", "explore", "Войти в склеп"))

        icon_list += [("к", "save", "Сохранить"), ("с", "exit", "Выход")]

    # Фон панели
    panel_width = len(icon_list) * (icon_size + icon_spacing) + panel_padding * 2 - icon_spacing
    panel_height = icon_size + panel_padding * 2

    # Прижимаем панель к ПРАВОМУ нижнему углу с отступом
    panel_x = WIDTH - panel_width - 20
    panel_y = HEIGHT - panel_height - 20

    panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
    panel_surf.fill((20, 20, 35, 220))
    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=10)
    game.screen.blit(panel_surf, (panel_x, panel_y))

    start_x = panel_x + panel_padding
    mouse_pos = pygame.mouse.get_pos()

    for i, (action, icon_key, tooltip) in enumerate(icon_list):
        x = start_x + i * (icon_size + icon_spacing)
        y = panel_y + panel_padding

        icon_rect = pygame.Rect(x, y, icon_size, icon_size)
        is_hover = icon_rect.collidepoint(mouse_pos)

        # Фон кнопки
        if is_hover:
            pygame.draw.rect(game.screen, GOLD, icon_rect, border_radius=8)
        else:
            pygame.draw.rect(game.screen, (40, 30, 30), icon_rect, border_radius=8)
            pygame.draw.rect(game.screen, (90, 70, 50), icon_rect, 2, border_radius=8)

        # Иконка
        if icon_key in game.action_icons and game.action_icons[icon_key]:
            icon = pygame.transform.scale(game.action_icons[icon_key], (icon_size - 12, icon_size - 12))
            game.screen.blit(icon, (x + 6, y + 6))

        # Тултип при наведении
        if is_hover:
            tip_text = game.font_small.render(tooltip, True, WHITE)
            tip_x = x + icon_size // 2 - tip_text.get_width() // 2
            tip_y = y - 32

            # Фон тултипа
            bg_w = tip_text.get_width() + 16
            bg_h = 26
            tip_bg = pygame.Surface((bg_w, bg_h), pygame.SRCALPHA)
            tip_bg.fill((15, 15, 25, 240))
            pygame.draw.rect(tip_bg, GOLD, tip_bg.get_rect(), 1, border_radius=4)
            game.screen.blit(tip_bg, (tip_x - 8, tip_y - 4))
            game.screen.blit(tip_text, (tip_x, tip_y))

        game.buttons.append((action, icon_rect))


