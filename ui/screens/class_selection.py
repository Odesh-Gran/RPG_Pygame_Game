import pygame
from config import WIDTH, HEIGHT, BLACK, GOLD, WHITE, BLOOD_RED, HEALTH_GREEN
from ui.widgets import разбить_текст_на_строки


def show_class_selection(game):
    """Меню выбора класса с красивыми карточками. Возвращает название класса или None."""
    from systems import classes as классы

    clock = pygame.time.Clock()
    классы_список = ["Воин", "Маг", "Вор"]

    # Рассчитываем координаты карточек ОДИН РАЗ до цикла
    card_w = 260
    card_h = 440
    gap = 30
    total_w = len(классы_список) * card_w + (len(классы_список) - 1) * gap
    start_x = (WIDTH - total_w) // 2
    start_y = 130

    class_rects = []
    for i in range(len(классы_список)):
        x = start_x + i * (card_w + gap)
        class_rects.append(pygame.Rect(x, start_y, card_w, card_h))

    while True:
        mouse_pos = pygame.mouse.get_pos()

        # ===== СОБЫТИЯ =====
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Проверяем клик по заранее сохранённым областям
                for i, rect in enumerate(class_rects):
                    if rect.collidepoint(event.pos):  # используем event.pos для точности
                        print(f"✅ Выбран класс: {классы_список[i]}")
                        return классы_список[i]
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None

        # ===== ОТРИСОВКА =====
        # Фон с затемнением
        game.screen.fill(BLACK)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        game.screen.blit(overlay, (0, 0))

        # Заголовок
        title = game.font_large.render("ВЫБЕРИ КЛАСС", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))

        pygame.draw.line(game.screen, (70, 60, 40),
                         (WIDTH // 2 - 200, 85),
                         (WIDTH // 2 + 200, 85), 1)

        # ===== КАРТОЧКИ =====
        for i, название in enumerate(классы_список):
            x = start_x + i * (card_w + gap)
            y = start_y
            card_rect = class_rects[i]  # уже создан
            is_hover = card_rect.collidepoint(mouse_pos)
            data = классы.классы[название]
            color = data["цвет"]

            # ... (весь остальной код отрисовки карточки оставляем без изменений)

        # ===== ОТРИСОВКА =====
        # Фон с затемнением
        game.screen.fill(BLACK)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        game.screen.blit(overlay, (0, 0))

        # Заголовок
        title = game.font_large.render("ВЫБЕРИ КЛАСС", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))

        pygame.draw.line(game.screen, (70, 60, 40),
                         (WIDTH // 2 - 200, 85),
                         (WIDTH // 2 + 200, 85), 1)

        # ===== КАРТОЧКИ =====
        # Вычисляем ширину карточки под экран
        card_w = 260
        card_h = 440
        gap = 30
        total_w = len(классы_список) * card_w + (len(классы_список) - 1) * gap
        start_x = (WIDTH - total_w) // 2
        start_y = 130

        for i, название in enumerate(классы_список):
            x = start_x + i * (card_w + gap)
            y = start_y
            card_rect = pygame.Rect(x, y, card_w, card_h)
            class_rects.append(card_rect)

            is_hover = card_rect.collidepoint(mouse_pos)
            data = классы.классы[название]
            color = data["цвет"]

            # Фон карточки (с затемнением цвета класса)
            card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
            bg_r, bg_g, bg_b = color
            for j in range(card_h):
                ratio = j / max(1, card_h - 1)
                # Смешиваем цвет класса с тёмным фоном
                r = int(bg_r * 0.3 + (bg_r * 0.6) * ratio)
                g = int(bg_g * 0.3 + (bg_g * 0.6) * ratio)
                b = int(bg_b * 0.3 + (bg_b * 0.6) * ratio)
                pygame.draw.line(card_surf, (r, g, b, 230), (0, j), (card_w, j))

            # Рамка (золотая при наведении, иначе цвет класса)
            border_color = GOLD if is_hover else (80, 70, 50)
            border_width = 3 if is_hover else 2
            pygame.draw.rect(card_surf, border_color, card_surf.get_rect(), border_width, border_radius=8)

            # Уголки
            corner = 10
            for cx, cy in [(0, 0), (card_w - corner, 0), (0, card_h - corner), (card_w - corner, card_h - corner)]:
                pygame.draw.rect(card_surf, border_color, (cx, cy, corner, corner), 2, border_radius=2)

            game.screen.blit(card_surf, (x, y))

            # ===== КОНТЕНТ КАРТОЧКИ =====
            # Название класса
            class_name = game.font_medium.render(название.upper(), True, GOLD)
            game.screen.blit(class_name, (x + card_w // 2 - class_name.get_width() // 2, y + 15))

            pygame.draw.line(game.screen, (90, 80, 60),
                             (x + 20, y + 48),
                             (x + card_w - 20, y + 48), 1)

            # Описание (с переносом строк)
            описание = data["описание"]
            desc_lines = разбить_текст_на_строки(описание, card_w - 30, game.font_small)
            desc_y = y + 60
            for line in desc_lines[:3]:
                desc = game.font_small.render(line, True, WHITE)
                game.screen.blit(desc, (x + card_w // 2 - desc.get_width() // 2, desc_y))
                desc_y += 20

            # ===== АТРИБУТЫ =====
            attr_y = y + 130
            атрибуты = data["начальные_атрибуты"]

            section_title = game.font_small.render("ХАРАКТЕРИСТИКИ", True, GOLD)
            game.screen.blit(section_title, (x + card_w // 2 - section_title.get_width() // 2, attr_y))
            attr_y += 25

            for атр, знач in атрибуты.items():
                # Название атрибута
                a_text = game.font_tiny.render(атр.capitalize() + ":", True, (200, 200, 200))
                game.screen.blit(a_text, (x + 30, attr_y))

                # Значение
                v_text = game.font_tiny.render(f"+{знач}", True, HEALTH_GREEN)
                game.screen.blit(v_text, (x + card_w - 60, attr_y))

                attr_y += 22

            # ===== ЭКИПИРОВКА =====
            eq_y = attr_y + 20

            section_title2 = game.font_small.render("СТАРТОВЫЙ НАБОР", True, GOLD)
            game.screen.blit(section_title2, (x + card_w // 2 - section_title2.get_width() // 2, eq_y))
            eq_y += 25

            # Оружие
            оружие = data["стартовое_оружие"]
            w_label = game.font_tiny.render("Оружие:", True, (150, 150, 150))
            w_value = game.font_tiny.render(оружие, True, BLOOD_RED)
            game.screen.blit(w_label, (x + 30, eq_y))
            game.screen.blit(w_value, (x + 110, eq_y))
            eq_y += 22

            # Броня
            броня = data["стартовая_броня"]
            a_label = game.font_tiny.render("Броня:", True, (150, 150, 150))
            a_value = game.font_tiny.render(броня, True, (100, 150, 255))
            game.screen.blit(a_label, (x + 30, eq_y))
            game.screen.blit(a_value, (x + 110, eq_y))

            # ===== ПОДСКАЗКА "ВЫБРАТЬ" =====
            if is_hover:
                btn_text = game.font_small.render("НАЖМИ, ЧТОБЫ ВЫБРАТЬ", True, GOLD)
                game.screen.blit(btn_text, (x + card_w // 2 - btn_text.get_width() // 2, y + card_h - 30))

        # Управление
        instr = game.font_small.render("Кликни по классу мышкой  |  ESC — назад", True, (150, 150, 150))
        game.screen.blit(instr, (WIDTH // 2 - instr.get_width() // 2, HEIGHT - 40))

        pygame.display.flip()
        clock.tick(60)