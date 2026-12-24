import pygame
import random
from config import *
from systems import merchant as торговец
from entities import items as предметы
from ui.widgets import разбить_текст_на_строки, play_ui_sound
from systems.merchant import trade_buy_item, trade_sell_item


# ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====

def _draw_button(surface, rect, text, font, hover=False, primary=True, disabled=False, game=None):
    """Универсальная кнопка с тенью + UI-звуки."""
    if game is not None and not disabled:
        if not hasattr(game, '_hover_rects'):
            game._hover_rects = set()
        key = (rect.x, rect.y, rect.width, rect.height)
        was_hover = key in game._hover_rects
        if hover and not was_hover:
            play_ui_sound("hover", volume=0.35)
        if hover:
            game._hover_rects.add(key)
        else:
            game._hover_rects.discard(key)

    shadow = rect.move(0, 2)
    pygame.draw.rect(surface, (0, 0, 0, 100), shadow, border_radius=6)

    if disabled:
        bg, border, txt_color = (40, 40, 50), (90, 90, 100), (150, 150, 160)
    elif hover:
        bg, border, txt_color = GOLD, (255, 230, 140), BLACK
    elif primary:
        bg, border, txt_color = DARK_RED, GOLD, WHITE
    else:
        bg, border, txt_color = (30, 30, 50), GOLD, WHITE

    pygame.draw.rect(surface, bg, rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 2, border_radius=6)

    label = font.render(text, True, txt_color)
    surface.blit(label, (rect.centerx - label.get_width() // 2,
                         rect.centery - label.get_height() // 2))


def _draw_panel_bg(surface, rect):
    """Градиентный фон панели с рамкой и уголками."""
    panel_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        r = int(20 + 15 * ratio)
        g = int(22 + 10 * ratio)
        b = int(40 + 20 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 240), (0, i), (rect.width, i))

    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    corner = 12
    for cx, cy in [(0, 0), (rect.width - corner, 0),
                   (0, rect.height - corner), (rect.width - corner, rect.height - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)

    surface.blit(panel_surf, rect.topleft)


def _draw_item_row_bg(surface, rect, hover=False):
    if hover:
        pygame.draw.rect(surface, (45, 40, 30), rect, border_radius=6)
        pygame.draw.rect(surface, (100, 85, 50), rect, 1, border_radius=6)
    else:
        pygame.draw.rect(surface, (22, 22, 38), rect, border_radius=6)
        pygame.draw.rect(surface, (45, 45, 65), rect, 1, border_radius=6)


# ===== МЕНЮ ВЫБОРА: КВЕСТЫ ИЛИ ТОРГОВЛЯ =====

def draw_quest_trade_menu(game):
    """Меню выбора: Квесты или Торговля."""
    if not hasattr(game, 'quest_trade_animation_progress'):
        game.quest_trade_animation_progress = 0
    if game.quest_trade_animation_progress < 1:
        game.quest_trade_animation_progress += 0.08
        if game.quest_trade_animation_progress > 1:
            game.quest_trade_animation_progress = 1

    if hasattr(game, 'backgrounds') and game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    panel_w = 500
    panel_h = 360
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - panel_h) // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel_bg(game.screen, panel_rect)

    title = game.font_large.render("СТРАННИК", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 25))

    greeting = game.font_small.render('"Чем могу помочь?"', True, (200, 200, 180))
    game.screen.blit(greeting, (panel_rect.centerx - greeting.get_width() // 2, panel_y + 70))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 30, panel_y + 105),
                     (panel_x + panel_w - 30, panel_y + 105), 1)

    mouse_pos = pygame.mouse.get_pos()

    quest_rect = pygame.Rect(panel_rect.centerx - 190, panel_y + 130, 380, 60)
    trade_rect = pygame.Rect(panel_rect.centerx - 190, panel_y + 205, 380, 60)
    back_rect = pygame.Rect(panel_rect.centerx - 70, panel_y + panel_h - 50, 140, 36)

    _draw_button(game.screen, quest_rect, "КВЕСТЫ", game.font_medium,
                 hover=quest_rect.collidepoint(mouse_pos), primary=False, game=game)
    _draw_button(game.screen, trade_rect, "ТОРГОВЛЯ", game.font_medium,
                 hover=trade_rect.collidepoint(mouse_pos), primary=False, game=game)
    _draw_button(game.screen, back_rect, "НАЗАД", game.font_small,
                 hover=back_rect.collidepoint(mouse_pos), game=game)

    game.quest_trade_buttons = [("quests", quest_rect), ("trade", trade_rect), ("back", back_rect)]
    game.quest_trade_back = back_rect


# ===== ОСНОВНОЕ ОКНО ТОРГОВЦА =====

def draw_trade(game):
    """Отрисовка окна торговца."""
    if not hasattr(game, 'trade_animation_progress'):
        game.trade_animation_progress = 0
    if game.trade_animation_progress < 1:
        game.trade_animation_progress += 0.08
        if game.trade_animation_progress > 1:
            game.trade_animation_progress = 1

    if hasattr(game, 'backgrounds') and game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    panel_w = 960
    panel_h = 580
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - (panel_h + 130)) // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel_bg(game.screen, panel_rect)

    title = game.font_large.render(game.trader_name, True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 20))

    greeting = game.font_small.render(f'"{game.trader_greeting}"', True, (200, 200, 180))
    game.screen.blit(greeting, (panel_rect.centerx - greeting.get_width() // 2, panel_y + 65))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 40, panel_y + 100),
                     (panel_x + panel_w - 40, panel_y + 100), 1)

    mouse_pos = pygame.mouse.get_pos()

    coins_text = game.font_medium.render(f"Монеты: {game.игрок.get('монета', 0)}", True, GOLD)
    game.screen.blit(coins_text, (panel_x + 40, panel_y + 115))

    buy_rect = pygame.Rect(panel_x + panel_w - 280, panel_y + 110, 115, 38)
    sell_rect = pygame.Rect(panel_x + panel_w - 155, panel_y + 110, 115, 38)

    buy_active = (game.trade_mode == "buy")
    sell_active = (game.trade_mode == "sell")

    _draw_button(game.screen, buy_rect, "КУПИТЬ", game.font_small,
                 hover=buy_rect.collidepoint(mouse_pos),
                 primary=not buy_active, disabled=buy_active, game=game)
    _draw_button(game.screen, sell_rect, "ПРОДАТЬ", game.font_small,
                 hover=sell_rect.collidepoint(mouse_pos),
                 primary=not sell_active, disabled=sell_active, game=game)

    game.trade_buttons = [
        ("buy_mode", buy_rect),
        ("sell_mode", sell_rect),
    ]

    headers = ["ПРЕДМЕТ", "ХАРАКТЕРИСТИКИ", "ЦЕНА", "ДЕЙСТВИЕ"]
    header_x = [panel_x + 80, panel_x + 300, panel_x + 580, panel_x + 720]
    for i, header in enumerate(headers):
        h = game.font_small.render(header, True, GOLD)
        game.screen.blit(h, (header_x[i], panel_y + 165))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 50, panel_y + 190),
                     (panel_x + panel_w - 50, panel_y + 190), 1)

    if game.trade_mode == "buy":
        _draw_trade_buy(game, panel_rect)
    else:
        _draw_trade_sell(game, panel_rect)

    _draw_trade_tips(game, panel_rect)

    back_rect = pygame.Rect(panel_rect.centerx - 90, panel_y + panel_h - 55, 180, 40)
    _draw_button(game.screen, back_rect, "НАЗАД", game.font_small,
                 hover=back_rect.collidepoint(mouse_pos), game=game)
    game.trade_buttons.append(("back", back_rect))


