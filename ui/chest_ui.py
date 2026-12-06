import pygame
from config import *


# ===== Вспомогательные =====

def _draw_panel(surface, rect, fill_top=(20, 22, 40), fill_bottom=(12, 13, 26),
                border=GOLD, radius=8):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        r = int(fill_top[0] + (fill_bottom[0] - fill_top[0]) * ratio)
        g = int(fill_top[1] + (fill_bottom[1] - fill_top[1]) * ratio)
        b = int(fill_top[2] + (fill_bottom[2] - fill_top[2]) * ratio)
        pygame.draw.line(panel, (r, g, b, 235), (0, i), (rect.width, i))
    pygame.draw.rect(panel, border, panel.get_rect(), 2, border_radius=radius)
    surface.blit(panel, rect.topleft)

    corner = 12
    for cx, cy in [(0, 0), (rect.width - corner, 0),
                   (0, rect.height - corner), (rect.width - corner, rect.height - corner)]:
        pygame.draw.rect(panel, border, (cx, cy, corner, corner), 2, border_radius=3)
    surface.blit(panel, rect.topleft)


def _draw_arrow_button(surface, rect, direction, font, hover=False):
    shadow = rect.move(0, 2)
    pygame.draw.rect(surface, (0, 0, 0, 120), shadow, border_radius=6)
    if hover:
        bg, border, txt = GOLD, (255, 230, 140), BLACK
    else:
        bg, border, txt = DARK_RED, GOLD, WHITE
    pygame.draw.rect(surface, bg, rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 2, border_radius=6)
    label = font.render(direction, True, txt)
    surface.blit(label, (rect.centerx - label.get_width() // 2,
                         rect.centery - label.get_height() // 2))


def _draw_back_button(surface, rect, font, hover=False):
    shadow = rect.move(0, 2)
    pygame.draw.rect(surface, (0, 0, 0, 120), shadow, border_radius=6)
    if hover:
        bg, border, txt = GOLD, (255, 230, 140), BLACK
    else:
        bg, border, txt = DARK_RED, GOLD, WHITE
    pygame.draw.rect(surface, bg, rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 2, border_radius=6)
    label = font.render("НАЗАД", True, txt)
    surface.blit(label, (rect.centerx - label.get_width() // 2,
                         rect.centery - label.get_height() // 2))


def _draw_column_header(surface, rect, title, font):
    pygame.draw.rect(surface, (28, 28, 46), rect, border_radius=6)
    pygame.draw.rect(surface, (90, 80, 50), rect, 1, border_radius=6)
    label = font.render(title, True, GOLD)
    surface.blit(label, (rect.centerx - label.get_width() // 2,
                         rect.centery - label.get_height() // 2))


def _draw_scrollbar(surface, track_rect, scroll, total, visible):
    """Тонкий вертикальный скроллбар."""
    pygame.draw.rect(surface, (25, 25, 40), track_rect, border_radius=4)
    if total <= visible:
        return
    ratio = visible / total
    thumb_h = max(24, int(track_rect.height * ratio))
    max_scroll = total - visible
    progress = scroll / max_scroll if max_scroll else 0
    thumb_y = track_rect.y + int((track_rect.height - thumb_h) * progress)
    pygame.draw.rect(surface, GOLD,
                     (track_rect.x, thumb_y, track_rect.width, thumb_h),
                     border_radius=4)


# ===== Основная отрисовка =====

def draw_chest(game):
    """Окно сундука: по центру, без эмодзи, с прокруткой колёсиком."""
    if not hasattr(game, 'chest_inventory'):
        game.chest_inventory = []
    if not hasattr(game, 'chest_scroll_left'):
        game.chest_scroll_left = 0
    if not hasattr(game, 'chest_scroll_right'):
        game.chest_scroll_right = 0

    # Затемнение
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    # ===== Панель по центру =====
    panel_w = min(980, WIDTH - 80)
    panel_h = min(620, HEIGHT - 80)
    panel_rect = pygame.Rect(
        (WIDTH - panel_w) // 2,
        (HEIGHT - panel_h) // 2,
        panel_w, panel_h
    )
    _draw_panel(game.screen, panel_rect)

    # Заголовок (без эмодзи)
    title = game.font_large.render("СУНДУК", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2,
                             panel_rect.y + 15))
    pygame.draw.line(game.screen, GOLD,
                     (panel_rect.x + 40, panel_rect.y + 55),
                     (panel_rect.right - 40, panel_rect.y + 55), 1)

    # ===== Данные =====
    инвентарь_словарь = {}
    for предмет in game.игрок["инвентарь"]:
        инвентарь_словарь[предмет] = инвентарь_словарь.get(предмет, 0) + 1

    сундук_словарь = {}
    for предмет in game.chest_inventory:
        сундук_словарь[предмет] = сундук_словарь.get(предмет, 0) + 1

    # ===== Заголовки колонок =====
    col_gap = 20
    col_w = (panel_rect.width - 60 - col_gap) // 2
    header_y = panel_rect.y + 75
    left_header = pygame.Rect(panel_rect.x + 30, header_y, col_w, 40)
    right_header = pygame.Rect(panel_rect.x + 30 + col_w + col_gap, header_y, col_w, 40)

    total_inv = sum(инвентарь_словарь.values())
    total_chest = sum(сундук_словарь.values())
    _draw_column_header(game.screen, left_header,
                        f"ИНВЕНТАРЬ  ({total_inv})", game.font_medium)
    _draw_column_header(game.screen, right_header,
                        f"СУНДУК  ({total_chest})", game.font_medium)

    # ===== Область списков =====
    list_top = header_y + 50
    back_h = 46
    list_bottom = panel_rect.bottom - back_h - 30
    list_h = list_bottom - list_top
    row_h = 38
    visible_rows = max(1, list_h // row_h)

    game.chest_inventory_items = []

    def draw_column(items_dict, scroll, side, col_rect):
        """Рисует одну колонку с обрезкой и скроллом."""
        # Маска-обрезка, чтобы ничего не выходило за границы
        clip = game.screen.get_clip()
        game.screen.set_clip(col_rect)

        if not items_dict:
            empty = game.font_small.render("— пусто —", True, GRAY)
            game.screen.blit(empty, (col_rect.x + 10, list_top + 15))
            game.screen.set_clip(clip)
            return

        items = list(items_dict.items())
        total = len(items)
        max_scroll = max(0, total - visible_rows)
        scroll = max(0, min(scroll, max_scroll))

        start = scroll
        end = min(start + visible_rows, total)

        y = list_top
        for i in range(start, end):
            предмет, количество = items[i]
            row_rect = pygame.Rect(col_rect.x, y, col_rect.width, row_h - 6)

            hover = row_rect.collidepoint(pygame.mouse.get_pos())
            if hover:
                pygame.draw.rect(game.screen, (45, 40, 30), row_rect, border_radius=6)
                pygame.draw.rect(game.screen, (100, 85, 50), row_rect, 1, border_radius=6)
            else:
                pygame.draw.rect(game.screen, (22, 22, 38), row_rect, border_radius=6)
                pygame.draw.rect(game.screen, (45, 45, 65), row_rect, 1, border_radius=6)

            # Маркер-точка
            marker_x = row_rect.x + 14 if side == 'left' else row_rect.x + 14
            marker_color = (120, 180, 255) if side == 'left' else GOLD
            pygame.draw.circle(game.screen, marker_color,
                               (marker_x, row_rect.centery), 4)

            name_text = game.font_small.render(предмет, True, WHITE)
            game.screen.blit(name_text, (row_rect.x + 30, row_rect.y + 8))

            count_text = game.font_small.render(f"x{количество}", True, GOLD)
            game.screen.blit(count_text, (row_rect.right - 130, row_rect.y + 8))

            if side == 'left':
                btn_rect = pygame.Rect(row_rect.right - 44, row_rect.y + 3, 34, 26)
                direction = ">"
                action = "to_chest"
            else:
                btn_rect = pygame.Rect(row_rect.right - 44, row_rect.y + 3, 34, 26)
                direction = "<"
                action = "to_inventory"

            _draw_arrow_button(game.screen, btn_rect, direction, game.font_small,
                               hover=btn_rect.collidepoint(pygame.mouse.get_pos()))
            game.chest_inventory_items.append((action, предмет, btn_rect))
            y += row_h

        game.screen.set_clip(clip)

        # Скроллбар справа от колонки
        if total > visible_rows:
            track = pygame.Rect(col_rect.right + 4, list_top, 6, list_h)
            _draw_scrollbar(game.screen, track, scroll, total, visible_rows)

        # Возвращаем актуальное значение (на случай, если обрезали)
        return scroll

    # Левая колонка
    left_col = pygame.Rect(left_header.x, list_top, col_w, list_h)
    game.chest_scroll_left = draw_column(
        инвентарь_словарь, game.chest_scroll_left, 'left', left_col
    ) or 0

    # Правая колонка
    right_col = pygame.Rect(right_header.x, list_top, col_w, list_h)
    game.chest_scroll_right = draw_column(
        сундук_словарь, game.chest_scroll_right, 'right', right_col
    ) or 0

    # Разделитель
    mid_x = panel_rect.centerx
    pygame.draw.line(game.screen, (70, 60, 40),
                     (mid_x, list_top), (mid_x, list_bottom), 1)

    # ===== Кнопка НАЗАД =====
    back_rect = pygame.Rect(panel_rect.centerx - 100,
                            panel_rect.bottom - back_h - 15, 200, back_h)
    _draw_back_button(game.screen, back_rect, game.font_medium,
                      hover=back_rect.collidepoint(pygame.mouse.get_pos()))
    game.chest_back = back_rect


# ===== Обработка кликов и колеса =====

def handle_chest_click(game, pos):
    """Обработка кликов в окне сундука."""
    if not hasattr(game, 'chest_inventory'):
        game.chest_inventory = []

    if hasattr(game, 'chest_back') and game.chest_back.collidepoint(pos):
        game.режим = "игра"
        return

    if hasattr(game, 'chest_inventory_items'):
        for action, предмет, rect in game.chest_inventory_items:
            if rect.collidepoint(pos):
                if action == "to_chest":
                    if game.inventory.has_item(предмет):
                        game.inventory.remove_item(предмет)
                        game.chest_inventory.append(предмет)
                        game.add_to_log(f"📦 {предмет} перемещён в сундук")

                elif action == "to_inventory":
                    if предмет in game.chest_inventory:
                        game.chest_inventory.remove(предмет)
                        game.inventory.add_item(предмет)
                        game.add_to_log(f"📦 {предмет} взят из сундука")

                return


def handle_chest_scroll(game, event):
    """Обработка колеса мыши в окне сундука.

    Вызывать из главного цикла при event.type == pygame.MOUSEWHEEL,
    когда game.режим == 'сундук' (или как у вас называется).
    """
    if not hasattr(game, 'chest_scroll_left'):
        game.chest_scroll_left = 0
    if not hasattr(game, 'chest_scroll_right'):
        game.chest_scroll_right = 0

    mouse_pos = pygame.mouse.get_pos()

    # Определяем, над какой колонкой находится курсор
    # Нужны те же геометрии, что и в draw_chest — проще всего восстановить
    panel_w = min(980, WIDTH - 80)
    panel_h = min(620, HEIGHT - 80)
    panel_rect = pygame.Rect(
        (WIDTH - panel_w) // 2,
        (HEIGHT - panel_h) // 2,
        panel_w, panel_h
    )

    col_gap = 20
    col_w = (panel_rect.width - 60 - col_gap) // 2
    header_y = panel_rect.y + 75
    left_col = pygame.Rect(panel_rect.x + 30, header_y + 50, col_w,
                           panel_rect.bottom - 30 - 46 - (header_y + 50))
    right_col = pygame.Rect(panel_rect.x + 30 + col_w + col_gap, header_y + 50,
                            col_w, left_col.height)

    # Кол-во строк, которые влезают
    row_h = 38
    visible_rows = max(1, left_col.height // row_h)

    # Прокрутка
    delta = -event.y  # колесо вверх = -1 → хотим scroll-1

    if left_col.collidepoint(mouse_pos):
        инвентарь = {}
        for п in game.игрок["инвентарь"]:
            инвентарь[п] = инвентарь.get(п, 0) + 1
        max_scroll = max(0, len(инвентарь) - visible_rows)
        game.chest_scroll_left = max(0, min(game.chest_scroll_left + delta, max_scroll))
    elif right_col.collidepoint(mouse_pos):
        сундук = {}
        for п in game.chest_inventory:
            сундук[п] = сундук.get(п, 0) + 1
        max_scroll = max(0, len(сундук) - visible_rows)
        game.chest_scroll_right = max(0, min(game.chest_scroll_right + delta, max_scroll))


def get_chest_layout():
    """Возвращает словарь с геометрией окна сундука.

    Используется и в draw_chest, и в _handle_scroll — чтобы не дублировать.
    """
    panel_w = min(980, WIDTH - 80)
    panel_h = min(620, HEIGHT - 80)
    panel_rect = pygame.Rect(
        (WIDTH - panel_w) // 2,
        (HEIGHT - panel_h) // 2,
        panel_w, panel_h
    )
    col_gap = 20
    col_w = (panel_rect.width - 60 - col_gap) // 2
    header_y = panel_rect.y + 75
    list_top = header_y + 50
    back_h = 46
    list_bottom = panel_rect.bottom - back_h - 30
    list_h = list_bottom - list_top

    return {
        "panel": panel_rect,
        "left_col": pygame.Rect(panel_rect.x + 30, list_top, col_w, list_h),
        "right_col": pygame.Rect(panel_rect.x + 30 + col_w + col_gap,
                                 list_top, col_w, list_h),
        "row_h": 38,
        "visible_rows": max(1, list_h // 38),
        "list_top": list_top,
        "header_y": header_y,
        "back_h": back_h,
    }