import pygame
from config import *
from entities import items as предметы
from systems.crafting import craft_item, начать_крафт, обновить_крафт, отменить_крафт, проверить_навык
from ui.widgets import play_ui_sound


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


def _draw_panel(surface, rect, fill_top=(20, 22, 40), fill_bottom=(12, 13, 26), border=GOLD, radius=8):
    """Панель с вертикальным градиентом, рамкой и скруглёнными углами."""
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


def _draw_button(surface, rect, text, font, hover=False, primary=True, disabled=False):
    """Кнопка с тенью и подсветкой при наведении."""
    shadow = rect.move(0, 2)
    pygame.draw.rect(surface, (0, 0, 0, 120), shadow, border_radius=6)

    if disabled:
        bg = (40, 40, 50)
        border = (90, 90, 100)
        txt_color = (150, 150, 160)
    elif hover:
        bg = GOLD
        border = (255, 230, 140)
        txt_color = BLACK
    elif primary:
        bg = DARK_RED
        border = GOLD
        txt_color = WHITE
    else:
        bg = (30, 30, 50)
        border = GOLD
        txt_color = WHITE

    pygame.draw.rect(surface, bg, rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 2, border_radius=6)

    label = font.render(text, True, txt_color)
    surface.blit(label, (rect.centerx - label.get_width() // 2,
                         rect.centery - label.get_height() // 2))


def _get_item_effect_text(название):
    """Возвращает строку с эффектами предмета из entities.items."""
    данные = предметы.предметы.get(название)
    if not данные:
        return ""

    части = []
    тип = данные.get("тип", "")
    if тип:
        части.append(f"Тип: {тип}")

    if "урон" in данные:
        части.append(f"Урон: {данные['урон']}")
    if "защита" in данные:
        части.append(f"Защита: {данные['защита']}")
    if "ловкость" in данные:
        лов = данные["ловкость"]
        части.append(f"Ловкость: {'+' if лов >= 0 else ''}{лов}")
    if "стойкость" in данные:
        части.append(f"Стойкость: {данные['стойкость']}")
    if "здоровье" in данные:
        части.append(f"Здоровье: {'+' if данные['здоровье'] >= 0 else ''}{данные['здоровье']}")
    if "сытость" in данные:
        части.append(f"Сытость: +{данные['сытость']}")
    if "жажда" in данные:
        части.append(f"Жажда: +{данные['жажда']}")
    if "мана" in данные:
        части.append(f"Мана: +{данные['мана']}")
    if "крит_шанс" in данные:
        части.append(f"Крит: {данные['крит_шанс']}%")
    if "эффект" in данные:
        части.append(f"Эффект: {данные['эффект']}")
    if "кулинария" in данные:
        части.append(f"Кулинария: +{данные['кулинария']}")
    if "цена" in данные:
        части.append(f"Цена: {данные['цена']}")

    return " | ".join(части)


def _draw_tooltip(surface, game, название, рецепт, anchor_rect):
    """Рисует всплывающую подсказку с описанием рецепта и эффектами предмета."""
    строки = []

    описание_рецепта = рецепт.get("описание", "") if isinstance(рецепт, dict) else ""
    if описание_рецепта:
        строки.append(("Рецепт:", GOLD))
        строки.append((описание_рецепта, WHITE))

    эффект = _get_item_effect_text(название)
    if эффект:
        строки.append(("", WHITE))
        строки.append(("Предмет:", GOLD))
        строки.append((эффект, WHITE))

    if isinstance(рецепт, dict):
        строки.append(("", WHITE))
        время = рецепт.get("время_крафта", 0)
        сложность = рецепт.get("сложность", 0)
        строки.append((f"Время: {время} мин | Шанс: {int(сложность * 100)}%", GRAY))

    if not строки:
        return

    padding = 10
    line_h = game.font_small.get_height() + 4
    max_w = 0
    rendered = []
    for text, color in строки:
        surf = game.font_small.render(text, True, color)
        rendered.append((surf, color))
        max_w = max(max_w, surf.get_width())

    tip_w = max_w + padding * 2
    tip_h = len(rendered) * line_h + padding * 2

    x = anchor_rect.right + 10
    y = anchor_rect.y
    if x + tip_w > surface.get_width() - 10:
        x = anchor_rect.x - tip_w - 10
    if y + tip_h > surface.get_height() - 10:
        y = surface.get_height() - tip_h - 10
    if x < 10:
        x = 10
    if y < 10:
        y = 10

    tip_rect = pygame.Rect(x, y, tip_w, tip_h)
    _draw_panel(surface, tip_rect, fill_top=(28, 28, 48), fill_bottom=(16, 16, 30), border=GOLD, radius=6)

    ty = tip_rect.y + padding
    for surf, _ in rendered:
        surface.blit(surf, (tip_rect.x + padding, ty))
        ty += line_h


def _build_categories(game):
    """Строит словарь категорий из game.craft_recipes динамически."""
    категории = {}
    for название, рецепт in game.craft_recipes.items():
        if isinstance(рецепт, dict):
            cat = рецепт.get("категория", "ПРОЧЕЕ")
        else:
            cat = "ПРОЧЕЕ"
        категории.setdefault(cat, []).append(название)
    return категории


def draw_craft(game):
    """Отрисовка окна верстака с прогрессом крафта."""
    game.craft_buttons = []
    game.craft_items = []
    game._recipe_rows = []

    categories = _build_categories(game)
    game.craft_categories = categories

    if not hasattr(game, 'craft_category') or game.craft_category not in categories:
        game.craft_category = list(categories.keys())[0] if categories else None
    if not hasattr(game, 'craft_scroll'):
        game.craft_scroll = 0

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    craft_rect = pygame.Rect(100, 40, 1080, 680)
    _draw_panel(game.screen, craft_rect)

    title = game.font_large.render("ВЕРСТАК", True, GOLD)
    game.screen.blit(title, (craft_rect.centerx - title.get_width() // 2, 60))
    pygame.draw.line(game.screen, GOLD,
                     (craft_rect.x + 40, 100), (craft_rect.right - 40, 100), 1)

    res_y = 115
    res_header = game.font_medium.render("ТВОИ РЕСУРСЫ", True, GOLD)
    game.screen.blit(res_header, (craft_rect.x + 30, res_y))

    ресурсы = {}
    for предмет in game.игрок["инвентарь"]:
        данные = предметы.предметы.get(предмет)
        if данные and данные.get("тип") == "ресурс":
            ресурсы[предмет] = ресурсы.get(предмет, 0) + 1

    res_panel_rect = pygame.Rect(craft_rect.x + 30, res_y + 32,
                                 craft_rect.width - 60, 40)
    pygame.draw.rect(game.screen, (18, 18, 32), res_panel_rect, border_radius=6)
    pygame.draw.rect(game.screen, (60, 60, 80), res_panel_rect, 1, border_radius=6)

    if ресурсы:
        x = res_panel_rect.x + 10
        y = res_panel_rect.y + 8
        max_x = res_panel_rect.right - 10
        for предмет, кол in ресурсы.items():
            badge_text = game.font_small.render(f"{предмет} x{кол}", True, WHITE)
            badge_w = badge_text.get_width() + 16
            if x + badge_w > max_x:
                more = game.font_small.render("...", True, GRAY)
                game.screen.blit(more, (x, y))
                break
            badge_rect = pygame.Rect(x, y, badge_w, 24)
            pygame.draw.rect(game.screen, (40, 40, 60), badge_rect, border_radius=12)
            pygame.draw.rect(game.screen, (80, 80, 110), badge_rect, 1, border_radius=12)
            game.screen.blit(badge_text, (x + 8, y + 4))
            x += badge_w + 8
    else:
        empty = game.font_small.render("Нет ресурсов", True, GRAY)
        game.screen.blit(empty, (res_panel_rect.x + 10, res_panel_rect.y + 10))

    cat_x = craft_rect.x + 30
    cat_y = 210
    cat_spacing = 8
    game.category_buttons = []

    if categories:
        for category in categories.keys():
            cat_text = game.font_small.render(category, True, WHITE)
            w = cat_text.get_width() + 30
            cat_rect = pygame.Rect(cat_x, cat_y, w, 34)

            active = (category == game.craft_category)
            hover = cat_rect.collidepoint(pygame.mouse.get_pos())
            _hover_sound(game, ("craft_tab", category), hover)

            if active:
                bg = GOLD
                border = (255, 230, 140)
                txt_color = BLACK
            elif hover:
                bg = (60, 50, 30)
                border = GOLD
                txt_color = WHITE
            else:
                bg = (28, 28, 46)
                border = (90, 80, 50)
                txt_color = WHITE

            pygame.draw.rect(game.screen, bg, cat_rect, border_radius=6)
            pygame.draw.rect(game.screen, border, cat_rect, 2, border_radius=6)

            label = game.font_small.render(category, True, txt_color)
            game.screen.blit(label, (cat_rect.centerx - label.get_width() // 2,
                                     cat_rect.centery - label.get_height() // 2))

            game.category_buttons.append((category, cat_rect))
            cat_x += w + cat_spacing

    headers_y = 262
    name_header = game.font_small.render("РЕЦЕПТ", True, GOLD)
    res_header = game.font_small.render("НУЖНО", True, GOLD)
    game.screen.blit(name_header, (craft_rect.x + 30, headers_y))
    game.screen.blit(res_header, (craft_rect.x + 350, headers_y))
    pygame.draw.line(game.screen, (70, 60, 40),
                     (craft_rect.x + 30, headers_y + 22),
                     (craft_rect.right - 30, headers_y + 22), 1)

    category_recipes = []
    if game.craft_category and game.craft_category in categories:
        for recipe_name in categories[game.craft_category]:
            if recipe_name in game.craft_recipes:
                category_recipes.append((recipe_name, game.craft_recipes[recipe_name]))

    y_start = 295
    item_height = 48
    visible_items = 7

    if len(category_recipes) > visible_items:
        track_x = craft_rect.right - 40
        track_y = y_start
        track_h = visible_items * item_height
        pygame.draw.rect(game.screen, (25, 25, 40),
                         (track_x, track_y, 8, track_h), border_radius=4)
        thumb_h = max(30, int(track_h * visible_items / len(category_recipes)))
        max_scroll = len(category_recipes) - visible_items
        progress = game.craft_scroll / max_scroll if max_scroll else 0
        thumb_y = track_y + int((track_h - thumb_h) * progress)
        pygame.draw.rect(game.screen, GOLD,
                         (track_x, thumb_y, 8, thumb_h), border_radius=4)

        up_rect = pygame.Rect(track_x - 11, headers_y - 2, 30, 28)
        down_rect = pygame.Rect(track_x - 11, track_y + track_h + 6, 30, 28)
        up_hover = up_rect.collidepoint(pygame.mouse.get_pos())
        down_hover = down_rect.collidepoint(pygame.mouse.get_pos())
        _hover_sound(game, ("craft_scroll_up",), up_hover)
        _hover_sound(game, ("craft_scroll_down",), down_hover)

        _draw_button(game.screen, up_rect, "▲", game.font_small,
                     hover=up_hover, primary=False)
        _draw_button(game.screen, down_rect, "▼", game.font_small,
                     hover=down_hover, primary=False)
        game.craft_buttons.append(("scroll_up", up_rect))
        game.craft_buttons.append(("scroll_down", down_rect))

    start_index = game.craft_scroll
    end_index = min(start_index + visible_items, len(category_recipes))

    y = y_start
    for i in range(start_index, end_index):
        название, рецепт = category_recipes[i]

        нужные_ресурсы = {}
        for ресурс in рецепт.get("ресурсы", []):
            нужные_ресурсы[ресурс] = нужные_ресурсы.get(ресурс, 0) + 1

        есть_все = all(ресурсы.get(r, 0) >= n for r, n in нужные_ресурсы.items())
        навык_ок, навык_сообщение = проверить_навык(game, рецепт)

        row_rect = pygame.Rect(craft_rect.x + 20, y - 4,
                               craft_rect.width - 60, item_height - 8)
        game._recipe_rows.append((название, рецепт, row_rect))
        hover = row_rect.collidepoint(pygame.mouse.get_pos())
        _hover_sound(game, ("craft_row", название), hover)

        if hover:
            pygame.draw.rect(game.screen, (45, 40, 30), row_rect, border_radius=6)
            pygame.draw.rect(game.screen, (100, 85, 50), row_rect, 1, border_radius=6)
        else:
            pygame.draw.rect(game.screen, (22, 22, 38), row_rect, border_radius=6)
            pygame.draw.rect(game.screen, (45, 45, 65), row_rect, 1, border_radius=6)

        marker_color = HEALTH_GREEN if (есть_все and навык_ок) else HEALTH_RED
        pygame.draw.circle(game.screen, marker_color, (row_rect.x + 14, row_rect.centery), 5)

        name_text = game.font_small.render(название, True, WHITE)
        game.screen.blit(name_text, (row_rect.x + 30, row_rect.y + 10))

        res_x = row_rect.x + 320
        for ресурс, нужно in нужные_ресурсы.items():
            have = ресурсы.get(ресурс, 0)
            color = HEALTH_GREEN if have >= нужно else HEALTH_RED
            text = f"{ресурс}" + (f" x{нужно}" if нужно > 1 else "")
            label = game.font_small.render(text, True, color)
            game.screen.blit(label, (res_x, row_rect.y + 10))
            res_x += label.get_width() + 12

        btn_rect = pygame.Rect(row_rect.right - 130, row_rect.y + 5, 110, 26)

        if getattr(game, 'крафт_активен', False):
            _draw_button(game.screen, btn_rect, "ЗАНЯТО", game.font_small, disabled=True)
        elif not навык_ок:
            _draw_button(game.screen, btn_rect, "НЕТ НАВЫКА", game.font_small, disabled=True)
        elif есть_все:
            btn_hover = btn_rect.collidepoint(pygame.mouse.get_pos())
            _hover_sound(game, ("craft_btn", название), btn_hover)
            _draw_button(game.screen, btn_rect, "СОЗДАТЬ", game.font_small,
                         hover=btn_hover)
            game.craft_items.append((название, рецепт, btn_rect))
        else:
            _draw_button(game.screen, btn_rect, "НЕ ХВАТАЕТ", game.font_small, disabled=True)

        y += item_height

    if not category_recipes:
        empty = game.font_medium.render("В этой категории пока нет рецептов", True, GRAY)
        game.screen.blit(empty, (craft_rect.centerx - empty.get_width() // 2,
                                 y_start + 100))

    if getattr(game, 'крафт_активен', False):
        progress_w = 500
        progress_h = 36
        progress_x = craft_rect.centerx - progress_w // 2
        progress_y = craft_rect.bottom - 130

        pygame.draw.rect(game.screen, (30, 30, 45),
                         (progress_x, progress_y, progress_w, progress_h), border_radius=6)
        pygame.draw.rect(game.screen, GOLD,
                         (progress_x, progress_y, progress_w, progress_h), 2, border_radius=6)

        fill_w = int(progress_w * getattr(game, 'крафт_прогресс', 0))
        if fill_w > 0:
            pygame.draw.rect(game.screen, HEALTH_GREEN,
                             (progress_x, progress_y, fill_w, progress_h), border_radius=6)

        процент = int(getattr(game, 'крафт_прогресс', 0) * 100)
        text = f"Крафт: {game.крафт_название} - {процент}%"
        label = game.font_small.render(text, True, WHITE)
        game.screen.blit(label, (progress_x + progress_w // 2 - label.get_width() // 2,
                                 progress_y + 9))

        cancel_rect = pygame.Rect(progress_x + progress_w + 10, progress_y, 120, progress_h)
        cancel_hover = cancel_rect.collidepoint(pygame.mouse.get_pos())
        _hover_sound(game, ("craft_cancel",), cancel_hover)
        _draw_button(game.screen, cancel_rect, "ОТМЕНА", game.font_small,
                     hover=cancel_hover)
        game.craft_buttons.append(("cancel_craft", cancel_rect))

    back_rect = pygame.Rect(craft_rect.centerx - 100, craft_rect.bottom - 70, 200, 46)
    back_hover = back_rect.collidepoint(pygame.mouse.get_pos())
    _hover_sound(game, ("craft_back",), back_hover)
    _draw_button(game.screen, back_rect, "НАЗАД", game.font_medium,
                 hover=back_hover)
    game.craft_buttons.append(("back", back_rect))

    for название, рецепт, row_rect in getattr(game, '_recipe_rows', []):
        if row_rect.collidepoint(pygame.mouse.get_pos()):
            _draw_tooltip(game.screen, game, название, рецепт, row_rect)
            break


def handle_craft_click(game, pos):
    """Обработка кликов в верстаке."""
    for action, rect in game.craft_buttons:
        if not rect.collidepoint(pos):
            continue

        play_ui_sound("click", volume=0.5)

        if action == "back":
            if getattr(game, 'крафт_активен', False):
                game.add_to_log("Сначала дождись окончания крафта или отмени его!")
                return
            game.режим = "игра"
            return
        elif action == "scroll_up":
            game.craft_scroll = max(0, game.craft_scroll - 1)
            return
        elif action == "scroll_down":
            рецепты_категории = []
            if game.craft_category and game.craft_category in getattr(game, 'craft_categories', {}):
                for recipe_name in game.craft_categories[game.craft_category]:
                    if recipe_name in game.craft_recipes:
                        рецепты_категории.append(recipe_name)
            max_scroll = max(0, len(рецепты_категории) - 7)
            game.craft_scroll = min(max_scroll, game.craft_scroll + 1)
            return
        elif action == "cancel_craft":
            отменить_крафт(game)
            return

    if hasattr(game, 'category_buttons'):
        for category, rect in game.category_buttons:
            if rect.collidepoint(pos):
                play_ui_sound("click", volume=0.5)
                if getattr(game, 'крафт_активен', False):
                    game.add_to_log("Сначала дождись окончания крафта!")
                    return
                game.craft_category = category
                game.craft_scroll = 0
                return

    for название, рецепт, btn_rect in game.craft_items:
        if btn_rect.collidepoint(pos):
            play_ui_sound("click", volume=0.5)
            начать_крафт(game, название, рецепт)
            return