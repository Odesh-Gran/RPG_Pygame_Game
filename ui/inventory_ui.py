import pygame
from config import *
from entities import items as предметы
from ui.widgets import draw_item_tooltip, play_ui_sound


# ===== Геометрия сетки слотов (единый источник для draw и drop) =====
INV_CELL_SIZE = 70
INV_SPACING = 10
INV_START_OFFSET_X = 20
INV_START_OFFSET_Y = 50


# ===== Вспомогательные =====

def _hover_sound(game, key, is_hover):
    """Проигрывает hover-звук при входе курсора на элемент."""
    if not hasattr(game, '_hover_rects'):
        game._hover_rects = set()
    was_hover = key in game._hover_rects
    if is_hover and not was_hover:
        play_ui_sound("hover", volume=0.35)
    if is_hover:
        game._hover_rects.add(key)
    else:
        game._hover_rects.discard(key)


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


def _draw_count_badge(surface, cell_rect, count, font_tiny):
    """Рисует цифру количества в правом нижнем углу ячейки (если count > 1)."""
    if count <= 1:
        return
    текст = str(count)
    t = font_tiny.render(текст, True, WHITE)
    pad_x = 4
    badge_w = max(18, t.get_width() + pad_x * 2)
    badge_h = 16
    bx = cell_rect.right - badge_w - 2
    by = cell_rect.bottom - badge_h - 2
    bg = pygame.Surface((badge_w, badge_h), pygame.SRCALPHA)
    bg.fill((0, 0, 0, 200))
    surface.blit(bg, (bx, by))
    pygame.draw.rect(surface, GOLD, (bx, by, badge_w, badge_h), 1, border_radius=2)
    surface.blit(t, (bx + (badge_w - t.get_width()) // 2,
                     by + (badge_h - t.get_height()) // 2))


# ===== Вычисление индекса слота по координатам =====

def get_slot_index_at(game, pos):
    """Вычисляет индекс слота по координатам, не полагаясь на inventory_items."""
    inv_rect = getattr(game, 'inventory_rect', None)
    if inv_rect is None or not inv_rect.collidepoint(pos):
        return None

    cols = getattr(game, 'inventory_cols', 5)
    start_x = inv_rect.x + INV_START_OFFSET_X
    start_y = inv_rect.y + INV_START_OFFSET_Y

    dx = pos[0] - start_x
    dy = pos[1] - start_y
    if dx < 0 or dy < 0:
        return None

    step = INV_CELL_SIZE + INV_SPACING
    col = dx // step
    row = dy // step
    if col >= cols:
        return None
    if dx % step > INV_CELL_SIZE:
        return None
    if dy % step > INV_CELL_SIZE:
        return None

    scroll = getattr(game, 'inventory_scroll', 0)
    index = (row + scroll) * cols + col
    слоты = game.игрок.get("слоты", [])
    if 0 <= index < len(слоты):
        return index
    return None


def get_belt_slot_at(game, pos):
    """Возвращает индекс слота пояса по координатам (или None)."""
    for index, rect in getattr(game, 'belt_slot_rects', []):
        if rect.collidepoint(pos):
            return index
    return None


# ===== Основная отрисовка =====

def draw_inventory(game):
    if not hasattr(game, 'inventory_animation_progress'):
        game.inventory_animation_progress = 0
    if not hasattr(game, 'inventory_scroll'):
        game.inventory_scroll = 0

    if game.inventory_animation_progress < 1:
        game.inventory_animation_progress += 0.08
        if game.inventory_animation_progress > 1:
            game.inventory_animation_progress = 1

    mouse_pos = pygame.mouse.get_pos()
    drag_active = game.inventory.drag_item is not None

    if hasattr(game, 'backgrounds') and game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    panel_w = min(1300, WIDTH - 60)
    panel_h = min(620, HEIGHT - 60)
    panel_x = (WIDTH - panel_w) // 2
    panel_y_target = (HEIGHT - panel_h) // 2

    start_y = -panel_h
    current_y = start_y + (panel_y_target - start_y) * game.inventory_animation_progress
    panel_y = int(current_y)
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel(game.screen, panel_rect)

    title = game.font_large.render("ИНВЕНТАРЬ", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.y + 15))
    pygame.draw.line(game.screen, GOLD,
                     (panel_rect.x + 40, panel_rect.y + 55),
                     (panel_rect.right - 40, panel_rect.y + 55), 1)

    # ===== ЭКИПИРОВКА =====
    equip_w = 300
    equip_x = panel_rect.x + 30
    equip_y = panel_rect.y + 75
    equip_h = panel_rect.height - 75 - 75
    equip_rect = pygame.Rect(equip_x, equip_y, equip_w, equip_h)
    _draw_sub_panel(game.screen, equip_rect)
    _draw_section_title(game.screen, equip_rect, "ЭКИПИРОВКА", game.font_medium)

    cell_size = 80
    slot_y1 = equip_rect.y + 50
    slot_y2 = slot_y1 + cell_size + 30

    weapon_rect = pygame.Rect(equip_x + 20, slot_y1, cell_size, cell_size)
    _draw_equip_slot(game.screen, game, weapon_rect, 'оружие', "ОРУЖИЕ", "урон", BLOOD_RED,
                     game.font_small, game.font_tiny)
    game.equip_weapon_rect = weapon_rect

    armor_rect = pygame.Rect(equip_x + 20 + cell_size + 30, slot_y1, cell_size, cell_size)
    _draw_equip_slot(game.screen, game, armor_rect, 'броня', "БРОНЯ", "защита", HEALTH_GREEN,
                     game.font_small, game.font_tiny)
    game.equip_armor_rect = armor_rect

    amulet_rect = pygame.Rect(equip_x + 20, slot_y2, cell_size, cell_size)
    _draw_equip_slot(game.screen, game, amulet_rect, 'амулет', "АМУЛЕТ", "защита", (120, 180, 255),
                     game.font_small, game.font_tiny)
    game.equip_amulet_rect = amulet_rect

    stats_y = slot_y2 + cell_size + 25
    stats_title = game.font_small.render("СОСТОЯНИЕ", True, GOLD)
    game.screen.blit(stats_title, (equip_rect.centerx - stats_title.get_width() // 2, stats_y))

    health = game.font_small.render(f"Здоровье: {game.игрок['здоровье']}/{game.игрок['макс_здоровье']}", True, HEALTH_GREEN)
    game.screen.blit(health, (equip_rect.x + 20, stats_y + 25))

    mana = game.font_small.render(f"Мана: {game.игрок.get('мана', 0)}/{game.игрок.get('макс_мана', 50)}", True, (120, 180, 255))
    game.screen.blit(mana, (equip_rect.x + 20, stats_y + 45))

    stats_title2 = game.font_small.render("ХАРАКТЕРИСТИКИ", True, GOLD)
    game.screen.blit(stats_title2, (equip_rect.centerx - stats_title2.get_width() // 2, stats_y + 75))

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

    # ===== СЕТКА СЛОТОВ =====
    belt_w = 85
    belt_x = panel_rect.right - belt_w - 30
    inv_x = equip_rect.right + 15
    inv_w = belt_x - inv_x - 15
    inv_rect = pygame.Rect(inv_x, equip_y, inv_w, equip_h)
    game.inventory_rect = inv_rect
    _draw_sub_panel(game.screen, inv_rect)
    _draw_section_title(game.screen, inv_rect, "ПРЕДМЕТЫ", game.font_medium)

    cols = max(1, (inv_rect.width - 40) // (INV_CELL_SIZE + INV_SPACING))
    rows_visible = max(1, (inv_rect.height - 60) // (INV_CELL_SIZE + INV_SPACING))
    game.inventory_cols = cols

    start_x_inv = inv_rect.x + INV_START_OFFSET_X
    start_y_inv = inv_rect.y + INV_START_OFFSET_Y

    слоты = game.игрок.get("слоты", [])
    total_rows = (len(слоты) + cols - 1) // cols if слоты else 0
    max_scroll = max(0, total_rows - rows_visible)
    game.inventory_scroll = max(0, min(game.inventory_scroll, max_scroll))

    game.inventory_items = []
    icon_size_inv = 48

    clip_before = game.screen.get_clip()
    game.screen.set_clip(inv_rect)

    for row in range(rows_visible):
        real_row = row + game.inventory_scroll
        for col in range(cols):
            x = start_x_inv + col * (INV_CELL_SIZE + INV_SPACING)
            y = start_y_inv + row * (INV_CELL_SIZE + INV_SPACING)
            cell_rect = pygame.Rect(x, y, INV_CELL_SIZE, INV_CELL_SIZE)

            index = real_row * cols + col
            if index < len(слоты):
                slot = слоты[index]
                hover = cell_rect.collidepoint(mouse_pos)
                _hover_sound(game, ("inv_cell", index), hover)
                _draw_cell(game.screen, cell_rect, hover=hover, filled=(slot is not None))

                if slot is not None:
                    item, count = slot
                    if item in game.item_icons:
                        icon = pygame.transform.scale(game.item_icons[item],
                                                      (icon_size_inv, icon_size_inv))
                        game.screen.blit(icon, (x + (INV_CELL_SIZE - icon_size_inv) // 2,
                                                y + (INV_CELL_SIZE - icon_size_inv) // 2 - 4))
                    else:
                        short = item[:8] + ".." if len(item) > 8 else item
                        t = game.font_tiny.render(short, True, WHITE)
                        game.screen.blit(t, (x + (INV_CELL_SIZE - t.get_width()) // 2,
                                             y + INV_CELL_SIZE // 2 - 5))

                    _draw_count_badge(game.screen, cell_rect, count, game.font_tiny)

                    game.inventory_items.append((cell_rect, item, index))
            else:
                _draw_cell(game.screen, cell_rect, filled=False)

    game.screen.set_clip(clip_before)

    if total_rows > rows_visible:
        track = pygame.Rect(inv_rect.right - 12, start_y_inv, 6,
                            rows_visible * (INV_CELL_SIZE + INV_SPACING) - INV_SPACING)
        _draw_scrollbar(game.screen, track, game.inventory_scroll, total_rows, rows_visible)

    # ===== ПОЯС =====
    belt_rect_panel = pygame.Rect(belt_x, equip_y, belt_w, equip_h)
    _draw_sub_panel(game.screen, belt_rect_panel)
    _draw_section_title(game.screen, belt_rect_panel, "ПОЯС", game.font_small)

    пояс = game.игрок.get("пояс", [])
    belt_slot = 60
    belt_spacing = 8
    belt_start_y = belt_rect_panel.y + 50
    belt_start_x = belt_rect_panel.x + (belt_w - belt_slot) // 2

    game.belt_slot_rects = []

    for i in range(5):
        y = belt_start_y + i * (belt_slot + belt_spacing)
        slot_rect = pygame.Rect(belt_start_x, y, belt_slot, belt_slot)
        game.belt_slot_rects.append((i, slot_rect))
        belt_hover = slot_rect.collidepoint(mouse_pos)
        _hover_sound(game, ("belt_slot", i), belt_hover)

        if i < len(пояс) and пояс[i] is not None:
            item = пояс[i]
            hover = belt_hover
            _draw_cell(game.screen, slot_rect, hover=hover, filled=True)

            if item in game.item_icons:
                ic = pygame.transform.scale(game.item_icons[item],
                                            (belt_slot - 12, belt_slot - 12))
                game.screen.blit(ic, (slot_rect.x + 6, slot_rect.y + 6))
            else:
                n = game.font_tiny.render(item[:8], True, WHITE)
                game.screen.blit(n, (slot_rect.x + 5, slot_rect.centery - 5))

            num_bg = pygame.Surface((18, 18), pygame.SRCALPHA)
            num_bg.fill((0, 0, 0, 180))
            game.screen.blit(num_bg, (slot_rect.x + 2, slot_rect.y + 2))
            num = game.font_tiny.render(str(i + 1), True, GOLD)
            game.screen.blit(num, (slot_rect.x + 5, slot_rect.y + 2))

            if not drag_active:
                rm = pygame.Rect(slot_rect.right - 20, slot_rect.bottom - 20, 16, 16)
                hov = rm.collidepoint(mouse_pos)
                _hover_sound(game, ("belt_remove", i), hov)
                pygame.draw.rect(game.screen, BLOOD_RED if hov else (100, 0, 0),
                                 rm, border_radius=3)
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

    # ===== КНОПКА НАЗАД =====
    back_rect = pygame.Rect(panel_rect.centerx - 100, panel_rect.bottom - 55, 200, 40)
    back_hover = back_rect.collidepoint(mouse_pos)
    _hover_sound(game, ("inv_back",), back_hover)
    _draw_back_button(game.screen, back_rect, game.font_medium, hover=back_hover)
    game.inventory_back = back_rect

    # ===== ТУЛТИПЫ =====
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
        for entry in game.inventory_items:
            if len(entry) == 3:
                rect, name, _ = entry
                if name == "belt_remove":
                    continue
                if rect.collidepoint(mouse_pos):
                    hovered_item = name
                    hover_pos = (rect.centerx + 20, rect.centery)
                    break

    if hovered_item and hover_pos:
        draw_item_tooltip(game, hovered_item, hover_pos[0], hover_pos[1])

    # ===== ПРИЗРАК ПРИ ПЕРЕТАСКИВАНИИ =====
    if game.inventory.drag_item:
        mx, my = pygame.mouse.get_pos()
        item = game.inventory.drag_item
        if item in game.item_icons:
            icon = pygame.transform.scale(game.item_icons[item], (64, 64))
            rect = icon.get_rect(center=(mx, my))
            game.screen.blit(icon, rect)
            pygame.draw.rect(game.screen, GOLD, rect, 2)
        else:
            t = game.font_small.render(item[:10], True, WHITE)
            game.screen.blit(t, (mx - t.get_width() // 2, my - 10))


def handle_inventory_click(game, pos):
    """Логика кликов в инвентаре."""

    # ===== КНОПКА "НАЗАД" =====
    if hasattr(game, 'inventory_back') and game.inventory_back.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        if getattr(game, 'previous_mode', None) == "эксплорейшн":
            game.режим = "эксплорейшн"
            game.previous_mode = None
        else:
            game.режим = "игра"
        return

    # ===== СНЯТИЕ С ЭКИПИРОВКИ =====
    if hasattr(game, 'equip_weapon_rect') and game.equip_weapon_rect.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        if game.игрок.get('оружие'):
            оружие = game.игрок['оружие']
            if game.inventory.add_item(оружие, 1):
                game.игрок['оружие'] = None
                game.add_to_log(f"Снято {оружие}")
            else:
                game.add_to_log("Нет места в инвентаре!")
        return

    if hasattr(game, 'equip_armor_rect') and game.equip_armor_rect.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        if game.игрок.get("броня"):
            броня = game.игрок["броня"]
            if not game.inventory.add_item(броня, 1):
                game.add_to_log("Нет места в инвентаре!")
                return
            данные = предметы.предметы.get(броня, {})
            for stat in ("сила", "ловкость", "стойкость", "интеллект",
                         "кулинария", "алхимия", "кузнечное_дело"):
                if stat in данные:
                    game.игрок[stat] -= данные[stat]
            game.игрок["броня"] = None
            game.inventory.update_max_health()
            if hasattr(game, "_пересчитать_пассивные_бонусы"):
                game._пересчитать_пассивные_бонусы()
            game.add_to_log(f"Снята {броня}")
        return

    if hasattr(game, 'equip_amulet_rect') and game.equip_amulet_rect.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        if game.игрок.get("амулет"):
            амулет = game.игрок["амулет"]
            if game.inventory.add_item(амулет, 1):
                game.игрок["амулет"] = None
                game.inventory.update_amulet_effect()
                game.add_to_log(f"Снят {амулет}")
            else:
                game.add_to_log("Нет места в инвентаре!")
        return

    # ===== КНОПКА "belt_remove" НА ПОЯСЕ =====
    if hasattr(game, 'inventory_items'):
        for entry in game.inventory_items:
            if len(entry) != 3:
                continue
            rect, action, data = entry
            if not rect.collidepoint(pos):
                continue

            if action == "belt_remove":
                play_ui_sound("click", volume=0.5)
                item_name = game.inventory.remove_from_belt(data)
                if item_name is not None:
                    if game.inventory.add_item(item_name, 1):
                        game.add_to_log(f"{item_name} снят с пояса")
                    else:
                        game.inventory.add_to_belt(item_name)
                        game.add_to_log("Нет места в инвентаре!")
                return

    # ===== СТАРТ DRAG =====
    index = get_slot_index_at(game, pos)
    if index is not None:
        слоты = game.игрок.get("слоты", [])
        if 0 <= index < len(слоты) and слоты[index] is not None:
            play_ui_sound("click", volume=0.5)
            item_name, count = слоты[index]
            game.inventory.drag_item = item_name
            game.inventory.drag_from_index = index
        return


def handle_inventory_right_click(game, pos):
    """Правый клик по предмету в слоте — использовать/надеть."""
    index = get_slot_index_at(game, pos)
    if index is None:
        return
    слоты = game.игрок.get("слоты", [])
    if not (0 <= index < len(слоты)) or слоты[index] is None:
        return
    item_name, count = слоты[index]
    успех, сообщение = game.inventory.use_item(item_name)
    game.add_to_log(сообщение)