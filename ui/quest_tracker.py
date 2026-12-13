import pygame
from config import *
from ui.widgets import разбить_текст_на_строки


def _draw_tracker_panel(surface, rect, is_daily=False):
    """Отрисовка фона панели трекера с градиентом и скруглением."""
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

    # Градиент
    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        if is_daily:
            # Зеленоватый оттенок для ежедневных
            r = int(10 + 15 * ratio)
            g = int(25 + 15 * ratio)
            b = int(10 + 10 * ratio)
            border_color = HEALTH_GREEN
        else:
            # Темно-синий для обычных
            r = int(15 + 15 * ratio)
            g = int(15 + 10 * ratio)
            b = int(30 + 20 * ratio)
            border_color = GOLD

        pygame.draw.line(panel, (r, g, b, 220), (0, i), (rect.width, i))

    pygame.draw.rect(panel, border_color, panel.get_rect(), 2, border_radius=6)
    surface.blit(panel, rect.topleft)


def draw_quest_tracker(game):
    """Отображает активные квесты на экране."""
    if not game.показывать_квесты or game.режим == "бой":
        return

    активные_квесты = game.игрок.get("активные_квесты", [])
    if not активные_квесты:
        return

    # Параметры
    panel_width = 320
    max_quests = 5
    item_height = 75
    panel_height = 40 + min(len(активные_квесты), max_quests) * item_height

    panel_x = game.квесты_позиция_x
    panel_y = game.квесты_позиция_y

    # Защита от вылета за экран
    if panel_y + panel_height > HEIGHT - 200:  # 200px оставляем под статус-бар и действия
        panel_height = HEIGHT - 200 - panel_y
        max_quests = max(1, (panel_height - 40) // item_height)

    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
    _draw_tracker_panel(game.screen, panel_rect, is_daily=False)

    # Заголовок
    title = game.font_medium.render("КВЕСТЫ", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 8))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 10, panel_y + 32),
                     (panel_x + panel_width - 10, panel_y + 32), 1)

    y = panel_y + 40

    for i in range(max_quests):
        if i >= len(активные_квесты):
            break

        квест_id = активные_квесты[i]
        квест = game.quest_system.получить_квест(квест_id)
        if not квест:
            continue

        # Название
        name = квест.get("название", "???")
        name_text = game.font_small.render(name, True, GOLD)
        game.screen.blit(name_text, (panel_x + 12, y))
        y += 18

        # Описание (макс 2 строки)
        description = квест.get("описание", "")
        if description:
            desc_lines = разбить_текст_на_строки(description, panel_width - 24, game.font_small)
            for line in desc_lines[:2]:
                desc_text = game.font_small.render(line, True, (160, 160, 160))
                game.screen.blit(desc_text, (panel_x + 14, y))
                y += 16

        # Прогресс
        прогресс_строки = game.quest_system.получить_прогресс_строку(квест_id, game.игрок)
        if прогресс_строки:
            prog_text = game.font_small.render(прогресс_строки[0][:38], True, (200, 200, 200))
            game.screen.blit(prog_text, (panel_x + 14, y))
        else:
            status_text = game.font_small.render("В процессе...", True, (150, 150, 150))
            game.screen.blit(status_text, (panel_x + 14, y))
        y += 16

        # Разделитель
        if i < min(len(активные_квесты), max_quests) - 1:
            pygame.draw.line(game.screen, (50, 50, 70),
                             (panel_x + 12, y + 2),
                             (panel_x + panel_width - 12, y + 2), 1)
            y += item_height - 50

    # Если квестов больше, чем влезает
    if len(активные_квесты) > max_quests:
        more_text = game.font_small.render(f"... и ещё {len(активные_квесты) - max_quests}", True, GRAY)
        game.screen.blit(more_text, (panel_x + 12, y))