# ===== РЕЖИМ ПОКУПКИ =====

def _draw_trade_buy(game, panel_rect):
    panel_x, panel_y = panel_rect.topleft
    panel_w, panel_h = panel_rect.width, panel_rect.height

    товары_список = sorted(game.trade_goods.items(), key=lambda x: x[0])
    if not hasattr(game, 'trade_scroll'):
        game.trade_scroll = 0

    visible_items = 6
    item_height = 58
    start_y = panel_y + 205
    max_scroll = max(0, len(товары_список) - visible_items)
    game.trade_scroll = max(0, min(game.trade_scroll, max_scroll))

    if len(товары_список) > visible_items:
        track_x = panel_x + panel_w - 50
        track_y = start_y
        track_h = visible_items * item_height
        pygame.draw.rect(game.screen, (25, 25, 40), (track_x, track_y, 6, track_h), border_radius=3)
        thumb_h = max(20, int(track_h * visible_items / len(товары_список)))
        progress = game.trade_scroll / max_scroll if max_scroll else 0
        thumb_y = track_y + int((track_h - thumb_h) * progress)
        pygame.draw.rect(game.screen, GOLD, (track_x, thumb_y, 6, thumb_h), border_radius=3)

    game.trade_items = []
    start_index = game.trade_scroll
    end_index = min(start_index + visible_items, len(товары_список))

    for i in range(start_index, end_index):
        предмет, данные = товары_список[i]
        y = start_y + (i - start_index) * item_height

        row_rect = pygame.Rect(panel_x + 40, y, panel_w - 100, item_height - 6)
        hover = row_rect.collidepoint(pygame.mouse.get_pos())
        _draw_item_row_bg(game.screen, row_rect, hover=hover)

        if предмет in game.item_icons:
            icon = pygame.transform.scale(game.item_icons[предмет], (40, 40))
            game.screen.blit(icon, (row_rect.x + 15, row_rect.y + 6))
            name_x = row_rect.x + 65
        else:
            name_x = row_rect.x + 20

        name_text = game.font_small.render(предмет, True, WHITE)
        game.screen.blit(name_text, (name_x, row_rect.y + 8))

        item_data = предметы.предметы.get(предмет, {})
        item_type = item_data.get("тип", "")
        if item_type == "оружие":
            stats = f"Урон: +{item_data.get('урон', 0)}"
        elif item_type == "броня":
            stats = f"Защита: +{item_data.get('защита', 0)}"
        elif item_type == "еда":
            stats = f"Восст.: {item_data.get('здоровье', 0)} HP"
        else:
            stats = item_type.capitalize() if item_type else "—"

        stats_text = game.font_tiny.render(stats, True, (180, 180, 160))
        game.screen.blit(stats_text, (name_x, row_rect.y + 28))

        price_text = game.font_small.render(f"{данные['цена']}", True, GOLD)
        game.screen.blit(price_text, (row_rect.x + 540, row_rect.y + 12))

        btn1_rect = pygame.Rect(row_rect.x + 660, row_rect.y + 8, 50, 28)
        btn5_rect = pygame.Rect(row_rect.x + 720, row_rect.y + 8, 50, 28)

        _draw_button(game.screen, btn1_rect, "x1", game.font_small,
                     hover=btn1_rect.collidepoint(pygame.mouse.get_pos()), game=game)
        _draw_button(game.screen, btn5_rect, "x5", game.font_small,
                     hover=btn5_rect.collidepoint(pygame.mouse.get_pos()), game=game)

        game.trade_items.append(("buy_1", предмет, btn1_rect))
        game.trade_items.append(("buy_5", предмет, btn5_rect))


