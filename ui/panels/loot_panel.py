import pygame
from config import WIDTH, HEIGHT, DARK_BLUE, GOLD, DARK_RED, BLACK, WHITE, HEALTH_GREEN, BLOOD_RED


def draw_loot_panel(game):
    """Рисует выезжающую панель лута в виде сетки."""
    if not game.loot_panel_active:
        return

    # ===== ПАРАМЕТРЫ =====
    panel_width = 360
    # Высота зависит от количества предметов (рассчитываем ниже)

    # Сначала считаем, сколько строк нужно
    total_items = len(game.loot_items)
    if game.loot_rare_item:
        total_items += 1  # Редкий дроп тоже в сетке

    cols = 4
    cell_size = 64
    spacing = 8
    padding = 20
    header_h = 100  # Заголовок + опыт
    footer_h = 60  # Кнопка ЗАБРАТЬ

    rows = max(1, (total_items + cols - 1) // cols)
    grid_h = rows * (cell_size + spacing)

    panel_height = header_h + grid_h + footer_h
    panel_y = HEIGHT // 2 - panel_height // 2

    # ===== АНИМАЦИЯ ВЫЕЗДА =====
    if game.loot_animation_progress < 1:
        game.loot_animation_progress += 0.05
        if game.loot_animation_progress > 1:
            game.loot_animation_progress = 1

    current_x = -panel_width + (panel_width * game.loot_animation_progress)
    panel_x = int(current_x)

    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)

    # ===== ФОН =====
    panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)

    # Градиент
    for i in range(panel_height):
        ratio = i / max(1, panel_height - 1)
        r = int(20 + 10 * ratio)
        g = int(22 + 10 * ratio)
        b = int(40 + 15 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 235), (0, i), (panel_width, i))

    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    # Декоративные уголки
    corner = 12
    for cx, cy in [(0, 0), (panel_width - corner, 0),
                   (0, panel_height - corner), (panel_width - corner, panel_height - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)

    game.screen.blit(panel_surf, (panel_x, panel_y))

    # ===== ЗАГОЛОВОК =====
    title = game.font_medium.render("ПОБЕДА!", True, GOLD)
    game.screen.blit(title, (panel_x + panel_width // 2 - title.get_width() // 2, panel_y + 10))

    pygame.draw.line(game.screen, (70, 60, 40),
                     (panel_x + 15, panel_y + 36),
                     (panel_x + panel_width - 15, panel_y + 36), 1)

    # Опыт
    exp_text = game.font_small.render(f"Опыт: +{game.loot_exp}", True, HEALTH_GREEN)
    game.screen.blit(exp_text, (panel_x + panel_width // 2 - exp_text.get_width() // 2, panel_y + 45))

    # Заголовок "ПОЛУЧЕНО"
    items_title = game.font_small.render("ПОЛУЧЕНО:", True, GOLD)
    game.screen.blit(items_title, (panel_x + 20, panel_y + 72))

    # ===== СЕТКА ПРЕДМЕТОВ =====
    grid_start_x = panel_x + padding
    grid_start_y = panel_y + header_h

    mouse_pos = pygame.mouse.get_pos()

    # Собираем все предметы в один список (обычные + редкий)
    all_items = []
    for item in game.loot_items:
        all_items.append((item, False))
    if game.loot_rare_item:
        all_items.append((game.loot_rare_item, True))

    for i, (item, is_rare) in enumerate(all_items):
        row = i // cols
        col = i % cols

        cell_x = grid_start_x + col * (cell_size + spacing)
        cell_y = grid_start_y + row * (cell_size + spacing)
        cell_rect = pygame.Rect(cell_x, cell_y, cell_size, cell_size)

        hover = cell_rect.collidepoint(mouse_pos)

        # Цвет ячейки
        if is_rare:
            bg_color = (60, 20, 30) if not hover else (90, 30, 40)
            border_color = BLOOD_RED
        else:
            bg_color = (30, 35, 55) if not hover else (50, 55, 80)
            border_color = GOLD

        pygame.draw.rect(game.screen, bg_color, cell_rect, border_radius=6)
        pygame.draw.rect(game.screen, border_color, cell_rect, 2, border_radius=6)

        # Иконка или текст
        if item in game.item_icons:
            icon = pygame.transform.scale(game.item_icons[item], (cell_size - 16, cell_size - 16))
            game.screen.blit(icon, (cell_x + 8, cell_y + 8))
        else:
            short = item[:8] + ".." if len(item) > 8 else item
            t = game.font_tiny.render(short, True, WHITE)
            game.screen.blit(t, (cell_x + cell_size // 2 - t.get_width() // 2,
                                 cell_y + cell_size // 2 - t.get_height() // 2))

        # Если редкий - звёздочка
        if is_rare:
            star = game.font_small.render("★", True, GOLD)
            game.screen.blit(star, (cell_x + 4, cell_y + 2))

        # Тултип при наведении
        if hover:
            tip = game.font_small.render(item, True, WHITE)
            tip_bg = pygame.Surface((tip.get_width() + 16, 26), pygame.SRCALPHA)
            tip_bg.fill((10, 10, 20, 240))
            pygame.draw.rect(tip_bg, GOLD, tip_bg.get_rect(), 1, border_radius=4)
            tx = cell_x + cell_size // 2 - tip.get_width() // 2
            ty = cell_y - 32
            game.screen.blit(tip_bg, (tx - 8, ty - 2))
            game.screen.blit(tip, (tx, ty))

    # ===== КНОПКА "ЗАБРАТЬ" =====
    button_rect = pygame.Rect(panel_x + panel_width // 2 - 80,
                              panel_y + panel_height - footer_h + 12,
                              160, 36)

    hover = button_rect.collidepoint(mouse_pos)
    shadow = button_rect.move(0, 2)
    pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)

    if hover:
        pygame.draw.rect(game.screen, GOLD, button_rect, border_radius=6)
        button_text = game.font_medium.render("ЗАБРАТЬ", True, BLACK)
    else:
        pygame.draw.rect(game.screen, DARK_RED, button_rect, border_radius=6)
        pygame.draw.rect(game.screen, GOLD, button_rect, 2, border_radius=6)
        button_text = game.font_medium.render("ЗАБРАТЬ", True, WHITE)

    game.screen.blit(button_text, (button_rect.centerx - button_text.get_width() // 2,
                                   button_rect.centery - button_text.get_height() // 2))

    game.loot_button = button_rect