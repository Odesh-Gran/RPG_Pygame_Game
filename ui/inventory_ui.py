import pygame
from config import *
from entities import items as предметы
from ui.widgets import draw_item_tooltip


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


def _draw_sub_panel(surface, rect, border=(90, 80, 50)):
    pygame.draw.rect(surface, (18, 18, 32), rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 1, border_radius=6)


def _draw_section_title(surface, rect, title, font):
    label = font.render(title, True, GOLD)
    surface.blit(label, (rect.centerx - label.get_width() // 2, rect.y + 8))
    pygame.draw.line(surface, (70, 60, 40),
                     (rect.x + 15, rect.y + 34),
                     (rect.right - 15, rect.y + 34), 1)


def _draw_cell(surface, rect, hover=False, filled=True, border=GOLD):
    if not filled:
        pygame.draw.rect(surface, (30, 30, 40), rect, border_radius=6)
        pygame.draw.rect(surface, (70, 70, 85), rect, 1, border_radius=6)
    elif hover:
        pygame.draw.rect(surface, (45, 40, 30), rect, border_radius=6)
        pygame.draw.rect(surface, border, rect, 2, border_radius=6)
    else:
        pygame.draw.rect(surface, (22, 22, 38), rect, border_radius=6)
        pygame.draw.rect(surface, border, rect, 1, border_radius=6)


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


def _draw_scrollbar(surface, track_rect, scroll, total, visible):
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


def _draw_equip_slot(surface, game, rect, item_key, label, bonus_key, bonus_color, font_small, font_tiny):
    """Рисует ячейку экипировки (оружие / броня / амулет)."""
    _draw_cell(surface, rect, hover=rect.collidepoint(pygame.mouse.get_pos()))

    item = game.игрок.get(item_key)
    if item:
        if item in game.item_icons:
            icon = pygame.transform.scale(game.item_icons[item], (rect.width - 16, rect.height - 16))
            surface.blit(icon, (rect.x + 8, rect.y + 8))
        else:
            name = font_small.render(item[:10] + ("..." if len(item) > 10 else ""), True, WHITE)
            surface.blit(name, (rect.centerx - name.get_width() // 2,
                                rect.centery - name.get_height() // 2))

            if item in предметы.предметы:
                bonus = предметы.предметы[item].get(bonus_key, 0)
                if bonus:
                    bonus_text = font_tiny.render(f"+{bonus}", True, bonus_color)
                    surface.blit(bonus_text, (rect.x + 6, rect.bottom - 20))
    else:
        empty = font_small.render("ПУСТО", True, GRAY)
        surface.blit(empty, (rect.centerx - empty.get_width() // 2,
                             rect.centery - empty.get_height() // 2))

    cap = font_tiny.render(label, True, GOLD)
    surface.blit(cap, (rect.centerx - cap.get_width() // 2, rect.bottom + 4))


# ===== Основная отрисовка =====

def draw_inventory(game):
    """Инвентарь — красивая версия с прокруткой."""
    if not hasattr(game, 'inventory_animation_progress'):
        game.inventory_animation_progress = 0
    if not hasattr(game, 'inventory_scroll'):
        game.inventory_scroll = 0

    if game.inventory_animation_progress < 1:
        game.inventory_animation_progress += 0.08
        if game.inventory_animation_progress > 1:
            game.inventory_animation_progress = 1

    mouse_pos = pygame.mouse.get_pos()

    # ===== ⬇️ ОЧИСТКА ФОНА (чтобы не было "шлейфа") ⬇️ =====
    if hasattr(game, 'backgrounds') and game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))
    # ========================================================

    # ===== Панель по центру =====
    panel_w = min(1300, WIDTH - 60)
    panel_h = min(620, HEIGHT - 60)
    panel_x = (WIDTH - panel_w) // 2
    panel_y_target = (HEIGHT - panel_h) // 2

    # Анимация выезда сверху
    start_y = -panel_h
    current_y = start_y + (panel_y_target - start_y) * game.inventory_animation_progress
    panel_y = int(current_y)
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel(game.screen, panel_rect)

    # Заголовок
    title = game.font_large.render("ИНВЕНТАРЬ", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.y + 15))
    pygame.draw.line(game.screen, GOLD,
                     (panel_rect.x + 40, panel_rect.y + 55),
                     (panel_rect.right - 40, panel_rect.y + 55), 1)

    # ===== ЛЕВАЯ КОЛОНКА: ЭКИПИРОВКА + ХАРАКТЕРИСТИКИ =====
    equip_w = 300
    equip_x = panel_rect.x + 30
    equip_y = panel_rect.y + 75
    # Оставляем отступ снизу под кнопку НАЗАД (60px) и отступ 15px
    equip_h = panel_rect.height - 75 - 75
    equip_rect = pygame.Rect(equip_x, equip_y, equip_w, equip_h)
    _draw_sub_panel(game.screen, equip_rect)

    _draw_section_title(game.screen, equip_rect, "ЭКИПИРОВКА", game.font_medium)

    cell_size = 80
    slot_y1 = equip_rect.y + 50
    slot_y2 = slot_y1 + cell_size + 30 # Уменьшили отступ между рядами

    # Оружие
    weapon_rect = pygame.Rect(equip_x + 20, slot_y1, cell_size, cell_size)
    _draw_equip_slot(game.screen, game, weapon_rect, 'оружие', "ОРУЖИЕ", "урон", BLOOD_RED,
                     game.font_small, game.font_tiny)
    game.equip_weapon_rect = weapon_rect

    # Броня
    armor_rect = pygame.Rect(equip_x + 20 + cell_size + 30, slot_y1, cell_size, cell_size)
    _draw_equip_slot(game.screen, game, armor_rect, 'броня', "БРОНЯ", "защита", HEALTH_GREEN,
                     game.font_small, game.font_tiny)
    game.equip_armor_rect = armor_rect

    # Амулет
    amulet_rect = pygame.Rect(equip_x + 20, slot_y2, cell_size, cell_size)
    _draw_equip_slot(game.screen, game, amulet_rect, 'амулет', "АМУЛЕТ", "защита", (120, 180, 255),
                     game.font_small, game.font_tiny)
    game.equip_amulet_rect = amulet_rect

    # ===== ХАРАКТЕРИСТИКИ =====
    stats_y = slot_y2 + cell_size + 25 # Придвинули выше
    stats_title = game.font_small.render("СОСТОЯНИЕ", True, GOLD)
    game.screen.blit(stats_title, (equip_rect.centerx - stats_title.get_width() // 2, stats_y))

    health = game.font_small.render(
        f"Здоровье: {game.игрок['здоровье']}/{game.игрок['макс_здоровье']}",
        True, HEALTH_GREEN)
    game.screen.blit(health, (equip_rect.x + 20, stats_y + 25))

    mana = game.font_small.render(
        f"Мана: {game.игрок.get('мана', 0)}/{game.игрок.get('макс_мана', 50)}",
        True, (120, 180, 255))
    game.screen.blit(mana, (equip_rect.x + 20, stats_y + 45))

    stats_title2 = game.font_small.render("ХАРАКТЕРИСТИКИ", True, GOLD)
    game.screen.blit(stats_title2, (equip_rect.centerx - stats_title2.get_width() // 2,
                                     stats_y + 75))

    сила = game.игрок.get('сила', 0) + game.игрок.get('сила_бонус', 0)
    stats = [
        f"Сила: {сила}" + (f" (+{game.игрок['сила_бонус']})" if game.игрок.get('сила_бонус', 0) > 0 else ""),
        f"Стойкость: {game.игрок.get('стойкость', 0)}",
        f"Ловкость: {game.игрок.get('ловкость', 0)}",
        f"Интеллект: {game.игрок.get('интеллект', 0)}",
        f"Кулинария: {game.игрок.get('кулинария', 0)}",
    ]
    for i, s in enumerate(stats):
        t = game.font_small.render(s, True, WHITE)
        game.screen.blit(t, (equip_rect.x + 20, stats_y + 100 + i * 20))

    # ===== ЦЕНТР: ИНВЕНТАРЬ-СЕТКА =====
    belt_w = 85
    belt_x = panel_rect.right - belt_w - 30
    inv_x = equip_rect.right + 15
    inv_w = belt_x - inv_x - 15 # Вычисляем ширину сетки, чтобы влез пояс справа
    inv_rect = pygame.Rect(inv_x, equip_y, inv_w, equip_h)
    _draw_sub_panel(game.screen, inv_rect)
    _draw_section_title(game.screen, inv_rect, "ПРЕДМЕТЫ", game.font_medium)

    cell_size_inv = 70
    spacing_inv = 10
    cols = max(1, (inv_rect.width - 40) // (cell_size_inv + spacing_inv))
    rows_visible = max(1, (inv_rect.height - 60) // (cell_size_inv + spacing_inv))

    start_x_inv = inv_rect.x + 20
    start_y_inv = inv_rect.y + 50

    # Данные
    подсчёт = {}
    for item in game.игрок["инвентарь"]:
        подсчёт[item] = подсчёт.get(item, 0) + 1
    уникальные = sorted(подсчёт.keys())

    total_rows = (len(уникальные) + cols - 1) // cols if уникальные else 0
    max_scroll = max(0, total_rows - rows_visible)
    game.inventory_scroll = max(0, min(game.inventory_scroll, max_scroll))

    game.inventory_items = []
    icon_size_inv = 48

    # Обрезка, чтобы ячейки не вылезали за панель
    clip_before = game.screen.get_clip()
    game.screen.set_clip(inv_rect)

    for row in range(rows_visible):
        real_row = row + game.inventory_scroll
        for col in range(cols):
            x = start_x_inv + col * (cell_size_inv + spacing_inv)
            y = start_y_inv + row * (cell_size_inv + spacing_inv)
            cell_rect = pygame.Rect(x, y, cell_size_inv, cell_size_inv)

            index = real_row * cols + col
            if index < len(уникальные):
                item = уникальные[index]
                count = подсчёт[item]
                hover = cell_rect.collidepoint(mouse_pos)
                _draw_cell(game.screen, cell_rect, hover=hover, filled=True)

                if item in game.item_icons:
                    icon = pygame.transform.scale(game.item_icons[item],
                                                  (icon_size_inv, icon_size_inv))
                    game.screen.blit(icon, (x + (cell_size_inv - icon_size_inv) // 2,
                                            y + (cell_size_inv - icon_size_inv) // 2 - 4))
                else:
                    short = item[:8] + ".." if len(item) > 8 else item
                    t = game.font_tiny.render(short, True, WHITE)
                    game.screen.blit(t, (x + (cell_size_inv - t.get_width()) // 2,
                                         y + cell_size_inv // 2 - 5))

                if count > 1:
                    c = game.font_tiny.render(f"x{count}", True, GOLD)
                    game.screen.blit(c, (x + cell_size_inv - c.get_width() - 3,
                                         y + cell_size_inv - c.get_height() - 2))

                данные = предметы.предметы.get(item, {})
                if данные.get("тип") == "еда":
                    belt_btn = pygame.Rect(x + cell_size_inv - 28, y + cell_size_inv - 26, 22, 22)
                    hov = belt_btn.collidepoint(mouse_pos)
                    pygame.draw.rect(game.screen,
                                     GOLD if hov else DARK_RED, belt_btn, border_radius=4)
                    pygame.draw.rect(game.screen, GOLD, belt_btn, 1, border_radius=4)
                    bt = game.font_tiny.render("П", True, BLACK if hov else WHITE)
                    game.screen.blit(bt, (belt_btn.centerx - bt.get_width() // 2,
                                          belt_btn.centery - bt.get_height() // 2))
                    game.inventory_items.append((belt_btn, "belt", item))

                game.inventory_items.append((cell_rect, item))
            else:
                _draw_cell(game.screen, cell_rect, filled=False)

    game.screen.set_clip(clip_before) # Снимаем обрезку

    # Скроллбар для сетки
    if total_rows > rows_visible:
        track = pygame.Rect(inv_rect.right - 12, start_y_inv, 6,
                            rows_visible * (cell_size_inv + spacing_inv) - spacing_inv)
        _draw_scrollbar(game.screen, track, game.inventory_scroll, total_rows, rows_visible)

    # ===== ПРАВАЯ КОЛОНКА: ПОЯС =====
    belt_rect_panel = pygame.Rect(belt_x, equip_y, belt_w, equip_h)
    _draw_sub_panel(game.screen, belt_rect_panel)
    _draw_section_title(game.screen, belt_rect_panel, "ПОЯС", game.font_small)

    пояс = game.игрок.get("пояс", [])
    belt_slot = 60
    belt_spacing = 8
    belt_start_y = belt_rect_panel.y + 50
    belt_start_x = belt_rect_panel.x + (belt_w - belt_slot) // 2

    for i in range(5):
        y = belt_start_y + i * (belt_slot + belt_spacing)
        slot_rect = pygame.Rect(belt_start_x, y, belt_slot, belt_slot)

        if i < len(пояс) and пояс[i] is not None:
            item = пояс[i]
            hover = slot_rect.collidepoint(mouse_pos)
            _draw_cell(game.screen, slot_rect, hover=hover, filled=True)

            if item in game.item_icons:
                ic = pygame.transform.scale(game.item_icons[item], (belt_slot - 12, belt_slot - 12))
                game.screen.blit(ic, (slot_rect.x + 6, slot_rect.y + 6))
            else:
                n = game.font_tiny.render(item[:8], True, WHITE)
                game.screen.blit(n, (slot_rect.x + 5, slot_rect.centery - 5))

            # номер
            num_bg = pygame.Surface((18, 18), pygame.SRCALPHA)
            num_bg.fill((0, 0, 0, 180))
            game.screen.blit(num_bg, (slot_rect.x + 2, slot_rect.y + 2))
            num = game.font_tiny.render(str(i + 1), True, GOLD)
            game.screen.blit(num, (slot_rect.x + 5, slot_rect.y + 2))

            # кнопка снять
            rm = pygame.Rect(slot_rect.right - 20, slot_rect.bottom - 20, 16, 16)
            hov = rm.collidepoint(mouse_pos)
            pygame.draw.rect(game.screen, BLOOD_RED if hov else (100, 0, 0), rm, border_radius=3)
            pygame.draw.rect(game.screen, GOLD, rm, 1, border_radius=3)
            vt = game.font_tiny.render("x", True, WHITE)
            game.screen.blit(vt, (rm.centerx - vt.get_width() // 2,
                                  rm.centery - vt.get_height() // 2))
            game.inventory_items.append((rm, "belt_remove", i))

            if hover:
                tip = game.font_tiny.render(item, True, WHITE)
                tip_bg = pygame.Surface((tip.get_width() + 10, 18), pygame.SRCALPHA)
                tip_bg.fill((0, 0, 0, 200))
                game.screen.blit(tip_bg, (slot_rect.centerx - tip_bg.get_width() // 2,
                                          slot_rect.y - 24))
                game.screen.blit(tip, (slot_rect.centerx - tip.get_width() // 2,
                                       slot_rect.y - 22))
        else:
            _draw_cell(game.screen, slot_rect, filled=False)
            num_bg = pygame.Surface((18, 18), pygame.SRCALPHA)
            num_bg.fill((0, 0, 0, 150))
            game.screen.blit(num_bg, (slot_rect.x + 2, slot_rect.y + 2))
            num = game.font_tiny.render(str(i + 1), True, (60, 60, 70))
            game.screen.blit(num, (slot_rect.x + 5, slot_rect.y + 2))

    # ===== Кнопка НАЗАД =====
    back_rect = pygame.Rect(panel_rect.centerx - 100,
                            panel_rect.bottom - 55, 200, 40) # Чуть выше и меньше высотой
    _draw_back_button(game.screen, back_rect, game.font_medium,
                      hover=back_rect.collidepoint(mouse_pos))
    game.inventory_back = back_rect

    # ===== Тултипы =====
    hovered_item = None
    hover_pos = None

    if weapon_rect.collidepoint(mouse_pos) and game.игрок.get('оружие'):
        hovered_item = game.игрок['оружие']
        hover_pos = (weapon_rect.centerx + 20, weapon_rect.centery)
    elif armor_rect.collidepoint(mouse_pos) and game.игрок.get("броня"):
        hovered_item = game.игрок["броня"]
        hover_pos = (armor_rect.centerx + 20, armor_rect.centery)
    elif amulet_rect.collidepoint(mouse_pos) and game.игрок.get("амулет"):
        hovered_item = game.игрок["амулет"]
        hover_pos = (amulet_rect.centerx + 20, amulet_rect.centery)
    else:
        for item in game.inventory_items:
            if len(item) == 2:
                rect, name = item
                if rect.collidepoint(mouse_pos) and name not in ("belt_remove",):
                    hovered_item = name
                    hover_pos = (rect.centerx + 20, rect.centery)
                    break

    if hovered_item and hover_pos:
        draw_item_tooltip(game, hovered_item, hover_pos[0], hover_pos[1])


def handle_inventory_click(game, pos):
    """Логика кликов — без изменений."""
    if hasattr(game, 'inventory_back') and game.inventory_back.collidepoint(pos):
        if hasattr(game, 'previous_mode') and game.previous_mode == "эксплорейшн":
            game.режим = "эксплорейшн"
            game.previous_mode = None
        else:
            game.режим = "игра"
        return

    if hasattr(game, 'equip_weapon_rect') and game.equip_weapon_rect.collidepoint(pos):
        if game.игрок['оружие']:
            оружие = game.игрок['оружие']
            game.игрок["инвентарь"].append(оружие)
            game.игрок['оружие'] = None
            game.add_to_log(f"Снято {оружие}")
        return

    if hasattr(game, 'equip_armor_rect') and game.equip_armor_rect.collidepoint(pos):
        if game.игрок.get("броня"):
            броня = game.игрок["броня"]
            данные = предметы.предметы.get(броня, {})
            for stat in ("сила", "ловкость", "стойкость", "интеллект",
                         "кулинария", "алхимия", "кузнечное_дело"):
                if stat in данные:
                    game.игрок[stat] -= данные[stat]
            if "защита" in данные:
                game.игрок["защита_бонус"] = 0
            game.игрок["инвентарь"].append(броня)
            game.игрок["броня"] = None
            game.inventory.update_max_health()
            game.add_to_log(f"Снята {броня}")
        return

    if hasattr(game, 'equip_amulet_rect') and game.equip_amulet_rect.collidepoint(pos):
        if game.игрок.get("амулет"):
            амулет = game.игрок["амулет"]
            game.inventory.add_item(амулет)
            game.игрок["амулет"] = None
            game.add_to_log(f"Снят {амулет}")
            game.inventory.update_amulet_effect()
        return

    if hasattr(game, 'inventory_items'):
        for item in game.inventory_items:
            if len(item) == 3:
                rect, action, data = item
                if rect.collidepoint(pos):
                    if action == "belt":
                        if game.inventory.add_to_belt(data):
                            game.inventory.remove_item(data)
                            game.add_to_log(f"{data} помещён на пояс")
                        else:
                            game.add_to_log("Пояс полон!")
                        return
                    elif action == "belt_remove":
                        пояс = game.игрок.get("пояс", [])
                        if data < len(пояс) and пояс[data] is not None:
                            зелье = пояс[data]
                            пояс[data] = None
                            game.inventory.add_item(зелье)
                            game.add_to_log(f"{зелье} снят с пояса")
                        return
            else:
                rect, name = item
                if rect.collidepoint(pos):
                    успех, сообщение = game.inventory.use_item(name)
                    game.add_to_log(сообщение if успех else f"{сообщение}")
                    return