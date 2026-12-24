# ui/quest_tracker.py
import pygame
from config import *
from ui.widgets import разбить_текст_на_строки, play_ui_sound


# ===== НАСТРОЙКИ =====
PANEL_W = 370
PANEL_X = WIDTH - PANEL_W - 20
PANEL_Y = 80
HEADER_H = 42
ITEM_H = 120
PAD = 12
GAP = 8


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


def _bold(font):
    """Возвращает жирную копию шрифта (кэшируется)."""
    key = id(font)
    if not hasattr(_bold, "_cache"):
        _bold._cache = {}
    if key not in _bold._cache:
        f = pygame.font.Font(font.get_font_path() if hasattr(font, "get_font_path") else None,
                             font.get_height())
        f.set_bold(True)
        _bold._cache[key] = f
    return _bold._cache[key]


def _clean(text):
    """Убирает '_' из текста для читаемого отображения."""
    if not text:
        return text
    return str(text).replace("_", " ")


def _draw_panel(surface, rect):
    """Единый фон панели: тёмный градиент + золотая рамка."""
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        r = int(15 + 15 * ratio)
        g = int(15 + 10 * ratio)
        b = int(30 + 20 * ratio)
        pygame.draw.line(panel, (r, g, b, 230), (0, i), (rect.width, i))
    pygame.draw.rect(panel, GOLD, panel.get_rect(), 2, border_radius=8)
    surface.blit(panel, rect.topleft)