def draw_daily_quest_tracker(game):
    """Отображает ежедневные квесты на экране."""
    if not hasattr(game, 'quest_system'):
        return
    if not hasattr(game.quest_system, 'ежедневные_квесты'):
        return

    if "ежедневные_квесты" not in game.игрок:
        game.игрок["ежедневные_квесты"] = []
        game.игрок["ежедневные_квесты_прогресс"] = {}
        game.игрок["ежедневные_квесты_дата"] = ""

    if not game.игрок["ежедневные_квесты"]:
        game.quest_system.загрузить_ежедневные_квесты(game.игрок)

    активные = game.игрок.get("ежедневные_квесты", [])
    активные_незавершенные = []

    for квест_ид in активные:
        if not game.quest_system.проверить_ежедневный_квест(квест_ид, game.игрок):
            for квест in game.quest_system.ежедневные_квесты:
                if квест.get("id") == квест_ид:
                    активные_незавершенные.append(квест)
                    break

    if not активные_незавершенные:
        return

    # Параметры
    panel_width = 280
    max_quests = 4
    item_height = 80
    panel_height = 40 + min(len(активные_незавершенные), max_quests) * item_height

    panel_x = WIDTH - panel_width - 20
    panel_y = 200

    # Защита от вылета за экран
    if panel_y + panel_height > HEIGHT - 200:
        panel_height = HEIGHT - 200 - panel_y
        max_quests = max(1, (panel_height - 40) // item_height)

    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
    _draw_tracker_panel(game.screen, panel_rect, is_daily=True)

    # Заголовок
    title = game.font_medium.render("ЕЖЕДНЕВНЫЕ", True, HEALTH_GREEN)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 8))

    pygame.draw.line(game.screen, (40, 80, 40),
                     (panel_x + 10, panel_y + 32),
                     (panel_x + panel_width - 10, panel_y + 32), 1)

    y = panel_y + 40

    for i in range(max_quests):
        if i >= len(активные_незавершенные):
            break

        квест = активные_незавершенные[i]
        квест_ид = квест.get("id")
        if not квест_ид:
            continue

        # Название
        name = квест.get("название", "???")
        name_text = game.font_small.render(name, True, HEALTH_GREEN)
        game.screen.blit(name_text, (panel_x + 12, y))
        y += 18

        # Прогресс
        прогресс = game.игрок.get("ежедневные_квесты_прогресс", {}).get(квест_ид, {})
        цель = квест.get("цели", {}).get("количество", 1)
        тип = квест.get("тип", "убить")

        # для "монеты" — актуальное число монет (fallback)
        if тип == "монеты":
            текущее = прогресс.get("текущее", game.игрок.get("монета", 0))
        else:
            текущее = прогресс.get("текущее", 0)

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

        prog_text = game.font_small.render(прог_текст, True, (200, 200, 200))
        game.screen.blit(prog_text, (panel_x + 14, y))
        y += 16

        # Полоса прогресса (скругленная)
        bar_width = panel_width - 28
        bar_height = 6
        bar_x = panel_x + 14
        bar_y = y

        pygame.draw.rect(game.screen, (30, 30, 40), (bar_x, bar_y, bar_width, bar_height), border_radius=3)

        if цель > 0:
            fill_width = int(bar_width * (min(текущее, цель) / цель))
            if fill_width > 0:
                # Градиент от желтого к зеленому
                pygame.draw.rect(game.screen, (150, 200, 0), (bar_x, bar_y, fill_width, bar_height), border_radius=3)

        pygame.draw.rect(game.screen, HEALTH_GREEN, (bar_x, bar_y, bar_width, bar_height), 1, border_radius=3)
        y += 14

        # Награда
        награда = квест.get("награда", {})
        награда_текст = []
        if награда.get("опыт"): награда_текст.append(f"+{награда['опыт']} опыта")
        if награда.get("монеты"): награда_текст.append(f"{награда['монеты']} монет")

        if награда_текст:
            reward_text = game.font_tiny.render(" ".join(награда_текст), True, GOLD)
            game.screen.blit(reward_text, (panel_x + 14, y))
            y += 16

        # Разделитель
        if i < min(len(активные_незавершенные), max_quests) - 1:
            pygame.draw.line(game.screen, (40, 60, 40),
                             (panel_x + 12, y + 2),
                             (panel_x + panel_width - 12, y + 2), 1)
            y += item_height - 60

    if len(активные_незавершенные) > max_quests:
        more_text = game.font_tiny.render(f"... и ещё {len(активные_незавершенные) - max_quests}", True, GRAY)
        game.screen.blit(more_text, (panel_x + 12, y))