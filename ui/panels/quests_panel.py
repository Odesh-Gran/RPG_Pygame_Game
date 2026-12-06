import pygame
from config import WIDTH, HEIGHT, GOLD, WHITE, GRAY, HEALTH_YELLOW, HEALTH_GREEN, BLOOD_RED, BLACK


def draw_quests(game):
    """Отображает окно квестов со скроллом."""

    # Инициализация скролла
    if not hasattr(game, 'quests_scroll'):
        game.quests_scroll = 0
    if not hasattr(game, 'quest_animation_progress'):
        game.quest_animation_progress = 0

    if game.quest_animation_progress < 1:
        game.quest_animation_progress += 0.08
        if game.quest_animation_progress > 1:
            game.quest_animation_progress = 1

    # Затемнение
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    # Параметры
    panel_w = 700
    panel_h = 600
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - panel_h) // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    # ===== ФОН ПАНЕЛИ =====
    panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    for i in range(panel_h):
        ratio = i / max(1, panel_h - 1)
        r = int(20 + 10 * ratio)
        g = int(22 + 10 * ratio)
        b = int(40 + 15 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 240), (0, i), (panel_w, i))
    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    corner = 12
    for cx, cy in [(0, 0), (panel_w - corner, 0), (0, panel_h - corner), (panel_w - corner, panel_h - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)

    game.screen.blit(panel_surf, panel_rect.topleft)

    # ===== ЗАГОЛОВОК =====
    title = game.font_large.render("КВЕСТЫ", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 15))

    # Информация
    активные = len(game.игрок.get("активные_квесты", []))
    завершенные = len(game.игрок.get("завершенные_квесты", []))
    info = game.font_small.render(f"Активных: {активные}  |  Завершено: {завершенные}", True, WHITE)
    game.screen.blit(info, (panel_rect.centerx - info.get_width() // 2, panel_y + 55))

    # Разделитель
    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 30, panel_y + 85),
                     (panel_x + panel_w - 30, panel_y + 85), 1)

    # ===== СПИСОК КВЕСТОВ =====
    list_start_y = panel_y + 100
    list_end_y = panel_y + panel_h - 70
    list_h = list_end_y - list_start_y

    # Обрезка области (чтобы квесты не наезжали на кнопку)
    clip_rect = pygame.Rect(panel_x + 20, list_start_y, panel_w - 60, list_h)
    old_clip = game.screen.get_clip()
    game.screen.set_clip(clip_rect)

    активные_квесты = game.игрок.get("активные_квесты", [])

    # Считаем высоту контента для скролла
    y = list_start_y - game.quests_scroll
    start_y = y

    if not активные_квесты:
        empty = game.font_medium.render("Нет активных квестов", True, GRAY)
        game.screen.blit(empty, (panel_rect.centerx - empty.get_width() // 2, list_start_y + 100))
    else:
        for квест_id in активные_квесты:
            квест = game.quest_system.получить_квест(квест_id)
            if not квест:
                continue

            # Карточка квеста
            card_rect = pygame.Rect(panel_x + 30, y, panel_w - 80, 90)
            # Рисуем только если в зоне видимости
            if y + 90 > list_start_y - 50 and y < list_end_y + 50:
                pygame.draw.rect(game.screen, (28, 28, 46), card_rect, border_radius=6)
                pygame.draw.rect(game.screen, (70, 60, 40), card_rect, 1, border_radius=6)

                # Название
                name_text = game.font_medium.render(квест['название'], True, GOLD)
                game.screen.blit(name_text, (card_rect.x + 15, card_rect.y + 10))

                # Описание (макс 2 строки)
                from ui.widgets import разбить_текст_на_строки
                desc_lines = разбить_текст_на_строки(квест['описание'], card_rect.width - 30, game.font_small)[:2]
                dy = card_rect.y + 38
                for line in desc_lines:
                    desc = game.font_small.render(line, True, (180, 180, 180))
                    game.screen.blit(desc, (card_rect.x + 15, dy))
                    dy += 18

                # Прогресс
                try:
                    progress_lines = game.quest_system.получить_прогресс_строку(квест_id)
                    prog_y = card_rect.bottom - 22
                    for line in progress_lines[:1]:
                        prog = game.font_tiny.render(f"• {line}", True, HEALTH_YELLOW)
                        game.screen.blit(prog, (card_rect.x + 15, prog_y))
                except Exception:
                    pass

            y += 105  # Отступ между карточками

    # Общая высота контента
    total_content_h = y - start_y + game.quests_scroll

    # Ограничение скролла
    max_scroll = max(0, total_content_h - list_h + 20)
    game.quests_scroll = max(0, min(game.quests_scroll, max_scroll))

    game.screen.set_clip(old_clip)

    # ===== СКРОЛЛБАР =====
    if total_content_h > list_h:
        track_x = panel_x + panel_w - 35
        track_y = list_start_y
        track_h = list_h

        pygame.draw.rect(game.screen, (30, 30, 45), (track_x, track_y, 8, track_h), border_radius=4)

        thumb_h = max(30, int(track_h * (list_h / total_content_h)))
        progress = game.quests_scroll / max_scroll if max_scroll > 0 else 0
        thumb_y = track_y + int((track_h - thumb_h) * progress)

        pygame.draw.rect(game.screen, GOLD, (track_x, thumb_y, 8, thumb_h), border_radius=4)

    # ===== КНОПКА НАЗАД =====
    back_rect = pygame.Rect(panel_rect.centerx - 100, panel_y + panel_h - 55, 200, 45)
    hover = back_rect.collidepoint(pygame.mouse.get_pos())

    shadow = back_rect.move(0, 2)
    pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)

    if hover:
        pygame.draw.rect(game.screen, GOLD, back_rect, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, BLACK)
    else:
        pygame.draw.rect(game.screen, BLOOD_RED, back_rect, border_radius=6)
        pygame.draw.rect(game.screen, GOLD, back_rect, 2, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, WHITE)

    game.screen.blit(back_text, (back_rect.centerx - back_text.get_width() // 2,
                                 back_rect.centery - back_text.get_height() // 2))

    game.quest_back = back_rect