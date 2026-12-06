import pygame
from config import WIDTH, HEIGHT, GOLD, BLACK, WHITE, FPS, BLOOD_RED
from ui.save_menus import show_save_menu_for_exit


def show_exit_dialog(game):
    """Показывает диалог выхода с сохранением. Возвращает True/False."""

    # ===== ПАРАМЕТРЫ ПАНЕЛИ =====
    panel_w = 480
    panel_h = 320
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - panel_h) // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    # ===== ПАРАМЕТРЫ КНОПОК =====
    btn_w = panel_w - 80  # 40px отступ с каждой стороны
    btn_h = 48
    btn_gap = 14
    start_y = panel_y + 110

    save_rect = pygame.Rect(panel_rect.centerx - btn_w // 2, start_y, btn_w, btn_h)
    exit_rect = pygame.Rect(panel_rect.centerx - btn_w // 2, start_y + btn_h + btn_gap, btn_w, btn_h)
    cancel_rect = pygame.Rect(panel_rect.centerx - btn_w // 2, start_y + (btn_h + btn_gap) * 2, btn_w, btn_h)

    def draw_btn(rect, text, hover, danger=False):
        shadow = rect.move(0, 2)
        pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)

        if hover:
            bg = GOLD
            border = (255, 230, 140)
            txt_color = BLACK
        else:
            bg = (30, 30, 50)
            border = BLOOD_RED if danger else GOLD
            txt_color = BLOOD_RED if danger else WHITE

        pygame.draw.rect(game.screen, bg, rect, border_radius=6)
        pygame.draw.rect(game.screen, border, rect, 2, border_radius=6)

        label = game.font_medium.render(text, True, txt_color)
        game.screen.blit(label, (rect.centerx - label.get_width() // 2,
                                 rect.centery - label.get_height() // 2))

    while True:
        # ===== ОТРИСОВКА (внутри цикла) =====
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        game.screen.blit(overlay, (0, 0))

        # Фон панели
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

        # Заголовок
        question = game.font_medium.render("СОХРАНИТЬ ИГРУ?", True, GOLD)
        game.screen.blit(question, (panel_rect.centerx - question.get_width() // 2, panel_y + 25))

        pygame.draw.line(game.screen, (70, 60, 40),
                         (panel_x + 30, panel_y + 65),
                         (panel_x + panel_w - 30, panel_y + 65), 1)

        # Подпись
        sub = game.font_small.render("Перед выходом...", True, (180, 180, 180))
        game.screen.blit(sub, (panel_rect.centerx - sub.get_width() // 2, panel_y + 75))

        # Кнопки
        mouse_pos = pygame.mouse.get_pos()
        draw_btn(save_rect, "СОХРАНИТЬ", save_rect.collidepoint(mouse_pos))
        draw_btn(exit_rect, "ВЫЙТИ БЕЗ СОХРАНЕНИЯ", exit_rect.collidepoint(mouse_pos), danger=True)
        draw_btn(cancel_rect, "ОТМЕНА", cancel_rect.collidepoint(mouse_pos))

        pygame.display.flip()

        # ===== ОЖИДАНИЕ СОБЫТИЙ =====
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if save_rect.collidepoint(event.pos):
                    show_save_menu_for_exit(game)
                    return True
                elif exit_rect.collidepoint(event.pos):
                    return True
                elif cancel_rect.collidepoint(event.pos):
                    return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_RETURN or event.key == pygame.K_y:
                    show_save_menu_for_exit(game)
                    return True
                elif event.key == pygame.K_n:
                    return True

        game.clock.tick(FPS)