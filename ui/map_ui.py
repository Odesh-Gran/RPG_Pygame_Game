import pygame
import os
import math
from config import *
from entities import locations as локации
from systems import barriers as барьеры
from ui.widgets import разбить_текст_на_строки, play_ui_sound


# ===== КАРТА =====
MAP_IMG_W = 1024
MAP_IMG_H = 1024

# Координаты в пикселях самой картинки map_bg.png (1024x1024)
MAP_POINTS_IMG = {
    "Сад":         (200, 200),
    "Главный зал": (510, 180),
    "Холл":        (510, 780),
    "Коридор":     (510, 460),
    "Убежище":     (160, 460),
    "Кухня":       (847, 779),
    "Библиотека":  (642, 460),
    "Мастерская":  (845, 172),
    "Темница":     (850, 450),
    "Пруд":        (175, 800),
    "Лестница":    (510, 308),
}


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


def _draw_panel(surface, rect, bg_top=(20, 22, 40), bg_bottom=(12, 13, 26), border=GOLD, radius=8):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        r = int(bg_top[0] + (bg_bottom[0] - bg_top[0]) * ratio)
        g = int(bg_top[1] + (bg_bottom[1] - bg_top[1]) * ratio)
        b = int(bg_top[2] + (bg_bottom[2] - bg_top[2]) * ratio)
        pygame.draw.line(panel, (r, g, b, 240), (0, i), (rect.width, i))
    pygame.draw.rect(panel, border, panel.get_rect(), 2, border_radius=radius)
    surface.blit(panel, rect.topleft)


def _map_transform(game):
    """Карта растягивается на весь экран: масштаб по X и Y отдельно."""
    scale_x = WIDTH / MAP_IMG_W
    scale_y = HEIGHT / MAP_IMG_H
    return 0, 0, scale_x, scale_y


def _img_to_screen(px, py, offset_x, offset_y, scale_x, scale_y):
    return (offset_x + int(px * scale_x), offset_y + int(py * scale_y))


