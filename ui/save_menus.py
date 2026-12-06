import pygame
import sys
import json
import os
from config import *
from loaders import save_manager as сохранение
from ui.dialogs.save_confirmation import show_save_confirmation
from ui.widgets import show_message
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


def _draw_slot(surface, game, rect, slot, save_info, is_load_mode=False):
    """Рисует один слот сохранения/загрузки. Возвращает True, если слот активен (для клика)."""
    is_hover = rect.collidepoint(pygame.mouse.get_pos())

    if save_info:
        # Заполненный слот
        pygame.draw.rect(surface, (22, 22, 38), rect, border_radius=8)
        pygame.draw.rect(surface, GOLD if is_hover else (90, 80, 50), rect,
                         3 if is_hover else 2, border_radius=8)

        # Номер слота
        slot_text = game.font_medium.render(f"СЛОТ {slot}", True, GOLD)
        surface.blit(slot_text, (rect.x + 20, rect.y + 12))

        # Данные сохранения
        line1 = f"{save_info['class']} | Уровень {save_info['level']}"
        line2 = f"{save_info['time']} | День {save_info['day']}"
        line3 = save_info['location']

        for i, text in enumerate([line1, line2, line3]):
            t = game.font_small.render(text, True, WHITE)
            surface.blit(t, (rect.centerx - t.get_width() // 2, rect.y + 32 + i * 22))

        # Проверка на старую версию
        try:
            save_path = os.path.join("saves", f"save_{slot}.json")
            if os.path.exists(save_path):
                with open(save_path, 'r', encoding='utf-8') as f:
                    данные = json.load(f)
                    if "пассивные_бонусы" not in данные.get("игрок", {}):
                        old_text = game.font_tiny.render("СТАРАЯ ВЕРСИЯ", True, HEALTH_YELLOW)
                        surface.blit(old_text, (rect.right - old_text.get_width() - 15, rect.y + 12))
        except Exception:
            pass

        return True
    else:
        # Пустой слот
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
        # Фон и затемнение
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        game.screen.blit(overlay, (0, 0))

        # Заголовок
        title = game.font_large.render("СОХРАНЕНИЕ ИГРЫ", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        subtitle = game.font_medium.render("Выберите слот для сохранения:", True, WHITE)
        game.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 120))

        # Слоты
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

        # Скроллбар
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

        # Кнопка назад
        back_rect = pygame.Rect(WIDTH // 2 - 100, start_y + visible_slots * (slot_h + spacing) + 10, 200, 45)
        _draw_back_button(game.screen, back_rect, game)

        pygame.display.flip()

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for slot, rect in slot_buttons:
                    if rect.collidepoint(event.pos):
                        show_save_confirmation(game, slot)
                        return
                if back_rect.collidepoint(event.pos):
                    return
            elif event.type == pygame.MOUSEWHEEL:
                scroll_offset -= event.y
                scroll_offset = max(0, min(scroll_offset, max_scroll))

        game.clock.tick(FPS)


def show_load_menu(game):
    """Меню выбора слота для загрузки."""
    print("📋 show_load_menu вызвана")
    saves_info = сохранение.list_saves()

    if not saves_info:
        print("   ❌ Нет сохранений!")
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
        # Фон
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        game.screen.blit(overlay, (0, 0))

        # Заголовок
        title = game.font_large.render("ЗАГРУЗКА ИГРЫ", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        subtitle = game.font_medium.render("Выберите слот для загрузки:", True, WHITE)
        game.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 120))

        # Слоты
        max_scroll = max(0, total_slots - visible_slots)
        scroll_offset = max(0, min(scroll_offset, max_scroll))

        slot_buttons = []
        for i in range(scroll_offset, min(scroll_offset + visible_slots, total_slots)):
            slot = i + 1
            y = start_y + (i - scroll_offset) * (slot_h + spacing)
            slot_rect = pygame.Rect(start_x, y, slot_w, slot_h)

            save_info = next((info for info in saves_info if info["slot"] == slot), None)
            # В режиме загрузки кликабельны только заполненные слоты
            if _draw_slot(game.screen, game, slot_rect, slot, save_info, is_load_mode=True):
                slot_buttons.append((slot, slot_rect))

        # Скроллбар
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

        # Кнопка назад
        back_rect = pygame.Rect(WIDTH // 2 - 100, start_y + visible_slots * (slot_h + spacing) + 10, 200, 45)
        _draw_back_button(game.screen, back_rect, game)

        pygame.display.flip()

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for slot, rect in slot_buttons:
                    if rect.collidepoint(event.pos):
                        print(f"   ✅ Выбран слот {slot}")
                        return slot
                if back_rect.collidepoint(event.pos):
                    print("   🔙 Нажата кнопка НАЗАД")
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
        # Фон
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        game.screen.blit(overlay, (0, 0))

        # Заголовок
        title = game.font_large.render("СОХРАНЕНИЕ", True, GOLD)
        game.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        subtitle = game.font_medium.render("Выберите слот для сохранения:", True, WHITE)
        game.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 120))

        # Слоты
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

        # Скроллбар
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

        # Кнопка назад
        back_rect = pygame.Rect(WIDTH // 2 - 100, start_y + visible_slots * (slot_h + spacing) + 10, 200, 45)
        _draw_back_button(game.screen, back_rect, game)

        pygame.display.flip()

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for slot, rect in slot_buttons:
                    if rect.collidepoint(event.pos):
                        сохранение.сохранить_игру(game.игрок, game.текущая_локация, game.chest_inventory, slot)
                        game.add_to_log(f"Игра сохранена в слот {slot}!")
                        return
                if back_rect.collidepoint(event.pos):
                    return
            elif event.type == pygame.MOUSEWHEEL:
                scroll_offset -= event.y
                scroll_offset = max(0, min(scroll_offset, max_scroll))

        game.clock.tick(FPS)