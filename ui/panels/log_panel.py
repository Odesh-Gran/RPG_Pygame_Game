import pygame
from config import *
from ui.widgets import разбить_текст_на_строки


def draw_log_panel(game):
    """Отрисовка панели событий с обрезкой по высоте."""
    # Параметры панели (адаптивные под экран)
    panel_width = 350
    panel_height = 200
    panel_x = 10
    panel_y = HEIGHT - panel_height - 10  # Прижато к левому нижнему углу

    # ===== ФОН =====
    panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)

    # Градиент
    for i in range(panel_height):
        ratio = i / max(1, panel_height - 1)
        r = int(20 + 10 * ratio)
        g = int(20 + 10 * ratio)
        b = int(40 + 15 * ratio)
        pygame.draw.line(panel_surface, (r, g, b, 220), (0, i), (panel_width, i))

    # Рамка
    pygame.draw.rect(panel_surface, GOLD, panel_surface.get_rect(), 2, border_radius=8)

    # Уголки
    corner = 10
    for cx, cy in [(0, 0), (panel_width - corner, 0),
                   (0, panel_height - corner), (panel_width - corner, panel_height - corner)]:
        pygame.draw.rect(panel_surface, GOLD, (cx, cy, corner, corner), 2, border_radius=2)

    game.screen.blit(panel_surface, (panel_x, panel_y))

    # ===== ЗАГОЛОВОК =====
    title_text = game.font_medium.render("СОБЫТИЯ", True, GOLD)
    game.screen.blit(title_text, (panel_x + 15, panel_y + 8))

    # Разделитель
    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 15, panel_y + 34),
                     (panel_x + panel_width - 15, panel_y + 34), 1)

    # ===== ТЕКСТ =====
    max_text_width = panel_width - 30
    line_height = 18
    text_start_y = panel_y + 42
    text_end_y = panel_y + panel_height - 8

    # Максимальное количество строк, которое влезает
    max_lines = (text_end_y - text_start_y) // line_height

    # 1. Разбиваем все сообщения на строки
    все_строки = []
    for msg in game.log_messages:
        строки_сообщения = разбить_текст_на_строки(msg, max_text_width, game.font_small)
        # Отделяем сообщения пустой строкой для читаемости
        все_строки.append(строки_сообщения)

    # 2. Разворачиваем с конца (последние сообщения важнее)
    # и собираем плоский список строк
    flat_lines = []
    for строки_сообщения in reversed(все_строки):
        # Внутри сообщения строки должны идти в прямом порядке
        for строка in reversed(строки_сообщения):
            flat_lines.append(строка)
        flat_lines.append("")  # Отступ между сообщениями

    # 3. Берём только те, что влезают
    visible_lines = flat_lines[:max_lines]

    # 4. Рисуем снизу вверх, но теперь мы знаем точное количество
    # Чтобы текст не прилипал к заголовку, начинаем рисовать с конца
    y = text_end_y

    for i in range(len(visible_lines) - 1, -1, -1):
        line = visible_lines[i]
        if line:  # Если это не пустая строка-разделитель
            # Определяем цвет (по ключевым словам)
            color = WHITE
            if "День" in line or "Наступил" in line:
                color = GOLD
            elif "+" in line and ("здоровья" in line or "опыта" in line or "HP" in line):
                color = HEALTH_GREEN
            elif "-" in line and ("жажда" in line or "сытость" in line or "HP" in line):
                color = BLOOD_RED
            elif "Получен" in line or "найдено" in line:
                color = HEALTH_YELLOW

            msg_surface = game.font_small.render(line, True, color)
            game.screen.blit(msg_surface, (panel_x + 15, y))

        y -= line_height