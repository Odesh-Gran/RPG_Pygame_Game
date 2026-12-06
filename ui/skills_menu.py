import pygame
from config import *


def draw_skills_menu(game):
    """Меню навыков — красивая версия."""

    # Анимация появления
    if not hasattr(game, 'skills_animation_progress'):
        game.skills_animation_progress = 0
    if game.skills_animation_progress < 1:
        game.skills_animation_progress += 0.08
        if game.skills_animation_progress > 1:
            game.skills_animation_progress = 1

    # Очистка фона (чтобы не было "шлейфа")
    if hasattr(game, 'backgrounds') and game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    # Параметры панели
    panel_width = 900
    panel_height = 600
    start_y = -panel_height
    current_y = start_y + (panel_height * game.skills_animation_progress)
    panel_y = int(current_y)
    panel_x = WIDTH // 2 - panel_width // 2

    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)

    # Отрисовка панели с градиентом
    panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
    for i in range(panel_height):
        ratio = i / max(1, panel_height - 1)
        r = int(20 + 15 * ratio)
        g = int(22 + 10 * ratio)
        b = int(40 + 20 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 240), (0, i), (panel_width, i))
    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    # Уголки
    corner = 12
    for cx, cy in [(0, 0), (panel_width - corner, 0), (0, panel_height - corner),
                   (panel_width - corner, panel_height - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)
    game.screen.blit(panel_surf, panel_rect.topleft)

    mouse_pos = pygame.mouse.get_pos()

    # ===== ВЕРТИКАЛЬНЫЕ ВКЛАДКИ СЛЕВА =====
    tab_width = 130
    tab_height = 60
    tab_spacing = 10
    tab_start_x = panel_x - tab_width - 15
    tab_start_y = panel_y + 40

    tabs = [
        {"id": "prof", "label": "ПРОФЕССИИ", "icon": "⚒"},
        {"id": "combat", "label": "БОЕВЫЕ", "icon": "⚔"}
    ]

    game.prof_tab_rect = None
    game.combat_tab_rect = None

    for i, tab in enumerate(tabs):
        y = tab_start_y + i * (tab_height + tab_spacing)
        tab_rect = pygame.Rect(tab_start_x, y, tab_width, tab_height)

        if tab["id"] == "prof":
            game.prof_tab_rect = tab_rect
        else:
            game.combat_tab_rect = tab_rect

        is_active = (game.current_skill_tab == tab["id"])
        is_hover = tab_rect.collidepoint(mouse_pos)

        # Фон вкладки
        if is_active:
            bg_color = GOLD
            border_color = (255, 230, 140)
            text_color = BLACK
        elif is_hover:
            bg_color = (50, 45, 30)
            border_color = GOLD
            text_color = GOLD
        else:
            bg_color = (28, 28, 46)
            border_color = (90, 80, 50)
            text_color = WHITE

        pygame.draw.rect(game.screen, bg_color, tab_rect, border_radius=8)
        pygame.draw.rect(game.screen, border_color, tab_rect, 2, border_radius=8)

        # Иконка
        icon_text = game.font_medium.render(tab["icon"], True, text_color)
        game.screen.blit(icon_text, (tab_rect.x + 12, tab_rect.centery - icon_text.get_height() // 2))

        # Текст
        label_text = game.font_small.render(tab["label"], True, text_color)
        game.screen.blit(label_text, (tab_rect.x + 40, tab_rect.centery - label_text.get_height() // 2))

    # Заголовок
    title_text = "ПРОФЕССИОНАЛЬНЫЕ НАВЫКИ" if game.current_skill_tab == "prof" else "БОЕВЫЕ НАВЫКИ"
    title = game.font_large.render(title_text, True, GOLD)
    game.screen.blit(title, (panel_x + panel_width // 2 - title.get_width() // 2, panel_y + 20))

    # Декоративные линии
    line_y = panel_y + 65
    pygame.draw.line(game.screen, (70, 60, 40), (panel_x + 40, line_y), (panel_x + panel_width - 40, line_y), 1)

    # Очки
    points_prof = game.игрок.get('очки_умений', 0)
    points_combat = game.игрок.get('очки_навыков', 0)

    if points_prof > 0:
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
        prof_color = (255, 215, 0)
    else:
        prof_color = GOLD

    if points_combat > 0:
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
        combat_color = (255, 215, 0)
    else:
        combat_color = GOLD

    prof_text = game.font_small.render(f"ОЧКИ УМЕНИЙ: {points_prof}", True, prof_color)
    game.screen.blit(prof_text, (panel_x + panel_width // 2 - prof_text.get_width() // 2, panel_y + 80))

    combat_text = game.font_small.render(f"ОЧКИ НАВЫКОВ: {points_combat}", True, combat_color)
    game.screen.blit(combat_text, (panel_x + panel_width // 2 - combat_text.get_width() // 2, panel_y + 105))

    # ===== БЛОК ХАРАКТЕРИСТИК (только для проф) =====
    if game.current_skill_tab == "prof":
        stats_y = panel_y + 140
        stats_rect = pygame.Rect(panel_x + 30, stats_y, panel_width - 60, 110)
        pygame.draw.rect(game.screen, (18, 18, 32), stats_rect, border_radius=6)
        pygame.draw.rect(game.screen, (90, 80, 50), stats_rect, 1, border_radius=6)

        stats_title = game.font_small.render("ХАРАКТЕРИСТИКИ", True, GOLD)
        game.screen.blit(stats_title, (stats_rect.centerx - stats_title.get_width() // 2, stats_y + 8))

        stats_list = [
            ("СИЛА", game.игрок['сила'], f"+{game.игрок['сила'] // 2} урона"),
            ("ЛОВКОСТЬ", game.игрок['ловкость'], f"+{game.игрок['ловкость'] // 2}% крита"),
            ("СТОЙКОСТЬ", game.игрок['стойкость'], f"+{game.игрок['стойкость'] * 10} HP"),
            ("ИНТЕЛЛЕКТ", game.игрок['интеллект'], f"+{game.игрок['интеллект']} магии")
        ]

        for i, (name, value, bonus) in enumerate(stats_list):
            y = stats_y + 30 + i * 18
            name_text = game.font_tiny.render(name, True, WHITE)
            game.screen.blit(name_text, (panel_x + 45, y))
            value_text = game.font_tiny.render(str(value), True, GOLD)
            game.screen.blit(value_text, (panel_x + 130, y))

            bar_width = 120
            bar_height = 6
            bar_x = panel_x + 170
            bar_y = y + 4
            pygame.draw.rect(game.screen, (40, 40, 50), (bar_x, bar_y, bar_width, bar_height), border_radius=3)
            fill_width = int(bar_width * min(1.0, value / 20))
            if fill_width > 0:
                pygame.draw.rect(game.screen, GOLD, (bar_x, bar_y, fill_width, bar_height), border_radius=3)

            bonus_text = game.font_tiny.render(bonus, True, HEALTH_GREEN)
            game.screen.blit(bonus_text, (panel_x + 310, y))

    # ===== СОДЕРЖИМОЕ =====
    game.skill_buttons = []
    skills_y = panel_y + (280 if game.current_skill_tab == "prof" else 160)

    if game.current_skill_tab == "prof":
        skills = [
            {"name": "КУЛИНАРИЯ", "key": "кулинария", "desc": "Увеличивает лечение от еды на +{value}",
             "color": HEALTH_GREEN},
            {"name": "АЛХИМИЯ", "key": "алхимия", "desc": "Увеличивает эффект зелий на +{value}%",
             "color": HEALTH_GREEN},
            {"name": "КУЗНЕЧНОЕ ДЕЛО", "key": "кузнечное_дело", "desc": "Позволяет улучшать оружие и броню",
             "color": GOLD}
        ]

        for i, skill in enumerate(skills):
            value = game.игрок.get(skill["key"], 0)
            max_value = 10
            desc = skill["desc"].replace("{value}", str(value if "кулинария" in skill["key"] else value * 5))

            row_rect = pygame.Rect(panel_x + 40, skills_y + i * 85, panel_width - 80, 75)
            is_hover = row_rect.collidepoint(mouse_pos)

            # Фон карточки
            bg_col = (45, 40, 30) if is_hover else (22, 22, 38)
            border_col = GOLD if is_hover else (45, 45, 65)
            pygame.draw.rect(game.screen, bg_col, row_rect, border_radius=6)
            pygame.draw.rect(game.screen, border_col, row_rect, 1, border_radius=6)

            # Иконка (заглушка)
            icon_surf = game._create_skill_icon("")
            icon_surf = pygame.transform.scale(icon_surf, (48, 48))
            game.screen.blit(icon_surf, (row_rect.x + 15, row_rect.y + 14))

            # Название и описание
            name_text = game.font_medium.render(skill["name"], True, skill["color"])
            game.screen.blit(name_text, (row_rect.x + 75, row_rect.y + 10))

            desc_text = game.font_small.render(desc, True, GRAY)
            game.screen.blit(desc_text, (row_rect.x + 75, row_rect.y + 38))

            # Уровень и полоса
            lvl_text = game.font_small.render(f"Уровень {value}/{max_value}", True, WHITE)
            game.screen.blit(lvl_text, (row_rect.x + 400, row_rect.y + 15))

            bar_x = row_rect.x + 400
            bar_y = row_rect.y + 42
            bar_w = 200
            bar_h = 8
            pygame.draw.rect(game.screen, (40, 40, 50), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            fill_w = int(bar_w * (value / max_value))
            if fill_w > 0:
                pygame.draw.rect(game.screen, skill["color"], (bar_x, bar_y, fill_w, bar_h), border_radius=4)

            # Кнопка "+"
            if points_prof > 0 and value < max_value:
                plus_rect = pygame.Rect(row_rect.right - 60, row_rect.y + 20, 40, 35)
                h_plus = plus_rect.collidepoint(mouse_pos)

                bg_plus = GOLD if h_plus else DARK_RED
                txt_plus = BLACK if h_plus else WHITE

                pygame.draw.rect(game.screen, bg_plus, plus_rect, border_radius=4)
                pygame.draw.rect(game.screen, GOLD, plus_rect, 1, border_radius=4)

                plus_text = game.font_large.render("+", True, txt_plus)
                game.screen.blit(plus_text, (plus_rect.centerx - plus_text.get_width() // 2,
                                             plus_rect.centery - plus_text.get_height() // 2 - 2))
                game.skill_buttons.append((skill["key"], plus_rect))

    else:
        # ===== БОЕВЫЕ НАВЫКИ =====
        if not hasattr(game, 'skills_data') or not game.skills_data:
            no_data_text = game.font_small.render("Навыки не загружены!", True, HEALTH_RED)
            game.screen.blit(no_data_text, (panel_x + panel_width // 2 - 100, panel_y + 350))
        else:
            ветки = list(game.skills_data["ветки"].keys())[:3]
            колонка_ширина = (panel_width - 60) // 3
            колонка_x = [panel_x + 30 + idx * колонка_ширина for idx in range(3)]

            for idx, название_ветки in enumerate(ветки):
                if idx >= 3: break

                # Заголовок ветки
                branch_rect = pygame.Rect(колонка_x[idx] + 10, skills_y - 10, колонка_ширина - 20, 30)
                pygame.draw.rect(game.screen, (28, 28, 46), branch_rect, border_radius=4)
                branch_title = game.font_small.render(название_ветки.upper(), True, GOLD)
                game.screen.blit(branch_title, (branch_rect.centerx - branch_title.get_width() // 2, branch_rect.y + 8))

                навыки_ветки = game.skills_data["ветки"][название_ветки]["навыки"]
                y_offset = skills_y + 30

                for skill in навыки_ветки:
                    skill_id = skill["id"]
                    skill_name = skill["название"]
                    skill_type = skill["тип"]
                    skill_cost = skill.get("стоимость_маны", 0)
                    skill_desc = skill.get("описание", "")

                    name_color = BLOOD_RED if skill_type == "активный" else HEALTH_GREEN
                    type_text = f"АКТ {skill_cost} ман" if skill_type == "активный" else "ПАС"

                    row_rect = pygame.Rect(колонка_x[idx] + 10, y_offset, колонка_ширина - 20, 58)
                    is_hover = row_rect.collidepoint(mouse_pos)

                    bg_col = (45, 40, 30) if is_hover else (22, 22, 38)
                    border_col = GOLD if is_hover else (45, 45, 65)
                    pygame.draw.rect(game.screen, bg_col, row_rect, border_radius=6)
                    pygame.draw.rect(game.screen, border_col, row_rect, 1, border_radius=6)

                    # Иконка
                    icon_surf = game._create_skill_icon("")
                    icon_surf = pygame.transform.scale(icon_surf, (28, 28))
                    game.screen.blit(icon_surf, (row_rect.x + 10, row_rect.y + 15))

                    # Текст
                    name_text = game.font_small.render(skill_name, True, name_color)
                    game.screen.blit(name_text, (row_rect.x + 45, row_rect.y + 8))

                    type_surf = game.font_tiny.render(type_text, True, WHITE)
                    game.screen.blit(type_surf, (row_rect.x + 45, row_rect.y + 26))

                    if len(skill_desc) > 16:
                        skill_desc = skill_desc[:14] + "..."
                    desc_text = game.font_tiny.render(skill_desc, True, GRAY)
                    game.screen.blit(desc_text, (row_rect.x + 45, row_rect.y + 42))

                    # Кнопка ВЫУЧИТЬ
                    is_learned = skill_id in game.игрок.get("выученные_навыки", [])

                    if not is_learned and points_combat > 0:
                        btn_rect = pygame.Rect(row_rect.right - 65, row_rect.y + 17, 55, 24)
                        h_btn = btn_rect.collidepoint(mouse_pos)

                        bg_btn = GOLD if h_btn else DARK_RED
                        txt_btn = BLACK if h_btn else WHITE

                        pygame.draw.rect(game.screen, bg_btn, btn_rect, border_radius=4)
                        pygame.draw.rect(game.screen, GOLD, btn_rect, 1, border_radius=4)

                        btn_text = game.font_tiny.render("ВЫУЧИТЬ", True, txt_btn)
                        game.screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2,
                                                    btn_rect.centery - btn_text.get_height() // 2))
                        game.skill_buttons.append((skill_id, btn_rect))
                    elif is_learned:
                        learned_text = game.font_tiny.render("ВЫУЧЕНО", True, HEALTH_GREEN)
                        game.screen.blit(learned_text, (row_rect.right - 65, row_rect.y + 22))

                    y_offset += 64

    # ===== КНОПКА НАЗАД =====
    back_rect = pygame.Rect(panel_x + panel_width // 2 - 100, panel_y + panel_height - 60, 200, 44)
    h_back = back_rect.collidepoint(mouse_pos)

    pygame.draw.rect(game.screen, (0, 0, 0, 120), back_rect.move(0, 2), border_radius=6)
    if h_back:
        pygame.draw.rect(game.screen, GOLD, back_rect, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, BLACK)
    else:
        pygame.draw.rect(game.screen, DARK_RED, back_rect, border_radius=6)
        pygame.draw.rect(game.screen, GOLD, back_rect, 2, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, WHITE)

    game.screen.blit(back_text,
                     (back_rect.centerx - back_text.get_width() // 2, back_rect.centery - back_text.get_height() // 2))
    game.skill_back_button = back_rect