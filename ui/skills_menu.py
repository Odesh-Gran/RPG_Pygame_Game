import pygame
from config import *
from ui.widgets import play_ui_sound


# ===== ВСПОМОГАТЕЛЬНЫЕ =====

def _draw_shadow_rect(surface, rect, color=(0, 0, 0, 120), offset=2, radius=6):
    """Тень под кнопкой/карточкой."""
    shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(shadow, color, shadow.get_rect(), border_radius=radius)
    surface.blit(shadow, (rect.x, rect.y + offset))


def _draw_icon_circle(surface, cx, cy, radius, color, border=GOLD, border_w=2):
    """Кружок с иконкой (заглушка)."""
    pygame.draw.circle(surface, (30, 30, 50), (cx, cy), radius)
    pygame.draw.circle(surface, border, (cx, cy), radius, border_w)
    pygame.draw.circle(surface, color, (cx, cy), radius - 6)


def _draw_lock_icon(surface, cx, cy, size=14, color=(150, 150, 150)):
    """Замок (без эмодзи) — прямоугольник + дужка."""
    body = pygame.Rect(cx - size // 2, cy - size // 4, size, int(size * 0.75))
    pygame.draw.rect(surface, color, body, border_radius=2)
    arc_rect = pygame.Rect(cx - size // 3, cy - size // 2, int(size * 0.66), int(size * 0.6))
    pygame.draw.arc(surface, color, arc_rect, 0, 3.14, 2)


def _draw_tooltip(surface, text, x, y, font, color=WHITE, bg=(10, 10, 20, 240), border=GOLD):
    """Тултип с фоном и рамкой."""
    tip = font.render(text, True, color)
    tip_bg = pygame.Surface((tip.get_width() + 14, 24), pygame.SRCALPHA)
    tip_bg.fill(bg)
    pygame.draw.rect(tip_bg, border, tip_bg.get_rect(), 1, border_radius=4)
    surface.blit(tip_bg, (x - 7, y - 2))
    surface.blit(tip, (x, y + 2))


def _hover_sound(game, key, is_hover):
    """Проигрывает hover-звук при входе курсора на элемент с данным ключом."""
    if not hasattr(game, '_hover_rects'):
        game._hover_rects = set()
    was_hover = key in game._hover_rects
    if is_hover and not was_hover:
        play_ui_sound("hover", volume=0.35)
    if is_hover:
        game._hover_rects.add(key)
    else:
        game._hover_rects.discard(key)


# ===== ОСНОВНАЯ ОТРИСОВКА =====

def draw_skills_menu(game):
    """Меню навыков — красивая версия."""

    if not hasattr(game, 'skills_animation_progress'):
        game.skills_animation_progress = 0
    if game.skills_animation_progress < 1:
        game.skills_animation_progress += 0.08
        if game.skills_animation_progress > 1:
            game.skills_animation_progress = 1

    if hasattr(game, 'backgrounds') and game.текущая_локация in game.backgrounds:
        game.screen.blit(game.backgrounds[game.текущая_локация], (0, 0))
    else:
        game.screen.fill(BLACK)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    game.screen.blit(overlay, (0, 0))

    panel_width = 900
    panel_height = 600
    start_y = -panel_height
    current_y = start_y + (panel_height * game.skills_animation_progress)
    panel_y = int(current_y)
    panel_x = WIDTH // 2 - panel_width // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)

    panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
    for i in range(panel_height):
        ratio = i / max(1, panel_height - 1)
        r = int(20 + 15 * ratio)
        g = int(22 + 10 * ratio)
        b = int(40 + 20 * ratio)
        pygame.draw.line(panel_surf, (r, g, b, 240), (0, i), (panel_width, i))
    pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=8)

    corner = 12
    for cx, cy in [(0, 0), (panel_width - corner, 0), (0, panel_height - corner),
                   (panel_width - corner, panel_height - corner)]:
        pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)
    game.screen.blit(panel_surf, panel_rect.topleft)

    mouse_pos = pygame.mouse.get_pos()

    # ===== ВКЛАДКИ СЛЕВА =====
    tab_width = 130
    tab_height = 60
    tab_spacing = 10
    tab_start_x = panel_x - tab_width - 5
    tab_start_y = panel_y + 30

    tabs = [
        {"id": "prof", "label": "ПРОФЕССИИ"},
        {"id": "combat", "label": "БОЕВЫЕ"}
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
        _hover_sound(game, ("tab", tab["id"]), is_hover)

        _draw_shadow_rect(game.screen, tab_rect, offset=3)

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

        label_text = game.font_small.render(tab["label"], True, text_color)
        game.screen.blit(label_text, (tab_rect.x + 12, tab_rect.centery - label_text.get_height() // 2))

    title_text = "ПРОФЕССИОНАЛЬНЫЕ НАВЫКИ" if game.current_skill_tab == "prof" else "БОЕВЫЕ НАВЫКИ"
    title = game.font_large.render(title_text, True, GOLD)
    game.screen.blit(title, (panel_x + panel_width // 2 - title.get_width() // 2, panel_y + 20))

    line_y = panel_y + 65
    pygame.draw.line(game.screen, (70, 60, 40), (panel_x + 40, line_y), (panel_x + panel_width - 40, line_y), 1)

    # ===== ОЧКИ =====
    points_prof = game.игрок.get('очки_умений', 0)
    points_combat = game.игрок.get('очки_навыков', 0)

    if points_prof > 0:
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
        prof_color = (int(255 - 40 * pulse), int(215 - 40 * pulse), 0)
    else:
        prof_color = GOLD

    if points_combat > 0:
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
        combat_color = (int(255 - 40 * pulse), int(215 - 40 * pulse), 0)
    else:
        combat_color = GOLD

    prof_text = game.font_small.render(f"ОЧКИ УМЕНИЙ: {points_prof}", True, prof_color)
    game.screen.blit(prof_text, (panel_x + panel_width // 2 - prof_text.get_width() // 2, panel_y + 80))

    combat_text = game.font_small.render(f"ОЧКИ НАВЫКОВ: {points_combat}", True, combat_color)
    game.screen.blit(combat_text, (panel_x + panel_width // 2 - combat_text.get_width() // 2, panel_y + 105))

    # ===== ХАРАКТЕРИСТИКИ (только проф) =====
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

    # ----- ПРОФЕССИИ -----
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
            _hover_sound(game, ("prof_row", skill["key"]), is_hover)

            _draw_shadow_rect(game.screen, row_rect, offset=2)

            bg_col = (45, 40, 30) if is_hover else (22, 22, 38)
            border_col = GOLD if is_hover else (45, 45, 65)
            pygame.draw.rect(game.screen, bg_col, row_rect, border_radius=6)
            pygame.draw.rect(game.screen, border_col, row_rect, 1, border_radius=6)

            pygame.draw.rect(game.screen, skill["color"],
                             (row_rect.x, row_rect.y + 4, 4, row_rect.height - 8), border_radius=2)

            _draw_icon_circle(game.screen, row_rect.x + 40, row_rect.y + 37, 22,
                              skill["color"], border=GOLD)

            name_text = game.font_medium.render(skill["name"], True, skill["color"])
            game.screen.blit(name_text, (row_rect.x + 75, row_rect.y + 10))

            desc_text = game.font_small.render(desc, True, GRAY)
            game.screen.blit(desc_text, (row_rect.x + 75, row_rect.y + 38))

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

            if points_prof > 0 and value < max_value:
                plus_rect = pygame.Rect(row_rect.right - 60, row_rect.y + 20, 40, 35)
                h_plus = plus_rect.collidepoint(mouse_pos)
                _hover_sound(game, ("prof_plus", skill["key"]), h_plus)

                _draw_shadow_rect(game.screen, plus_rect, offset=2)

                bg_plus = GOLD if h_plus else DARK_RED
                txt_plus = BLACK if h_plus else WHITE

                pygame.draw.rect(game.screen, bg_plus, plus_rect, border_radius=4)
                pygame.draw.rect(game.screen, GOLD, plus_rect, 1, border_radius=4)

                plus_text = game.font_large.render("+", True, txt_plus)
                game.screen.blit(plus_text, (plus_rect.centerx - plus_text.get_width() // 2,
                                             plus_rect.centery - plus_text.get_height() // 2 - 2))
                game.skill_buttons.append((skill["key"], plus_rect))

    # ----- БОЕВЫЕ -----
    else:
        if not hasattr(game, 'skills_data') or not game.skills_data:
            no_data_text = game.font_small.render("Навыки не загружены!", True, HEALTH_RED)
            game.screen.blit(no_data_text, (panel_x + panel_width // 2 - 100, panel_y + 350))
        else:
            ветки = list(game.skills_data["ветки"].keys())[:3]
            колонка_ширина = (panel_width - 60) // 3
            колонка_x = [panel_x + 30 + idx * колонка_ширина for idx in range(3)]
            выученные = game.игрок.get("выученные_навыки", [])

            for idx, название_ветки in enumerate(ветки):
                if idx >= 3:
                    break

                branch_rect = pygame.Rect(колонка_x[idx] + 10, skills_y - 10, колонка_ширина - 20, 30)
                pygame.draw.rect(game.screen, (28, 28, 46), branch_rect, border_radius=4)
                pygame.draw.rect(game.screen, (90, 80, 50), branch_rect, 1, border_radius=4)
                branch_title = game.font_small.render(название_ветки.upper(), True, GOLD)
                game.screen.blit(branch_title, (branch_rect.centerx - branch_title.get_width() // 2,
                                                branch_rect.y + 8))

                навыки_ветки = game.skills_data["ветки"][название_ветки]["навыки"]
                y_offset = skills_y + 30

                for skill in навыки_ветки:
                    skill_id = skill["id"]
                    skill_name = skill["название"]
                    skill_type = skill["тип"]
                    skill_cost = skill.get("стоимость_маны", 0)
                    skill_desc = skill.get("описание", "")
                    зависимости = skill.get("зависимости", [])
                    кд = skill.get("кд", 0)

                    недостающие = [dep for dep in зависимости if dep not in выученные]
                    заблокирован = len(недостающие) > 0
                    is_learned = skill_id in выученные

                    if заблокирован:
                        name_color = (100, 100, 100)
                    elif is_learned:
                        name_color = HEALTH_GREEN
                    elif skill_type == "активный":
                        name_color = BLOOD_RED
                    else:
                        name_color = HEALTH_GREEN

                    type_text = f"АКТ {skill_cost} ман" if skill_type == "активный" else "ПАС"
                    if кд > 0:
                        type_text += f" | КД {кд}"

                    row_rect = pygame.Rect(колонка_x[idx] + 10, y_offset, колонка_ширина - 20, 58)
                    is_hover = row_rect.collidepoint(mouse_pos)
                    _hover_sound(game, ("combat_row", skill_id), is_hover)

                    _draw_shadow_rect(game.screen, row_rect, offset=2)

                    if заблокирован:
                        bg_col = (18, 18, 28)
                        border_col = (50, 50, 60)
                    else:
                        bg_col = (45, 40, 30) if is_hover else (22, 22, 38)
                        border_col = GOLD if is_hover else (45, 45, 65)

                    pygame.draw.rect(game.screen, bg_col, row_rect, border_radius=6)
                    pygame.draw.rect(game.screen, border_col, row_rect, 1, border_radius=6)

                    if not заблокирован:
                        strip_color = BLOOD_RED if skill_type == "активный" else HEALTH_GREEN
                        pygame.draw.rect(game.screen, strip_color,
                                         (row_rect.x, row_rect.y + 4, 3, row_rect.height - 8), border_radius=2)

                    icon_color = BLOOD_RED if skill_type == "активный" else HEALTH_GREEN
                    _draw_icon_circle(game.screen, row_rect.x + 30, row_rect.y + 29, 14,
                                      icon_color if not заблокирован else (80, 80, 80),
                                      border=GOLD if not заблокирован else (80, 80, 80), border_w=1)

                    name_text = game.font_small.render(skill_name, True, name_color)
                    game.screen.blit(name_text, (row_rect.x + 50, row_rect.y + 8))

                    type_surf = game.font_tiny.render(type_text, True, (120, 120, 120) if заблокирован else WHITE)
                    game.screen.blit(type_surf, (row_rect.x + 50, row_rect.y + 26))

                    desc_short = skill_desc[:18] + "..." if len(skill_desc) > 18 else skill_desc
                    desc_text = game.font_tiny.render(desc_short, True, (80, 80, 80) if заблокирован else GRAY)
                    game.screen.blit(desc_text, (row_rect.x + 50, row_rect.y + 42))

                    if is_learned:
                        learned_text = game.font_tiny.render("ВЫУЧЕНО", True, HEALTH_GREEN)
                        game.screen.blit(learned_text, (row_rect.right - 70, row_rect.y + 22))
                    elif заблокирован:
                        _draw_lock_icon(game.screen, row_rect.right - 35, row_rect.y + 28, size=16, color=(120, 120, 120))

                        if is_hover:
                            названия = []
                            for dep in недостающие:
                                dep_name = dep
                                for br in game.skills_data["ветки"].values():
                                    for s in br["навыки"]:
                                        if s["id"] == dep:
                                            dep_name = s.get("название", dep)
                                            break
                                названия.append(dep_name)
                            tip_text = f"Требуется: {', '.join(названия)}"
                            tx = row_rect.centerx - game.font_tiny.size(tip_text)[0] // 2
                            _draw_tooltip(game.screen, tip_text, tx, row_rect.y - 26, game.font_tiny)
                    elif points_combat > 0:
                        btn_rect = pygame.Rect(row_rect.right - 65, row_rect.y + 17, 55, 24)
                        h_btn = btn_rect.collidepoint(mouse_pos)
                        _hover_sound(game, ("combat_learn", skill_id), h_btn)

                        _draw_shadow_rect(game.screen, btn_rect, offset=1)

                        bg_btn = GOLD if h_btn else DARK_RED
                        txt_btn = BLACK if h_btn else WHITE

                        pygame.draw.rect(game.screen, bg_btn, btn_rect, border_radius=4)
                        pygame.draw.rect(game.screen, GOLD, btn_rect, 1, border_radius=4)

                        btn_text = game.font_tiny.render("ВЫУЧИТЬ", True, txt_btn)
                        game.screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2,
                                                    btn_rect.centery - btn_text.get_height() // 2))
                        game.skill_buttons.append((skill_id, btn_rect))
                    else:
                        no_pts = game.font_tiny.render("НЕТ ОЧКОВ", True, (100, 100, 100))
                        game.screen.blit(no_pts, (row_rect.right - 70, row_rect.y + 22))

                    y_offset += 64

    # ===== КНОПКА НАЗАД =====
    back_rect = pygame.Rect(panel_x + panel_width // 2 - 100, panel_y + panel_height - 60, 200, 44)
    h_back = back_rect.collidepoint(mouse_pos)
    _hover_sound(game, ("back",), h_back)

    _draw_shadow_rect(game.screen, back_rect, offset=3, radius=6)

    if h_back:
        pygame.draw.rect(game.screen, GOLD, back_rect, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, BLACK)
    else:
        pygame.draw.rect(game.screen, DARK_RED, back_rect, border_radius=6)
        pygame.draw.rect(game.screen, GOLD, back_rect, 2, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, WHITE)

    game.screen.blit(back_text,
                     (back_rect.centerx - back_text.get_width() // 2,
                      back_rect.centery - back_text.get_height() // 2))
    game.skill_back_button = back_rect