import pygame
from config import WIDTH, HEIGHT, GOLD, WHITE, BLOOD_RED


def _draw_gradient_bar(surface, rect, progress):
    """Рисует заполненную часть шкалы с горизонтальным градиентом (кэш по ширине)."""
    fill_w = int((rect.width - 4) * progress)
    if fill_w <= 0:
        return

    fill_rect = pygame.Rect(rect.x + 2, rect.y + 2, fill_w, rect.height - 4)
    if fill_rect.width <= 0 or fill_rect.height <= 0:
        return

    key = (fill_w, fill_rect.height)
    if not hasattr(_draw_gradient_bar, "_cache"):
        _draw_gradient_bar._cache = {}
    cache = _draw_gradient_bar._cache

    if key not in cache:
        grad = pygame.Surface((fill_w, fill_rect.height), pygame.SRCALPHA)
        for i in range(fill_w):
            ratio = i / max(1, fill_w - 1)
            r = int(180 + 75 * ratio)
            g = int(40 + 175 * ratio)
            b = int(20 + 0 * ratio)
            pygame.draw.line(grad, (r, g, b), (i, 0), (i, fill_rect.height))
        cache[key] = grad

    surface.blit(cache[key], fill_rect.topleft)

    # Обрезаем углы: рисуем скруглённую рамку поверх
    pygame.draw.rect(surface, (25, 25, 40), fill_rect, 1, border_radius=4)


def draw_search_bar(game):
    """Рисует шкалу прогресса обыска в стиле игры."""
    if not game.обыск_активен:
        return

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    game.screen.blit(overlay, (0, 0))

    bar_w = 460
    bar_h = 34
    bar_x = (WIDTH - bar_w) // 2
    bar_y = HEIGHT // 2 - bar_h // 2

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

    title = game.font_medium.render("ОБЫСК", True, GOLD)
    game.screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.y + 12))

    bg_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
    pygame.draw.rect(game.screen, (25, 25, 40), bg_rect, border_radius=6)
    pygame.draw.rect(game.screen, (60, 60, 80), bg_rect, 1, border_radius=6)

    progress = max(0.0, min(1.0, game.обыск_прогресс))
    _draw_gradient_bar(game.screen, bg_rect, progress)

    percent = int(progress * 100)
    percent_text = game.font_small.render(f"{percent}%", True, WHITE)
    shadow = game.font_small.render(f"{percent}%", True, (0, 0, 0))
    tx = bar_x + bar_w // 2 - percent_text.get_width() // 2
    ty = bar_y + bar_h // 2 - percent_text.get_height() // 2
    game.screen.blit(shadow, (tx + 1, ty + 1))
    game.screen.blit(percent_text, (tx, ty))

    pulse = abs(pygame.time.get_ticks() % 800 - 400) / 400
    icon_radius = 14 + int(4 * pulse)

    icon_cx = panel_rect.x + 30
    icon_cy = panel_rect.y + 24

    pygame.draw.line(game.screen, GOLD,
                     (icon_cx + 6, icon_cy - 6),
                     (icon_cx + 16, icon_cy - 16), 3)
    pygame.draw.circle(game.screen, (20, 20, 30), (icon_cx, icon_cy), icon_radius - 2)
    pygame.draw.circle(game.screen, GOLD, (icon_cx, icon_cy), icon_radius - 2, 2)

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
    print("Шкала обыска запущена!")