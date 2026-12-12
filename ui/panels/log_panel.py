import pygame
from config import *
from ui.widgets import разбить_текст_на_строки


def draw_log_panel(game):
    """Отрисовка панели событий с переносом строк и прокруткой."""
    # Параметры панели
    panel_width = 350
    panel_height = 200
    panel_x = 10
    panel_y = HEIGHT - panel_height - 10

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

    # 1. Разбиваем ВСЕ сообщения на строки
    все_строки = []
    for msg in game.log_messages:
        строки_сообщения = разбить_текст_на_строки(msg, max_text_width, game.font_small)
        for строка in строки_сообщения:
            все_строки.append(строка)
        все_строки.append("")  # Отступ между сообщениями

    # 2. Прокрутка (game.log_scroll — сдвиг от конца)
    total = len(все_строки)
    if total > max_lines:
        # Ограничиваем прокрутку
        max_scroll = total - max_lines
        game.log_scroll = max(0, min(game.log_scroll, max_scroll))

        start = max_scroll - game.log_scroll
        end = start + max_lines
        visible_lines = все_строки[start:end]
    else:
        game.log_scroll = 0
        visible_lines = все_строки

    # 3. Рисуем СВЕРХУ ВНИЗ
    y = text_start_y
    for line in visible_lines:
        if line:
            # Определяем цвет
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

        y += line_height

    # ===== ИНДИКАТОР ПРОКРУТКИ =====
    if total > max_lines:
        # Полоса прокрутки справа
        track_x = panel_x + panel_width - 8
        track_y = text_start_y
        track_h = text_end_y - text_start_y

        pygame.draw.rect(game.screen, (30, 30, 45), (track_x, track_y, 4, track_h), border_radius=2)

        thumb_h = max(20, int(track_h * max_lines / total))
        max_scroll = total - max_lines
        progress = (max_scroll - game.log_scroll) / max_scroll if max_scroll else 0
        thumb_y = track_y + int((track_h - thumb_h) * progress)

        pygame.draw.rect(game.screen, GOLD, (track_x, thumb_y, 4, thumb_h), border_radius=2)