import pygame
from config import WIDTH, HEIGHT, GOLD, WHITE, BLOOD_RED, HEALTH_GREEN, HEALTH_BG, HEALTH_YELLOW, HEALTH_RED
from config import *


# ===== UI-ЗВУКИ =====
_ui_sounds_cache = None


def _get_ui_sounds():
    """Ленивая загрузка UI-звуков. Кэшируется в модуле."""
    global _ui_sounds_cache
    if _ui_sounds_cache is not None:
        return _ui_sounds_cache

    _ui_sounds_cache = {}
    paths = {
        "hover": "assets/sounds/ui/hover.wav",
        "click": "assets/sounds/ui/click.wav",
    }
    for key, path in paths.items():
        try:
            _ui_sounds_cache[key] = pygame.mixer.Sound(path)
        except Exception as e:
            print(f"Не удалось загрузить звук {path}: {e}")
            _ui_sounds_cache[key] = None
    return _ui_sounds_cache


def play_ui_sound(name, volume=0.5):
    """Проигрывает UI-звук, если он загружен."""
    sounds = _get_ui_sounds()
    snd = sounds.get(name)
    if snd is not None:
        try:
            snd.set_volume(volume)
            snd.play()
        except Exception as e:
            print(f"Ошибка воспроизведения {name}: {e}")


