# ui/panels/log_panel.py
import pygame
from config import *
from ui.widgets import разбить_текст_на_строки


def draw_log_panel(game):
    """Отрисовка панели событий с переносом строк и прокруткой."""
    panel_width = 350
    panel_height = 200
    panel_x = 10
    panel_y = HEIGHT - panel_height - 10

    # ===== ФОН =====
    panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
    for i in range(panel_height):
        ratio = i / max(1, panel_height - 1)
        r = int(20 + 10 * ratio)
        g = int(20 + 10 * ratio)
        b = int(40 + 15 * ratio)
        pygame.draw.line(panel_surface, (r, g, b, 220), (0, i), (panel_width, i))

    pygame.draw.rect(panel_surface, GOLD, panel_surface.get_rect(), 2, border_radius=8)

    # Угловые акценты: рисуем внутри рамки, чтобы не спорить с border_radius=8
    corner = 8
    inset = 3
    for cx, cy in [(inset, inset),
                   (panel_width - corner - inset, inset),
                   (inset, panel_height - corner - inset),
                   (panel_width - corner - inset, panel_height - corner - inset)]:
        pygame.draw.rect(panel_surface, GOLD, (cx, cy, corner, corner), 1, border_radius=2)

    game.screen.blit(panel_surface, (panel_x, panel_y))

    # ===== ЗАГОЛОВОК =====
    title_text = game.font_medium.render("СОБЫТИЯ", True, GOLD)
    game.screen.blit(title_text, (panel_x + 15, panel_y + 8))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 15, panel_y + 34),
                     (panel_x + panel_width - 15, panel_y + 34), 1)

    # ===== ГЕОМЕТРИЯ ТЕКСТА =====
    max_text_width = panel_width - 30
    line_height = max(game.font_small.get_height(), 12)  # привязка к шрифту
    msg_gap = 6
    text_start_y = panel_y + 42
    text_end_y = panel_y + panel_height - 16
    available_h = text_end_y - text_start_y

    # ===== 1. РАЗБИВАЕМ СООБЩЕНИЯ =====
    блоки = []
    for msg in game.log_messages:
        строки = разбить_текст_на_строки(msg, max_text_width, game.font_small)
        if строки:
            блоки.append(строки)

    total = sum(len(б) for б in блоки)

    # ===== 2. ВЫЧИСЛЯЕМ ВИДИМЫЕ СТРОКИ С УЧЁТОМ msg_gap =====
    # Идём с конца (свежие сообщения внизу) и набираем строки,
    # пока хватает высоты. Это единственный корректный способ учесть
    # и line_height, и msg_gap одновременно.
    def собрать_видимые(снизу_вверх=True):
        """Возвращает список (строка, is_last, y_смещение_от_низа_блока)."""
        результат = []
        занято = 0
        # Проходим блоки в нужном порядке
        порядок = range(len(блоки) - 1, -1, -1) if снизу_вверх else range(len(блоки))
        for bi in порядок:
            блок = блоки[bi]
            # Внутри блока тоже идём с конца, если снизу вверх
            j_порядок = range(len(блок) - 1, -1, -1) if снизу_вверх else range(len(блок))
            for j in j_порядок:
                строка = блок[j]
                is_last = (j == len(блок) - 1)
                # Высота, которую займёт эта строка (+gap, если она последняя в блоке)
                нужная = line_height + (msg_gap if is_last else 0)
                if занято + line_height > available_h:
                    return результат
                результат.append((строка, is_last))
                занято += нужная
            # Если блок закончился, а gap уже учтён в is_last — ок.
        return результат

    # Свежие сообщения — внизу. Прокрутка вверх = log_scroll > 0.
    # Сначала берём ВСЕ видимые строки с конца с учётом прокрутки:
    # log_scroll — сколько строк (в единицах line_height) мы подняли вверх.
    # Чтобы не усложнять, считаем прокрутку в строках.
    # Собираем полный плоский список (строка, is_last) в прямом порядке:
    плоский = []
    for блок in блоки:
        for j, строка in enumerate(блок):
            плоский.append((строка, j == len(блок) - 1))

    total = len(плоский)

    # Сколько строк реально влезает (с учётом gap для is_last)
    max_lines = 0
    занято = 0
    for _, is_last in reversed(плоский):
        нужная = line_height + (msg_gap if is_last else 0)
        if занято + line_height > available_h:
            break
        max_lines += 1
        занято += нужная

    max_lines = max(1, max_lines)

    # ===== 3. ПРОКРУТКА =====
    if total > max_lines:
        max_scroll = total - max_lines
        game.log_scroll = max(0, min(game.log_scroll, max_scroll))
        end = total - game.log_scroll          # эксклюзивный конец
        start = end - max_lines                # инклюзивное начало
        start = max(0, start)
    else:
        game.log_scroll = 0
        start = 0
        end = total

    видимые = плоский[start:end]

    # ===== 4. ОТРИСОВКА =====
    y = text_start_y
    for строка, is_last in видимые:
        if y + line_height > text_end_y:
            break

        color = WHITE
        if "День" in строка or "Наступил" in строка:
            color = GOLD
        elif "+" in строка and ("здоровья" in строка or "опыта" in строка or "HP" in строка):
            color = HEALTH_GREEN
        elif "-" in строка and ("жажда" in строка or "сытость" in строка or "HP" in строка):
            color = BLOOD_RED
        elif "Получен" in строка or "найдено" in строка or "Получено" in строка:
            color = HEALTH_YELLOW

        msg_surface = game.font_small.render(строка, True, color)
        game.screen.blit(msg_surface, (panel_x + 15, y))

        y += line_height
        if is_last:
            y += msg_gap

    # ===== 5. СКРОЛЛБАР =====
    if total > max_lines:
        # Рисуем внутри панели, не перекрывая рамку
        track_x = panel_x + panel_width - 10
        track_y = text_start_y
        track_h = text_end_y - text_start_y

        pygame.draw.rect(game.screen, (30, 30, 45),
                         (track_x, track_y, 4, track_h), border_radius=2)

        thumb_h = max(20, int(track_h * max_lines / total))
        max_scroll = total - max_lines
        # progress: 0 = внизу (свежие), 1 = вверху (старые)
        progress = game.log_scroll / max_scroll if max_scroll else 0
        thumb_y = track_y + int((track_h - thumb_h) * progress)

        pygame.draw.rect(game.screen, GOLD,
                         (track_x, thumb_y, 4, thumb_h), border_radius=2)