# ===== РЕЖИМ ПРОДАЖИ =====

def _draw_trade_sell(game, panel_rect):
    panel_x, panel_y = panel_rect.topleft
    panel_w, panel_h = panel_rect.width, panel_rect.height

    if hasattr(game, 'inventory') and game.inventory is not None:
        подсчёт = game.inventory.get_inventory_dict()
    else:
        подсчёт = {}
        for предмет in game.игрок.get("инвентарь", []):
            подсчёт[предмет] = подсчёт.get(предмет, 0) + 1

    if not подсчёт:
        empty_text = game.font_medium.render("Инвентарь пуст", True, GRAY)
        game.screen.blit(empty_text, (panel_rect.centerx - empty_text.get_width() // 2, panel_y + 300))
        return

    предметы_список = sorted(list(подсчёт.items()), key=lambda x: x[0])

    if not hasattr(game, 'trade_scroll'):
        game.trade_scroll = 0

    visible_items = 6
    item_height = 58
    start_y = panel_y + 205
    max_scroll = max(0, len(предметы_список) - visible_items)
    game.trade_scroll = max(0, min(game.trade_scroll, max_scroll))

    if len(предметы_список) > visible_items:
        track_x = panel_x + panel_w - 50
        track_y = start_y
        track_h = visible_items * item_height
        pygame.draw.rect(game.screen, (25, 25, 40), (track_x, track_y, 6, track_h), border_radius=3)
        thumb_h = max(20, int(track_h * visible_items / len(предметы_список)))
        progress = game.trade_scroll / max_scroll if max_scroll else 0
        thumb_y = track_y + int((track_h - thumb_h) * progress)
        pygame.draw.rect(game.screen, GOLD, (track_x, thumb_y, 6, thumb_h), border_radius=3)

    game.trade_items = []
    start_index = game.trade_scroll
    end_index = min(start_index + visible_items, len(предметы_список))

    for i in range(start_index, end_index):
        предмет, количество = предметы_список[i]
        y = start_y + (i - start_index) * item_height

        row_rect = pygame.Rect(panel_x + 40, y, panel_w - 100, item_height - 6)
        hover = row_rect.collidepoint(pygame.mouse.get_pos())
        _draw_item_row_bg(game.screen, row_rect, hover=hover)

        if предмет in game.item_icons:
            icon = pygame.transform.scale(game.item_icons[предмет], (40, 40))
            game.screen.blit(icon, (row_rect.x + 15, row_rect.y + 6))
            name_x = row_rect.x + 65
        else:
            name_x = row_rect.x + 20

        name_text = game.font_small.render(предмет, True, WHITE)
        game.screen.blit(name_text, (name_x, row_rect.y + 8))

        qty_text = game.font_small.render(f"x{количество}", True, GOLD)
        game.screen.blit(qty_text, (row_rect.x + 360, row_rect.y + 12))

        цена_продажи = 1
        if предмет in предметы.предметы:
            цена_покупки = предметы.предметы[предмет].get("цена", 2)
            цена_продажи = max(1, int(цена_покупки * 0.7))

        price_text = game.font_small.render(f"{цена_продажи}", True, GOLD)
        game.screen.blit(price_text, (row_rect.x + 540, row_rect.y + 12))

        btn1_rect = pygame.Rect(row_rect.x + 660, row_rect.y + 8, 50, 28)
        btn_all_rect = pygame.Rect(row_rect.x + 720, row_rect.y + 8, 50, 28)

        _draw_button(game.screen, btn1_rect, "1", game.font_small,
                     hover=btn1_rect.collidepoint(pygame.mouse.get_pos()), game=game)
        _draw_button(game.screen, btn_all_rect, "ВСЕ", game.font_small,
                     hover=btn_all_rect.collidepoint(pygame.mouse.get_pos()), game=game)

        game.trade_items.append(("sell_1", предмет, btn1_rect, цена_продажи))
        game.trade_items.append(("sell_all", предмет, btn_all_rect, цена_продажи, количество))


# ===== ПАНЕЛЬ СОВЕТОВ =====

def _draw_trade_tips(game, panel_rect):
    """Панель советов торговца — встроена в правый нижний угол."""
    торговец_данные = торговец.торговцы.get(game.trade_location, {})
    советы = торговец_данные.get("советы", [])
    if not советы:
        return

    if not hasattr(game, 'current_tip') or game.current_tip is None:
        game.current_tip = random.choice(советы)

    tips_w = 320
    tips_h = 110
    tips_x = panel_rect.right - tips_w
    tips_y = panel_rect.bottom + 20

    tips_rect = pygame.Rect(tips_x, tips_y, tips_w, tips_h)
    pygame.draw.rect(game.screen, (18, 18, 32), tips_rect, border_radius=6)
    pygame.draw.rect(game.screen, (90, 80, 50), tips_rect, 1, border_radius=6)

    tips_title = game.font_small.render("СОВЕТ ТОРГОВЦА", True, GOLD)
    game.screen.blit(tips_title, (tips_x + 12, tips_y + 8))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (tips_x + 12, tips_y + 32),
                     (tips_x + tips_w - 12, tips_y + 32), 1)

    max_width = tips_w - 25
    строки = разбить_текст_на_строки(game.current_tip, max_width, game.font_small)
    строки = строки[:2]

    y_offset = tips_y + 40
    for i, строка in enumerate(строки):
        tip_text = game.font_small.render(f'"{строка}"', True, (220, 220, 200))
        game.screen.blit(tip_text, (tips_x + 12, y_offset + i * 18))

    if len(советы) > 1:
        tip_btn_rect = pygame.Rect(tips_rect.right - 60, tips_rect.bottom - 26, 48, 20)
        _draw_button(game.screen, tip_btn_rect, "ЕЩЁ", game.font_tiny,
                     hover=tip_btn_rect.collidepoint(pygame.mouse.get_pos()), game=game)
        game.trade_buttons.append(("ask_tip", tip_btn_rect))


# ===== ОБРАБОТКА КЛИКОВ =====

def handle_trade_click(game, pos):
    if not hasattr(game, 'trade_buttons'):
        return
    if not hasattr(game, 'trade_scroll'):
        game.trade_scroll = 0

    for action, *data in game.trade_buttons:
        if not data[0].collidepoint(pos):
            continue

        play_ui_sound("click", volume=0.5)

        if action == "back":
            game.режим = "игра"
            if hasattr(game, 'trade_buttons'):
                delattr(game, 'trade_buttons')
            if hasattr(game, 'trade_scroll'):
                delattr(game, 'trade_scroll')
            return

        elif action == "buy_mode":
            game.trade_mode = "buy"
            game.trade_scroll = 0
            return

        elif action == "sell_mode":
            game.trade_mode = "sell"
            game.trade_scroll = 0
            return

        elif action == "ask_tip":
            торговец_данные = торговец.торговцы.get(game.trade_location, {})
            советы = торговец_данные.get("советы", [])
            if советы:
                if len(советы) > 1:
                    новый_совет = random.choice(советы)
                    if hasattr(game, 'current_tip') and game.current_tip == новый_совет:
                        другие_советы = [с for с in советы if с != game.current_tip]
                        if другие_советы:
                            новый_совет = random.choice(другие_советы)
                    game.current_tip = новый_совет
                else:
                    game.current_tip = советы[0]
                game.add_to_log(f" {game.trader_name} дал новый совет")
            return

    if hasattr(game, 'trade_items'):
        for item_data in game.trade_items:
            if item_data[0] == "buy_1":
                action, предмет, rect = item_data
                if rect.collidepoint(pos):
                    play_ui_sound("click", volume=0.5)
                    trade_buy_item(game, предмет, 1)
                    return

            elif item_data[0] == "buy_5":
                action, предмет, rect = item_data
                if rect.collidepoint(pos):
                    play_ui_sound("click", volume=0.5)
                    trade_buy_item(game, предмет, 5)
                    return

            elif item_data[0] == "sell_1":
                action, предмет, rect, цена = item_data
                if rect.collidepoint(pos):
                    play_ui_sound("click", volume=0.5)
                    trade_sell_item(game, предмет, 1, цена)
                    return

            elif item_data[0] == "sell_all":
                action, предмет, rect, цена, количество = item_data
                if rect.collidepoint(pos):
                    play_ui_sound("click", volume=0.5)
                    trade_sell_item(game, предмет, количество, цена)
                    return