def draw_item_tooltip(game, item_name, x, y):
    """Рисует всплывающую подсказку с информацией о предмете (с авто-размером и защитой от вылета)."""
    from entities import items as предметы
    item_data = предметы.предметы.get(item_name, {})

    info_lines = []
    info_lines.append(("TITLE", item_name))

    item_type = item_data.get("тип", "неизвестно")
    info_lines.append((f"Тип: {item_type}", WHITE))

    if item_type == "оружие":
        урон = item_data.get("урон", 0)
        тип_оружия = item_data.get("тип_оружия", "одноручное")
        требование = item_data.get("требуемый_навык", 0)
        info_lines.append((f"Урон: +{урон}", BLOOD_RED))
        info_lines.append((f"Тип оружия: {тип_оружия}", WHITE))
        if требование > 0:
            info_lines.append((f"Требует навык: {требование}", GOLD))

    elif item_type == "броня":
        защита = item_data.get("защита", 0)
        info_lines.append((f"Защита: +{защита}", HEALTH_GREEN))

    elif item_type in ("еда", "алхимия"):
        лечение = item_data.get("здоровье", 0)
        сытость = item_data.get("сытость", 0)
        жажда = item_data.get("жажда", 0)
        мана = item_data.get("мана", 0)
        if item_type == "алхимия":
            бонус_навыка = game.игрок.get("алхимия", 0)
            название_навыка = "алхимия"
        else:
            бонус_навыка = game.игрок.get("кулинария", 0)
            название_навыка = "кулинария"
        if лечение > 0:
            итоговое_лечение = лечение + бонус_навыка
            if бонус_навыка > 0:
                info_lines.append(
                    (f"HP: {лечение} (база) + {бонус_навыка} ({название_навыка}) = {итоговое_лечение}", HEALTH_GREEN))
            else:
                info_lines.append((f"Восстанавливает: {лечение} HP", HEALTH_GREEN))
        elif лечение < 0:
            info_lines.append((f"Наносит урон: {abs(лечение)} HP", HEALTH_RED))
        if сытость > 0:
            info_lines.append((f"Утоляет голод: +{сытость}", (200, 180, 150)))
        if жажда > 0:
            info_lines.append((f"Утоляет жажду: +{жажда}", (100, 200, 255)))
        if мана > 0:
            итоговая_мана = мана + бонус_навыка
            if бонус_навыка > 0:
                info_lines.append(
                    (f"Мана: {мана} (база) + {бонус_навыка} ({название_навыка}) = {итоговая_мана}", (120, 180, 255)))
            else:
                info_lines.append((f"Восстанавливает: {мана} маны", (120, 180, 255)))

    elif item_type == "книга":
        навык = item_data.get("навык", "кулинария")
        повышение = item_data.get("повышение", 5)
        info_lines.append((f"Увеличивает {навык} на {повышение}", GOLD))

    elif item_type in ("аксессуар", "амулет"):
        эффект = item_data.get("эффект", "неизвестный")
        if эффект == "вампиризм":
            info_lines.append((f"Эффект: Вампиризм (лечение от урона)", BLOOD_RED))
        elif эффект == "сила":
            бонус = item_data.get("сила_бонус", 3)
            info_lines.append((f"Эффект: Сила +{бонус}", BLOOD_RED))
        elif эффект == "здоровье":
            бонус = item_data.get("здоровье_бонус", 20)
            info_lines.append((f"Эффект: Здоровье +{бонус}", HEALTH_GREEN))
        else:
            info_lines.append((f"Эффект: {эффект}", GOLD))

    описание = item_data.get("описание", "")
    if описание:
        desc_lines = разбить_текст_на_строки(описание, 250, game.font_small)
        for line in desc_lines:
            info_lines.append((line, (200, 200, 200)))

    цена = item_data.get("цена", 0)
    if цена > 0:
        info_lines.append((f"Цена: {цена} монет", GOLD))

    # ===== РАСЧЕТ РАЗМЕРОВ =====
    line_height = 22
    padding = 10
    max_width = 0

    for line, _ in info_lines:
        text_surface = game.font_small.render(line, True, WHITE)
        max_width = max(max_width, text_surface.get_width())

    tooltip_width = max_width + padding * 2
    tooltip_height = len(info_lines) * line_height + padding * 2

    tooltip_x = x + 15
    tooltip_y = y - tooltip_height - 10

    if tooltip_x + tooltip_width > WIDTH:
        tooltip_x = x - tooltip_width - 15
    if tooltip_x < 0:
        tooltip_x = 5
    if tooltip_y < 0:
        tooltip_y = y + 30
    if tooltip_y + tooltip_height > HEIGHT:
        tooltip_y = HEIGHT - tooltip_height - 5

    tooltip_rect = pygame.Rect(tooltip_x, tooltip_y, tooltip_width, tooltip_height)

    bg_surf = pygame.Surface((tooltip_width, tooltip_height), pygame.SRCALPHA)
    bg_surf.fill((15, 15, 25, 240))
    pygame.draw.rect(bg_surf, GOLD, bg_surf.get_rect(), 2, border_radius=4)
    game.screen.blit(bg_surf, tooltip_rect.topleft)

    text_y = tooltip_y + padding
    for line, color in info_lines:
        if line == "TITLE":
            text_surface = game.font_small.render(color, True, GOLD)
            text_rect = text_surface.get_rect(center=(tooltip_x + tooltip_width // 2, text_y + line_height // 2))
            game.screen.blit(text_surface, text_rect)

            line_y = text_rect.bottom + 2
            pygame.draw.line(game.screen, GOLD,
                             (tooltip_x + padding, line_y),
                             (tooltip_x + tooltip_width - padding, line_y), 2)

            text_y += line_height + 4
        else:
            text_surface = game.font_small.render(line, True, color)
            game.screen.blit(text_surface, (tooltip_x + padding, text_y))
            text_y += line_height


def draw_health_bar(game, x, y, width, height, current, maximum):
    """Рисует полоску здоровья"""
    pygame.draw.rect(game.screen, HEALTH_BG, (x, y, width, height), border_radius=4)

    percent = current / maximum if maximum > 0 else 0
    if percent > 0.6:
        color = HEALTH_GREEN
    elif percent > 0.3:
        color = HEALTH_YELLOW
    else:
        color = HEALTH_RED

    bar_width = int(width * percent)
    if bar_width > 0:
        pygame.draw.rect(game.screen, color, (x, y, bar_width, height), border_radius=4)

    pygame.draw.rect(game.screen, GOLD, (x, y, width, height), 2, border_radius=4)

    health_text = game.font_small.render(f"{current}/{maximum}", True, WHITE)
    game.screen.blit(health_text, (x + width // 2 - health_text.get_width() // 2, y + 3))


def draw_mana_bar(game, x, y, width, height, current, maximum):
    """Рисует полоску маны"""
    pygame.draw.rect(game.screen, (40, 40, 60), (x, y, width, height), border_radius=4)

    if maximum > 0:
        percent = current / maximum
        bar_width = int(width * percent)
        if bar_width > 0:
            pygame.draw.rect(game.screen, (80, 120, 255), (x, y, bar_width, height), border_radius=4)

    pygame.draw.rect(game.screen, GOLD, (x, y, width, height), 2, border_radius=4)

    mana_text = game.font_small.render(f"{current}/{maximum}", True, WHITE)
    game.screen.blit(mana_text, (x + width // 2 - mana_text.get_width() // 2, y + 3))


def show_message(game, text, duration=60):
    """Показывает сообщение на экране"""
    message_surface = game.font_medium.render(text, True, BLOOD_RED)
    message_rect = message_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100))
    game.screen.blit(message_surface, message_rect)
    pygame.display.flip()
    pygame.time.wait(duration * 10)


def разбить_текст_на_строки(text, max_width, font):
    """Разбивает текст на строки, чтобы каждая помещалась в max_width"""
    words = text.split(' ')
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + " " + word if current_line else word
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def draw_button(game, rect, text, is_primary=False, disabled=False):
    """Универсальная отрисовка кнопки со скруглением и тенью + UI-звуки."""
    mouse_pos = pygame.mouse.get_pos()
    is_hover = rect.collidepoint(mouse_pos) and not disabled

    # Hover-звук только при входе курсора на кнопку
    if not hasattr(game, '_hover_rects'):
        game._hover_rects = set()
    key = (rect.x, rect.y, rect.width, rect.height)
    was_hover = key in game._hover_rects
    if is_hover and not was_hover:
        play_ui_sound("hover", volume=0.35)
    if is_hover:
        game._hover_rects.add(key)
    else:
        game._hover_rects.discard(key)

    shadow = rect.move(0, 2)
    pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)

    if disabled:
        bg = (40, 40, 50)
        border = (90, 90, 100)
        text_color = (150, 150, 160)
    elif is_hover:
        bg = GOLD
        border = (255, 230, 140)
        text_color = BLACK
    elif is_primary:
        bg = DARK_RED
        border = GOLD
        text_color = WHITE
    else:
        bg = (30, 30, 50)
        border = GOLD
        text_color = WHITE

    pygame.draw.rect(game.screen, bg, rect, border_radius=6)
    pygame.draw.rect(game.screen, border, rect, 2, border_radius=6)

    button_text = game.font_medium.render(text, True, text_color)
    text_x = rect.x + rect.width // 2 - button_text.get_width() // 2
    text_y = rect.y + rect.height // 2 - button_text.get_height() // 2
    game.screen.blit(button_text, (text_x, text_y))