def _draw_header(surface, rect, title, collapsed, font, mouse_pos, game=None, sound_key=None):
    """Заголовок панели с кнопкой сворачивания."""
    pygame.draw.rect(surface, (32, 28, 48), rect, border_radius=8)
    pygame.draw.rect(surface, GOLD, rect, 2, border_radius=8)

    text = _bold(font).render(_clean(title), True, GOLD)
    surface.blit(text, (rect.x + PAD, rect.y + (rect.height - text.get_height()) // 2))

    btn_size = 28
    btn_rect = pygame.Rect(rect.right - btn_size - 8,
                           rect.y + (rect.height - btn_size) // 2,
                           btn_size, btn_size)
    hover = btn_rect.collidepoint(mouse_pos)
    if game is not None and sound_key is not None:
        _hover_sound(game, sound_key, hover)

    pygame.draw.rect(surface, (75, 65, 100) if hover else (55, 50, 75), btn_rect, border_radius=5)
    pygame.draw.rect(surface, GOLD, btn_rect, 1, border_radius=5)

    arrow = "+" if collapsed else "-"
    arrow_surf = _bold(font).render(arrow, True, WHITE)
    surface.blit(arrow_surf, (btn_rect.centerx - arrow_surf.get_width() // 2,
                              btn_rect.centery - arrow_surf.get_height() // 2))
    return btn_rect


def _draw_quest_card(surface, x, y, w, h, title, desc, progress,
                     font_title, font_desc, font_prog,
                     show_bar=False, current=0, goal=0):
    """Карточка квеста: жирные шрифты, без затемнения текста."""
    card = pygame.Surface((w, h), pygame.SRCALPHA)
    card.fill((25, 25, 42, 210))
    pygame.draw.rect(card, (65, 60, 95), card.get_rect(), 1, border_radius=6)
    surface.blit(card, (x, y))

    bold_title = _bold(font_title)
    bold_desc = _bold(font_desc)
    bold_prog = _bold(font_prog)

    name = bold_title.render(_clean(title), True, (255, 220, 120))
    surface.blit(name, (x + 12, y + 8))

    cy = y + 36

    if desc:
        desc_clean = _clean(desc)
        lines = разбить_текст_на_строки(desc_clean, w - 24, bold_desc)
        for line in lines[:2]:
            surf = bold_desc.render(line, True, (230, 230, 245))
            surface.blit(surf, (x + 12, cy))
            cy += 22

    if progress:
        surf = bold_prog.render(_clean(progress), True, WHITE)
        surface.blit(surf, (x + 12, cy + 4))
        cy += 26

    if show_bar and goal > 0:
        bar_w = w - 24
        bar_h = 10
        bar_x = x + 12
        bar_y = min(y + h - 14, cy + 6)
        pygame.draw.rect(surface, (40, 40, 58), (bar_x, bar_y, bar_w, bar_h), border_radius=5)
        fill_w = int(bar_w * min(current, goal) / goal)
        if fill_w > 0:
            pygame.draw.rect(surface, (150, 200, 0), (bar_x, bar_y, fill_w, bar_h), border_radius=5)
        pygame.draw.rect(surface, (140, 115, 70), (bar_x, bar_y, bar_w, bar_h), 1, border_radius=5)

    return y + h


def draw_quest_tracker(game):
    """Панель сюжетных квестов."""
    if not getattr(game, "показывать_квесты", True) or game.режим == "бой":
        return

    if not hasattr(game, "quests_collapsed"):
        game.quests_collapsed = False

    mouse_pos = pygame.mouse.get_pos()

    активные = [к for к in game.игрок.get("активные_квесты", [])
                if game.quest_system.квесты.get(к, {}).get("категория") == "основной"]

    max_quests = 3
    if активные:
        content_h = min(len(активные), max_quests) * (ITEM_H + 6) + PAD
    else:
        content_h = 48

    if game.quests_collapsed:
        panel_h = HEADER_H
    else:
        panel_h = HEADER_H + content_h

    panel_rect = pygame.Rect(PANEL_X, PANEL_Y, PANEL_W, panel_h)
    _draw_panel(game.screen, panel_rect)

    header_rect = pygame.Rect(PANEL_X, PANEL_Y, PANEL_W, HEADER_H)
    game.quests_toggle_button = _draw_header(
        game.screen, header_rect, "Сюжетные", game.quests_collapsed,
        game.font_small, mouse_pos, game=game, sound_key=("quests_toggle",)
    )

    if game.quests_collapsed:
        return

    if not активные:
        surf = _bold(game.font_small).render("Нет активных сюжетных квестов", True, (230, 230, 245))
        game.screen.blit(surf, (PANEL_X + PAD, PANEL_Y + HEADER_H + 14))
        return

    y = PANEL_Y + HEADER_H + PAD
    for i, кid in enumerate(активные[:max_quests]):
        квест = game.quest_system.квесты.get(кid, {})
        название = квест.get("название", "?")
        описание = квест.get("описание", "")
        прогресс_строки = game.quest_system.получить_прогресс_строку(кid, game.игрок)
        прогресс = прогресс_строки[0] if прогресс_строки else ""

        y = _draw_quest_card(
            game.screen, PANEL_X + 8, y, PANEL_W - 16, ITEM_H,
            название, описание, прогресс,
            game.font_medium, game.font_small, game.font_medium
        )
        y += 6

    if len(активные) > max_quests:
        more = _bold(game.font_small).render(f"... и ещё {len(активные) - max_quests}", True, GRAY)
        game.screen.blit(more, (PANEL_X + PAD, y))


def draw_daily_quest_tracker(game):
    """Панель ежедневных квестов. Единый дизайн, рисуется под сюжетными."""
    if not getattr(game, "показывать_квесты", True) or game.режим == "бой":
        return
    if not hasattr(game, "quest_system"):
        return
    if not hasattr(game.quest_system, "ежедневные_квесты"):
        return

    if "ежедневные_квесты" not in game.игрок:
        game.игрок["ежедневные_квесты"] = []
        game.игрок["ежедневные_квесты_прогресс"] = {}
        game.игрок["ежедневные_квесты_дата"] = ""

    if not game.игрок["ежедневные_квесты"]:
        game.quest_system.загрузить_ежедневные_квесты(game.игрок)

    if not hasattr(game, "daily_collapsed"):
        game.daily_collapsed = False

    mouse_pos = pygame.mouse.get_pos()

    y = PANEL_Y + HEADER_H + GAP
    if not getattr(game, "quests_collapsed", False):
        активные_сюж = [к for к in game.игрок.get("активные_квесты", [])
                        if game.quest_system.квесты.get(к, {}).get("категория") == "основной"]
        if активные_сюж:
            max_q = 3
            y += min(len(активные_сюж), max_q) * (ITEM_H + 6) + PAD
        else:
            y += 48

    активные = game.игрок.get("ежедневные_квесты", [])
    незавершенные = []
    for кid in активные:
        if not game.quest_system.проверить_ежедневный_квест(кid, game.игрок):
            for квест in game.quest_system.ежедневные_квесты:
                if квест.get("id") == кid:
                    незавершенные.append(квест)
                    break

    max_quests = 2
    if незавершенные:
        content_h = min(len(незавершенные), max_quests) * (ITEM_H + 6) + PAD
    else:
        content_h = 48

    if game.daily_collapsed:
        panel_h = HEADER_H
    else:
        panel_h = HEADER_H + content_h

    panel_rect = pygame.Rect(PANEL_X, y, PANEL_W, panel_h)
    _draw_panel(game.screen, panel_rect)

    header_rect = pygame.Rect(PANEL_X, y, PANEL_W, HEADER_H)
    game.daily_toggle_button = _draw_header(
        game.screen, header_rect, "Ежедневные", game.daily_collapsed,
        game.font_small, mouse_pos, game=game, sound_key=("daily_toggle",)
    )

    if game.daily_collapsed:
        return

    if not незавершенные:
        surf = _bold(game.font_small).render("Нет ежедневных квестов", True, (230, 230, 245))
        game.screen.blit(surf, (PANEL_X + PAD, y + HEADER_H + 14))
        return

    y += HEADER_H + PAD
    for i, квест in enumerate(незавершенные[:max_quests]):
        кid = квест.get("id")
        название = квест.get("название", "?")
        описание = квест.get("описание", "")

        прогресс = game.игрок.get("ежедневные_квесты_прогресс", {}).get(кid, {})
        цель = квест.get("цели", {}).get("количество", 1)
        тип = квест.get("тип", "убить")
        текущее = прогресс.get("текущее", game.игрок.get("монета", 0) if тип == "монеты" else 0)

        if тип == "убить":
            прог_текст = f"Убито: {текущее}/{цель}"
        elif тип == "найти":
            прог_текст = f"Найдено: {текущее}/{цель}"
        elif тип == "посетить":
            прог_текст = f"Посещено: {текущее}/{цель}"
        elif тип == "крафт":
            прог_текст = f"Создано: {текущее}/{цель}"
        elif тип == "монеты":
            прог_текст = f"Монет: {текущее}/{цель}"
        else:
            прог_текст = f"Прогресс: {текущее}/{цель}"

        y = _draw_quest_card(
            game.screen, PANEL_X + 8, y, PANEL_W - 16, ITEM_H,
            название, описание, прог_текст,
            game.font_medium, game.font_small, game.font_medium,
            show_bar=True, current=текущее, goal=цель
        )
        y += 6

    if len(незавершенные) > max_quests:
        more = _bold(game.font_small).render(f"... и ещё {len(незавершенные) - max_quests}", True, GRAY)
        game.screen.blit(more, (PANEL_X + PAD, y))


def handle_quest_tracker_click(game, pos):
    """Обработка кликов по кнопкам сворачивания."""
    if hasattr(game, "quests_toggle_button") and game.quests_toggle_button \
            and game.quests_toggle_button.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        game.quests_collapsed = not getattr(game, "quests_collapsed", False)
        return True

    if hasattr(game, "daily_toggle_button") and game.daily_toggle_button \
            and game.daily_toggle_button.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        game.daily_collapsed = not getattr(game, "daily_collapsed", False)
        return True

    return False