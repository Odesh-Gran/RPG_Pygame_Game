import pygame
import sys
import json
import os
from config import *
from loaders import save_manager as сохранение
from ui.dialogs.save_confirmation import show_save_confirmation
from ui.widgets import show_message, play_ui_sound
from entities import items as предметы


# ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====

def _sync_player_before_save(game):
    """Синхронизирует поля игрока перед сохранением."""
    defaults = {
        "пассивные_бонусы": {},
        "выученные_навыки": [],
        "очки_навыков": 0,
        "очки_умений": 0,
        "сила_бонус": 0,
        "здоровье_бонус": 0,
        "стойкость_бонус": 0,
        "защита_бонус": 0,
        "вампиризм": False,
        "амулет": None,
    }
    for key, value in defaults.items():
        if key not in game.игрок:
            game.игрок[key] = value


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


def show_delete_confirmation(game, slot):
    """Диалог подтверждения удаления сохранения. Возвращает True/False."""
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

    def draw_btn(rect, text, hover, danger=False):
        shadow = rect.move(0, 2)
        pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)
        if hover:
            bg, border, txt = GOLD, (255, 230, 140), BLACK
        elif danger:
            bg, border, txt = (60, 20, 20), BLOOD_RED, (255, 200, 200)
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
        pygame.draw.rect(panel_surf, BLOOD_RED, panel_surf.get_rect(), 2, border_radius=10)

        corner = 12
        for cx, cy in [(0, 0), (panel_w - corner, 0),
                       (0, panel_h - corner), (panel_w - corner, panel_h - corner)]:
            pygame.draw.rect(panel_surf, BLOOD_RED, (cx, cy, corner, corner), 2, border_radius=3)

        game.screen.blit(panel_surf, (panel_x, panel_y))

        title = game.font_medium.render("УДАЛИТЬ СОХРАНЕНИЕ?", True, BLOOD_RED)
        game.screen.blit(title, (panel_x + panel_w // 2 - title.get_width() // 2, panel_y + 25))

        pygame.draw.line(game.screen, (70, 60, 40),
                         (panel_x + 40, panel_y + 65),
                         (panel_x + panel_w - 40, panel_y + 65), 1)

        sub = game.font_small.render(f"Слот {slot} будет удалён безвозвратно.", True, WHITE)
        game.screen.blit(sub, (panel_x + panel_w // 2 - sub.get_width() // 2, panel_y + 85))

        mouse_pos = pygame.mouse.get_pos()
        yes_hover = yes_rect.collidepoint(mouse_pos)
        no_hover = no_rect.collidepoint(mouse_pos)
        _hover_sound(game, ("del_yes",), yes_hover)
        _hover_sound(game, ("del_no",), no_hover)

        draw_btn(yes_rect, "УДАЛИТЬ", yes_hover, danger=True)
        draw_btn(no_rect, "ОТМЕНА", no_hover)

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


def _draw_slot(surface, game, rect, slot, save_info, is_load_mode=False):
    """Рисует один слот сохранения/загрузки. Возвращает True, если слот активен (для клика)."""
    is_hover = rect.collidepoint(pygame.mouse.get_pos())
    _hover_sound(game, ("slot", slot, is_load_mode), is_hover)

    if save_info:
        pygame.draw.rect(surface, (22, 22, 38), rect, border_radius=8)
        pygame.draw.rect(surface, GOLD if is_hover else (90, 80, 50), rect,
                         3 if is_hover else 2, border_radius=8)

        slot_text = game.font_medium.render(f"СЛОТ {slot}", True, GOLD)
        surface.blit(slot_text, (rect.x + 20, rect.y + 12))

        line1 = f"{save_info['class']} | Уровень {save_info['level']}"
        line2 = f"{save_info['time']} | День {save_info['day']}"
        line3 = save_info['location']

        for i, text in enumerate([line1, line2, line3]):
            t = game.font_small.render(text, True, WHITE)
            surface.blit(t, (rect.centerx - t.get_width() // 2, rect.y + 32 + i * 22))

        try:
            save_path = os.path.join("saves", f"save_{slot}.json")
            if os.path.exists(save_path):
                with open(save_path, 'r', encoding='utf-8') as f:
                    данные = json.load(f)
                    if "пассивные_бонусы" not in данные.get("игрок", {}):
                        old_text = game.font_tiny.render("СТАРАЯ ВЕРСИЯ", True, HEALTH_YELLOW)
                        surface.blit(old_text, (rect.right - old_text.get_width() - 45, rect.y + 12))
        except Exception:
            pass

        # ===== КНОПКА УДАЛЕНИЯ =====
        del_rect = pygame.Rect(rect.right - 30, rect.y + 6, 24, 24)
        del_hover = del_rect.collidepoint(pygame.mouse.get_pos())
        _hover_sound(game, ("slot_delete", slot), del_hover)
        pygame.draw.rect(surface, BLOOD_RED if del_hover else (60, 20, 20), del_rect, border_radius=4)
        pygame.draw.rect(surface, GOLD, del_rect, 1, border_radius=4)
        x_surf = game.font_small.render("X", True, WHITE)
        surface.blit(x_surf, (del_rect.centerx - x_surf.get_width() // 2,
                              del_rect.centery - x_surf.get_height() // 2))
        game._slot_delete_rects[slot] = del_rect

        return True
    else:
        if is_load_mode:
            pygame.draw.rect(surface, (30, 30, 40), rect, border_radius=8)
            pygame.draw.rect(surface, (70, 70, 85), rect, 2, border_radius=8)
            slot_text = game.font_medium.render(f"СЛОТ {slot}", True, GRAY)
            surface.blit(slot_text, (rect.x + 20, rect.y + 40))
            empty_text = game.font_medium.render("ПУСТО", True, (100, 100, 110))
            surface.blit(empty_text, (rect.centerx - empty_text.get_width() // 2, rect.y + 62))
        else:
            pygame.draw.rect(surface, (40, 25, 25), rect, border_radius=8)
            pygame.draw.rect(surface, (120, 70, 50), rect, 2, border_radius=8)
            slot_text = game.font_medium.render(f"СЛОТ {slot}", True, GOLD)
            surface.blit(slot_text, (rect.x + 20, rect.y + 40))
            empty_text = game.font_medium.render("ПУСТО", True, GRAY)
            surface.blit(empty_text, (rect.centerx - empty_text.get_width() // 2, rect.y + 62))

        return False


def _draw_back_button(surface, rect, game):
    is_hover = rect.collidepoint(pygame.mouse.get_pos())
    _hover_sound(game, ("back",), is_hover)

    shadow = rect.move(0, 2)
    pygame.draw.rect(surface, (0, 0, 0, 100), shadow, border_radius=6)

    if is_hover:
        pygame.draw.rect(surface, GOLD, rect, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, BLACK)
    else:
        pygame.draw.rect(surface, DARK_RED, rect, border_radius=6)
        pygame.draw.rect(surface, GOLD, rect, 2, border_radius=6)
        back_text = game.font_medium.render("НАЗАД", True, WHITE)

    surface.blit(back_text, (rect.centerx - back_text.get_width() // 2,
                             rect.centery - back_text.get_height() // 2))


# ===== ОСНОВНЫЕ ФУНКЦИИ =====

def show_save_menu(game):
    """Меню выбора слота для сохранения."""
    _sync_player_before_save(game)
    saves_info = сохранение.list_saves()

    scroll_offset = 0
    visible_slots = 4
    total_slots = 5
    slot_w = 500
    slot_h = 100
    spacing = 15
    start_x = WIDTH // 2 - slot_w // 2
    start_y = 180

    while True:
        game._slot_delete_rects = {}

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        game.screen.blit(overlay, (0, 0))

        title = game.font_large.render("СОХРАНЕНИЕ ИГРЫ", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        subtitle = game.font_medium.render("Выберите слот для сохранения:", True, WHITE)
        game.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 120))

        max_scroll = max(0, total_slots - visible_slots)
        scroll_offset = max(0, min(scroll_offset, max_scroll))

        slot_buttons = []
        for i in range(scroll_offset, min(scroll_offset + visible_slots, total_slots)):
            slot = i + 1
            y = start_y + (i - scroll_offset) * (slot_h + spacing)
            slot_rect = pygame.Rect(start_x, y, slot_w, slot_h)
            save_info = next((info for info in saves_info if info["slot"] == slot), None)
            _draw_slot(game.screen, game, slot_rect, slot, save_info, is_load_mode=False)
            slot_buttons.append((slot, slot_rect))

        if total_slots > visible_slots:
            sb_x = start_x + slot_w + 20
            sb_y = start_y
            sb_h = visible_slots * (slot_h + spacing) - spacing
            sb_w = 8
            pygame.draw.rect(game.screen, (25, 25, 40), (sb_x, sb_y, sb_w, sb_h), border_radius=4)
            thumb_h = max(30, int(sb_h * (visible_slots / total_slots)))
            progress = scroll_offset / max_scroll if max_scroll > 0 else 0
            thumb_y = sb_y + int((sb_h - thumb_h) * progress)
            pygame.draw.rect(game.screen, GOLD, (sb_x, thumb_y, sb_w, thumb_h), border_radius=4)

        back_rect = pygame.Rect(WIDTH // 2 - 100, start_y + visible_slots * (slot_h + spacing) + 10, 200, 45)
        _draw_back_button(game.screen, back_rect, game)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Кнопка удаления
                deleted = False
                for slot_num, del_rect in game._slot_delete_rects.items():
                    if del_rect.collidepoint(event.pos):
                        play_ui_sound("click", volume=0.5)
                        if show_delete_confirmation(game, slot_num):
                            сохранение.удалить_сохранение(slot_num)
                            game.add_to_log(f"Сохранение в слоте {slot_num} удалено")
                            saves_info = сохранение.list_saves()
                        deleted = True
                        break
                if deleted:
                    continue

                for slot, rect in slot_buttons:
                    if rect.collidepoint(event.pos):
                        play_ui_sound("click", volume=0.5)
                        show_save_confirmation(game, slot)
                        return
                if back_rect.collidepoint(event.pos):
                    play_ui_sound("click", volume=0.5)
                    return
            elif event.type == pygame.MOUSEWHEEL:
                scroll_offset -= event.y
                scroll_offset = max(0, min(scroll_offset, max_scroll))

        game.clock.tick(FPS)


def show_load_menu(game):
    """Меню выбора слота для загрузки."""
    print("show_load_menu вызвана")
    saves_info = сохранение.list_saves()

    if not saves_info:
        print("   Нет сохранений!")
        show_message(game, "Нет сохранений!", duration=60)
        return None

    scroll_offset = 0
    visible_slots = 4
    total_slots = 5
    slot_w = 500
    slot_h = 100
    spacing = 15
    start_x = WIDTH // 2 - slot_w // 2
    start_y = 180

    while True:
        game._slot_delete_rects = {}

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        game.screen.blit(overlay, (0, 0))

        title = game.font_large.render("ЗАГРУЗКА ИГРЫ", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        subtitle = game.font_medium.render("Выберите слот для загрузки:", True, WHITE)
        game.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 120))

        max_scroll = max(0, total_slots - visible_slots)
        scroll_offset = max(0, min(scroll_offset, max_scroll))

        slot_buttons = []
        for i in range(scroll_offset, min(scroll_offset + visible_slots, total_slots)):
            slot = i + 1
            y = start_y + (i - scroll_offset) * (slot_h + spacing)
            slot_rect = pygame.Rect(start_x, y, slot_w, slot_h)
            save_info = next((info for info in saves_info if info["slot"] == slot), None)
            if _draw_slot(game.screen, game, slot_rect, slot, save_info, is_load_mode=True):
                slot_buttons.append((slot, slot_rect))

        if total_slots > visible_slots:
            sb_x = start_x + slot_w + 20
            sb_y = start_y
            sb_h = visible_slots * (slot_h + spacing) - spacing
            sb_w = 8
            pygame.draw.rect(game.screen, (25, 25, 40), (sb_x, sb_y, sb_w, sb_h), border_radius=4)
            thumb_h = max(30, int(sb_h * (visible_slots / total_slots)))
            progress = scroll_offset / max_scroll if max_scroll > 0 else 0
            thumb_y = sb_y + int((sb_h - thumb_h) * progress)
            pygame.draw.rect(game.screen, GOLD, (sb_x, thumb_y, sb_w, thumb_h), border_radius=4)

        back_rect = pygame.Rect(WIDTH // 2 - 100, start_y + visible_slots * (slot_h + spacing) + 10, 200, 45)
        _draw_back_button(game.screen, back_rect, game)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                deleted = False
                for slot_num, del_rect in game._slot_delete_rects.items():
                    if del_rect.collidepoint(event.pos):
                        play_ui_sound("click", volume=0.5)
                        if show_delete_confirmation(game, slot_num):
                            сохранение.удалить_сохранение(slot_num)
                            game.add_to_log(f"Сохранение в слоте {slot_num} удалено")
                            saves_info = сохранение.list_saves()
                            if not saves_info:
                                show_message(game, "Нет сохранений!", duration=60)
                                return None
                        deleted = True
                        break
                if deleted:
                    continue

                for slot, rect in slot_buttons:
                    if rect.collidepoint(event.pos):
                        play_ui_sound("click", volume=0.5)
                        print(f"   Выбран слот {slot}")
                        return slot
                if back_rect.collidepoint(event.pos):
                    play_ui_sound("click", volume=0.5)
                    print("   Нажата кнопка НАЗАД")
                    return None
            elif event.type == pygame.MOUSEWHEEL:
                scroll_offset -= event.y
                scroll_offset = max(0, min(scroll_offset, max_scroll))

        game.clock.tick(FPS)


def show_save_menu_for_exit(game):
    """Меню выбора слота для сохранения перед выходом."""
    _sync_player_before_save(game)
    saves_info = сохранение.list_saves()

    scroll_offset = 0
    visible_slots = 4
    total_slots = 5
    slot_w = 500
    slot_h = 100
    spacing = 15
    start_x = WIDTH // 2 - slot_w // 2
    start_y = 180

    while True:
        game._slot_delete_rects = {}

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        game.screen.blit(overlay, (0, 0))

        title = game.font_large.render("СОХРАНЕНИЕ", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        subtitle = game.font_medium.render("Выберите слот для сохранения:", True, WHITE)
        game.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 120))

        max_scroll = max(0, total_slots - visible_slots)
        scroll_offset = max(0, min(scroll_offset, max_scroll))

        slot_buttons = []
        for i in range(scroll_offset, min(scroll_offset + visible_slots, total_slots)):
            slot = i + 1
            y = start_y + (i - scroll_offset) * (slot_h + spacing)
            slot_rect = pygame.Rect(start_x, y, slot_w, slot_h)
            save_info = next((info for info in saves_info if info["slot"] == slot), None)
            _draw_slot(game.screen, game, slot_rect, slot, save_info, is_load_mode=False)
            slot_buttons.append((slot, slot_rect))

        if total_slots > visible_slots:
            sb_x = start_x + slot_w + 20
            sb_y = start_y
            sb_h = visible_slots * (slot_h + spacing) - spacing
            sb_w = 8
            pygame.draw.rect(game.screen, (25, 25, 40), (sb_x, sb_y, sb_w, sb_h), border_radius=4)
            thumb_h = max(30, int(sb_h * (visible_slots / total_slots)))
            progress = scroll_offset / max_scroll if max_scroll > 0 else 0
            thumb_y = sb_y + int((sb_h - thumb_h) * progress)
            pygame.draw.rect(game.screen, GOLD, (sb_x, thumb_y, sb_w, thumb_h), border_radius=4)

        back_rect = pygame.Rect(WIDTH // 2 - 100, start_y + visible_slots * (slot_h + spacing) + 10, 200, 45)
        _draw_back_button(game.screen, back_rect, game)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                deleted = False
                for slot_num, del_rect in game._slot_delete_rects.items():
                    if del_rect.collidepoint(event.pos):
                        play_ui_sound("click", volume=0.5)
                        if show_delete_confirmation(game, slot_num):
                            сохранение.удалить_сохранение(slot_num)
                            game.add_to_log(f"Сохранение в слоте {slot_num} удалено")
                            saves_info = сохранение.list_saves()
                        deleted = True
                        break
                if deleted:
                    continue

                for slot, rect in slot_buttons:
                    if rect.collidepoint(event.pos):
                        play_ui_sound("click", volume=0.5)
                        сохранение.сохранить_игру(game.игрок, game.текущая_локация, game.chest_inventory, slot)
                        game.add_to_log(f"Игра сохранена в слот {slot}!")
                        return
                if back_rect.collidepoint(event.pos):
                    play_ui_sound("click", volume=0.5)
                    return
            elif event.type == pygame.MOUSEWHEEL:
                scroll_offset -= event.y
                scroll_offset = max(0, min(scroll_offset, max_scroll))

        game.clock.tick(FPS)