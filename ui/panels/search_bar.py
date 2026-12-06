import pygame
from config import WIDTH, HEIGHT, GOLD, WHITE, BLOOD_RED


def draw_search_bar(game):
    """Рисует шкалу прогресса обыска в стиле игры."""
    if not game.обыск_активен:
        return

    # ===== ЗАТЕМНЕНИЕ ФОНА =====
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    game.screen.blit(overlay, (0, 0))

    # ===== ПАРАМЕТРЫ =====
    bar_w = 460
    bar_h = 34
    bar_x = (WIDTH - bar_w) // 2
    bar_y = HEIGHT // 2 - bar_h // 2

    # ===== ФОН ПАНЕЛИ (с отступом под заголовок) =====
    panel_pad = 20
    panel_rect = pygame.Rect(
        bar_x - panel_pad, bar_y - 60,
        bar_w + panel_pad * 2, bar_h + 60 + panel_pad
    )

    panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
    for i in range(panel_rect.height):
        ratio = i / max(1, panel_rect.height - 1)
        r = int(20 + 10 * ratio)
        g = int(20 + 10 * ratio)
        b = int(40 + 15 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 230), (0, i), (panel_rect.width, i))
    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    corner = 10
    for cx, cy in [(0, 0), (panel_rect.width - corner, 0),
                   (0, panel_rect.height - corner), (panel_rect.width - corner, panel_rect.height - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=2)

    game.screen.blit(panel_surf, panel_rect.topleft)

    # ===== ЗАГОЛОВОК =====
    title = game.font_medium.render("ОБЫСК", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.y + 12))

    # ===== ФОН ШКАЛЫ =====
    bg_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
    pygame.draw.rect(game.screen, (25, 25, 40), bg_rect, border_radius=6)
    pygame.draw.rect(game.screen, (60, 60, 80), bg_rect, 1, border_radius=6)

    # ===== ЗАПОЛНЕНИЕ С ПЛАВНЫМ ГРАДИЕНТОМ =====
    progress = max(0.0, min(1.0, game.обыск_прогресс))
    if progress > 0:
        fill_w = int((bar_w - 4) * progress)
        if fill_w > 0:
            fill_rect = pygame.Rect(bar_x + 2, bar_y + 2, fill_w, bar_h - 4)

            # Градиент по цвету в зависимости от прогресса:
            # 0.0 — тёмно-красный, 0.5 — оранжевый, 1.0 — золотой
            for i in range(fill_w):
                ratio = i / max(1, fill_w - 1)
                r = int(180 + 75 * ratio)
                g = int(40 + 175 * ratio)
                b = int(20 + 0 * ratio)
                pygame.draw.line(game.screen, (r, g, b),
                                 (fill_rect.x + i, fill_rect.y),
                                 (fill_rect.x + i, fill_rect.bottom - 1))

            # Обрезаем углы (рисуем скругление поверх)
            pygame.draw.rect(game.screen, (25, 25, 40),
                             fill_rect, 1, border_radius=4)
            pygame.draw.rect(game.screen, GOLD, bg_rect, 2, border_radius=6)

    # ===== ТЕКСТ ПРОЦЕНТА =====
    percent = int(progress * 100)
    percent_text = game.font_small.render(f"{percent}%", True, WHITE)
    # Тень для читаемости
    shadow = game.font_small.render(f"{percent}%", True, (0, 0, 0))
    tx = bar_x + bar_w // 2 - percent_text.get_width() // 2
    ty = bar_y + bar_h // 2 - percent_text.get_height() // 2
    game.screen.blit(shadow, (tx + 1, ty + 1))
    game.screen.blit(percent_text, (tx, ty))

    # ===== ПУЛЬСИРУЮЩАЯ ЛУПА (золотая) =====
    pulse = abs(pygame.time.get_ticks() % 800 - 400) / 400  # 0..1
    icon_radius = 14 + int(4 * pulse)

    icon_cx = panel_rect.x + 30
    icon_cy = panel_rect.y + 24

    # Ручка
    pygame.draw.line(game.screen, GOLD,
                     (icon_cx + 6, icon_cy - 6),
                     (icon_cx + 16, icon_cy - 16), 3)
    # Круг
    pygame.draw.circle(game.screen, (20, 20, 30), (icon_cx, icon_cy), icon_radius - 2)
    pygame.draw.circle(game.screen, GOLD, (icon_cx, icon_cy), icon_radius - 2, 2)

    # ===== ПУЛЬСИРУЮЩАЯ РАМКА =====
    glow_alpha = int(40 + 80 * pulse)
    glow_rect = pygame.Rect(bar_x - 4, bar_y - 4, bar_w + 8, bar_h + 8)
    glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
    pygame.draw.rect(glow_surf, (255, 215, 0, glow_alpha), glow_surf.get_rect(), 3, border_radius=8)
    game.screen.blit(glow_surf, glow_rect.topleft)


def запустить_шкалу_обыска(game):
    """Запускает анимацию шкалы прогресса обыска."""
    game.обыск_активен = True
    game.обыск_прогресс = 0
    game.обыск_таймер = 0
    game.обыск_длительность = 60
    print("🔍 Шкала обыска запущена!")