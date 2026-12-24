import pygame
from config import WIDTH, HEIGHT, GOLD, BLACK, WHITE, FPS, BLOOD_RED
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


def show_exit_confirmation(game):
    """Показывает диалог подтверждения выхода из игры. Возвращает True если игрок согласился."""

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    panel_w = 460
    panel_h = 240
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - panel_h) // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    for i in range(panel_h):
        ratio = i / max(1, panel_h - 1)
        r = int(20 + 10 * ratio)
        g = int(22 + 10 * ratio)
        b = int(40 + 15 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 240), (0, i), (panel_w, i))
    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=10)

    corner = 12
    for cx, cy in [(0, 0), (panel_w - corner, 0),
                   (0, panel_h - corner), (panel_w - corner, panel_h - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)

    game.screen.blit(panel_surf, panel_rect.topleft)

    question = game.font_medium.render("Выйти из игры?", True, GOLD)
    game.screen.blit(question, (panel_rect.centerx - question.get_width() // 2, panel_y + 30))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 40, panel_y + 70),
                     (panel_x + panel_w - 40, panel_y + 70), 1)

    sub_text = game.font_small.render("Жду тебя снова...", True, (180, 180, 180))
    game.screen.blit(sub_text, (panel_rect.centerx - sub_text.get_width() // 2, panel_y + 85))

    btn_w = 140
    btn_h = 46
    gap = 30
    total_w = btn_w * 2 + gap
    btn_start_x = panel_rect.centerx - total_w // 2
    btn_y = panel_y + panel_h - 70

    yes_rect = pygame.Rect(btn_start_x, btn_y, btn_w, btn_h)
    no_rect = pygame.Rect(btn_start_x + btn_w + gap, btn_y, btn_w, btn_h)

    mouse_pos = pygame.mouse.get_pos()

    def draw_btn(rect, text, hover, primary=False):
        shadow = rect.move(0, 2)
        pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)

        if hover:
            bg = GOLD
            border = (255, 230, 140)
            txt_color = BLACK
        elif primary:
            bg = BLOOD_RED
            border = GOLD
            txt_color = WHITE
        else:
            bg = (30, 30, 50)
            border = GOLD
            txt_color = WHITE

        pygame.draw.rect(game.screen, bg, rect, border_radius=6)
        pygame.draw.rect(game.screen, border, rect, 2, border_radius=6)

        label = game.font_medium.render(text, True, txt_color)
        game.screen.blit(label, (rect.centerx - label.get_width() // 2,
                                 rect.centery - label.get_height() // 2))

    yes_hover = yes_rect.collidepoint(mouse_pos)
    no_hover = no_rect.collidepoint(mouse_pos)
    _hover_sound(game, ("exit_yes",), yes_hover)
    _hover_sound(game, ("exit_no",), no_hover)

    draw_btn(yes_rect, "ДА", yes_hover, primary=True)
    draw_btn(no_rect, "НЕТ", no_hover, primary=False)

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if yes_rect.collidepoint(event.pos):
                    play_ui_sound("click", volume=0.5)
                    return True
                elif no_rect.collidepoint(event.pos):
                    play_ui_sound("click", volume=0.5)
                    return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_RETURN or event.key == pygame.K_y:
                    play_ui_sound("click", volume=0.5)
                    return True
                elif event.key == pygame.K_n:
                    play_ui_sound("click", volume=0.5)
                    return False
        game.clock.tick(FPS)