def _show_barrier_confirmation(game, предмет, локация):
    """Диалог подтверждения использования предмета для открытия барьера."""
    panel_w, panel_h = 460, 240
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - panel_h) // 2

    btn_w, btn_h = 140, 46
    gap = 30
    total_w = btn_w * 2 + gap
    btn_start_x = panel_x + panel_w // 2 - total_w // 2
    btn_y = panel_y + panel_h - 70

    yes_rect = pygame.Rect(btn_start_x, btn_y, btn_w, btn_h)
    no_rect = pygame.Rect(btn_start_x + btn_w + gap, btn_y, btn_w, btn_h)

    def draw_btn(rect, text, hover, primary=False):
        shadow = rect.move(0, 2)
        pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)
        if hover:
            bg, border, txt = GOLD, (255, 230, 140), BLACK
        elif primary:
            bg, border, txt = DARK_RED, GOLD, WHITE
        else:
            bg, border, txt = (30, 30, 50), GOLD, WHITE
        pygame.draw.rect(game.screen, bg, rect, border_radius=6)
        pygame.draw.rect(game.screen, border, rect, 2, border_radius=6)
        label = game.font_medium.render(text, True, txt)
        game.screen.blit(label, (rect.centerx - label.get_width() // 2,
                                 rect.centery - label.get_height() // 2))

    while True:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        game.screen.blit(overlay, (0, 0))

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

        game.screen.blit(panel_surf, (panel_x, panel_y))

        title = game.font_medium.render("ИСПОЛЬЗОВАТЬ ПРЕДМЕТ?", True, GOLD)
        game.screen.blit(title, (panel_x + panel_w // 2 - title.get_width() // 2, panel_y + 25))

        pygame.draw.line(game.screen, (70, 60, 40),
                         (panel_x + 40, panel_y + 65),
                         (panel_x + panel_w - 40, panel_y + 65), 1)

        sub = game.font_small.render(f"Использовать {предмет} для прохода в {локация}?", True, WHITE)
        game.screen.blit(sub, (panel_x + panel_w // 2 - sub.get_width() // 2, panel_y + 85))

        mouse_pos = pygame.mouse.get_pos()
        yes_hover = yes_rect.collidepoint(mouse_pos)
        no_hover = no_rect.collidepoint(mouse_pos)
        _hover_sound(game, ("barrier_yes",), yes_hover)
        _hover_sound(game, ("barrier_no",), no_hover)

        draw_btn(yes_rect, "ДА", yes_hover, primary=True)
        draw_btn(no_rect, "НЕТ", no_hover, primary=False)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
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


def draw_map(game):
    """Отрисовка карты с маркерами-точками."""
    game.screen.fill((15, 15, 25))

    offset_x, offset_y, scale_x, scale_y = _map_transform(game)

    map_path = "assets/ui/map_bg.png"
    if os.path.exists(map_path):
        if not hasattr(game, 'map_bg_cache'):
            img = pygame.image.load(map_path).convert()
            game.map_bg_cache = pygame.transform.scale(img, (WIDTH, HEIGHT))
        game.screen.blit(game.map_bg_cache, (0, 0))

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    game.screen.blit(overlay, (0, 0))

    title = game.font_large.render("КАРТА МЕСТНОСТИ", True, GOLD)
    game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 30))

    # пересчёт координат картинки (1024x1024) -> экран (WIDTH x HEIGHT)
    game.map_points = {}
    for название, (px, py) in MAP_POINTS_IMG.items():
        sx, sy = _img_to_screen(px, py, offset_x, offset_y, scale_x, scale_y)
        game.map_points[название] = (sx, sy)

    инвентарь_словарь = {}
    for предмет in game.игрок["инвентарь"]:
        инвентарь_словарь[предмет] = инвентарь_словарь.get(предмет, 0) + 1

    game.доступные_локации = {}
    game.заблокированные_локации = {}

    mouse_pos = pygame.mouse.get_pos()
    game.map_hover_location = None
    game.map_hover_blocked = False
    game.map_hover_reason = None
    game.map_hover_hint = None

    pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
    click_radius = 30

    for название, (x, y) in game.map_points.items():
        if название not in локации.локации:
            continue

        доступна, причина, подсказка = барьеры.проверить_доступность_локации(название, инвентарь_словарь)
        is_current = (название == game.текущая_локация)

        hover = (mouse_pos[0] - x) ** 2 + (mouse_pos[1] - y) ** 2 < click_radius ** 2
        _hover_sound(game, ("map_marker", название), hover)

        if доступна:
            game.доступные_локации[название] = pygame.Rect(
                x - click_radius, y - click_radius, click_radius * 2, click_radius * 2
            )
            if is_current:
                color = HEALTH_GREEN
                radius = 12 + int(4 * pulse)
            elif hover:
                color = GOLD
                radius = 14 + int(4 * pulse)
            else:
                color = (200, 180, 100)
                radius = 10
        else:
            game.заблокированные_локации[название] = {
                "rect": pygame.Rect(x - click_radius, y - click_radius, click_radius * 2, click_radius * 2),
                "причина": причина,
                "подсказка": подсказка
            }
            if hover:
                color = BLOOD_RED
                radius = 14
            else:
                color = (100, 40, 50)
                radius = 10

        if hover:
            game.map_hover_location = название
            game.map_hover_blocked = not доступна
            if not доступна:
                game.map_hover_reason = причина or "Причина неизвестна"
                game.map_hover_hint = подсказка or "Попробуй позже"

        for i in range(3, 0, -1):
            s = pygame.Surface((radius * 2 + i * 10, radius * 2 + i * 10), pygame.SRCALPHA)
            pygame.draw.circle(s, (*color, int(50 / i)), (s.get_width() // 2, s.get_height() // 2), radius + i * 3)
            game.screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))

        pygame.draw.circle(game.screen, color, (x, y), radius)
        pygame.draw.circle(game.screen, BLACK, (x, y), radius, 2)

        name_text = game.font_small.render(название, True, WHITE)
        shadow_text = game.font_small.render(название, True, BLACK)
        tx = x - name_text.get_width() // 2
        ty = y + radius + 8

        game.screen.blit(shadow_text, (tx + 1, ty + 1))
        game.screen.blit(name_text, (tx, ty))

    if game.map_hover_location:
        tip_x = mouse_pos[0] + 20
        tip_y = mouse_pos[1] + 20
        line_h = game.font_small.get_height() + 2

        if game.map_hover_blocked:
            tip_width = 380
            reason = game.map_hover_reason or "Причина неизвестна"
            hint = game.map_hover_hint or "Попробуй позже"

            reason_lines = разбить_текст_на_строки(reason, tip_width - 30, game.font_small)
            hint_lines = разбить_текст_на_строки(f"Совет: {hint}", tip_width - 30, game.font_small)

            tip_height = 10 + 28 + len(reason_lines) * line_h + 10 + len(hint_lines) * line_h + 10

            if tip_x + tip_width > WIDTH:
                tip_x = mouse_pos[0] - tip_width - 20
            if tip_y + tip_height > HEIGHT:
                tip_y = mouse_pos[1] - tip_height - 20

            tip_rect = pygame.Rect(tip_x, tip_y, tip_width, tip_height)
            _draw_panel(game.screen, tip_rect, bg_top=(40, 10, 10), bg_bottom=(20, 5, 5), border=BLOOD_RED)

            t1 = game.font_small.render(f"ЗАКРЫТО: {game.map_hover_location}", True, BLOOD_RED)
            game.screen.blit(t1, (tip_x + 15, tip_y + 10))

            y_off = tip_y + 38
            for line in reason_lines:
                t2 = game.font_small.render(line, True, WHITE)
                game.screen.blit(t2, (tip_x + 15, y_off))
                y_off += line_h

            y_off += 10
            for line in hint_lines:
                t3 = game.font_small.render(line, True, GOLD)
                game.screen.blit(t3, (tip_x + 15, y_off))
                y_off += line_h

        else:
            локация_данные = локации.локации.get(game.map_hover_location, {})
            уровень = локация_данные.get("уровень", "?")
            сложность = локация_данные.get("сложность", "")

            цвет_сложности = WHITE
            звезды = "?"
            if сложность == "легко":
                цвет_сложности = HEALTH_GREEN
                звезды = "1/5"
            elif сложность == "средне":
                цвет_сложности = HEALTH_YELLOW
                звезды = "3/5"
            elif сложность == "сложно":
                цвет_сложности = HEALTH_RED
                звезды = "5/5"

            tip_width = 250
            tip_height = 85

            if tip_x + tip_width > WIDTH:
                tip_x = mouse_pos[0] - tip_width - 20
            if tip_y + tip_height > HEIGHT:
                tip_y = mouse_pos[1] - tip_height - 20

            tip_rect = pygame.Rect(tip_x, tip_y, tip_width, tip_height)
            _draw_panel(game.screen, tip_rect, bg_top=(20, 30, 40), bg_bottom=(10, 15, 25), border=GOLD)

            t1 = game.font_small.render(game.map_hover_location, True, GOLD)
            t2 = game.font_small.render(f"Уровень: {уровень}", True, WHITE)
            t3 = game.font_small.render(f"Сложность: {звезды}", True, цвет_сложности)

            game.screen.blit(t1, (tip_x + 15, tip_y + 10))
            game.screen.blit(t2, (tip_x + 15, tip_y + 35))
            game.screen.blit(t3, (tip_x + 15, tip_y + 55))

    back_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 70, 200, 45)
    hover_back = back_rect.collidepoint(mouse_pos)
    _hover_sound(game, ("map_back",), hover_back)

    pygame.draw.rect(game.screen, (0, 0, 0, 100), back_rect.move(0, 2), border_radius=6)
    if hover_back:
        pygame.draw.rect(game.screen, GOLD, back_rect, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, BLACK)
    else:
        pygame.draw.rect(game.screen, (30, 30, 50), back_rect, border_radius=6)
        pygame.draw.rect(game.screen, GOLD, back_rect, 2, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, WHITE)

    game.screen.blit(back_text, (
        back_rect.centerx - back_text.get_width() // 2,
        back_rect.centery - back_text.get_height() // 2
    ))
    game.map_close_button = back_rect


def handle_map_click(game, pos):
    """Обработка кликов на карте."""
    if getattr(game, 'режим', None) != "карта":
        return

    if hasattr(game, 'map_close_button') and game.map_close_button.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        if hasattr(game, 'previous_mode') and game.previous_mode == "эксплорейшн":
            game.режим = "эксплорейшн"
        else:
            game.режим = "игра"
        return

    for название, rect in getattr(game, 'доступные_локации', {}).items():
        if rect.collidepoint(pos):
            if название == game.текущая_локация:
                game.add_to_log("Ты уже здесь.")
                return
            play_ui_sound("click", volume=0.5)
            print(f"КЛИК ПО ЛОКАЦИИ: {название}")

            if барьеры.is_barrier_open(название):
                game.change_location(название)
                return

            барьер_найден = False
            for локация_источник, барьеры_локации in барьеры.барьеры.items():
                for барьер_ключ, барьер in барьеры_локации.items():
                    if барьер["локация_назначения"] == название:
                        барьер_найден = True
                        нужный_предмет = барьер["требуется"]
                        нужное_количество = барьер.get("требуется_количество", 1)

                        if game.inventory.count_item(нужный_предмет) >= нужное_количество:
                            if _show_barrier_confirmation(game, нужный_предмет, название):
                                print(f"БАРЬЕР: диалог подтверждён, предмет={нужный_предмет}, локация={название}")
                                game.inventory.remove_item(нужный_предмет, нужное_количество)
                                print(f"БАРЬЕР: после списания, масло={game.inventory.count_item(нужный_предмет)}")
                                барьеры.открытые_барьеры.add(название)
                                print(f"БАРЬЕР: открытые={барьеры.открытые_барьеры}")
                                game.add_to_log(барьер.get("альтернативный_текст", f"Ты используешь {нужный_предмет}. Путь открыт!"))
                                game.change_location(название)
                                return
                            else:
                                return
                        else:
                            game.add_to_log(f"У тебя нет {нужный_предмет} ({нужное_количество} шт).")
                            return

            if not барьер_найден:
                game.change_location(название)
                return

    for название, данные in getattr(game, 'заблокированные_локации', {}).items():
        if данные["rect"].collidepoint(pos):
            play_ui_sound("click", volume=0.5)
            game.add_to_log(данные["причина"])
            if данные["подсказка"]:
                game.add_to_log(данные["подсказка"])
            return