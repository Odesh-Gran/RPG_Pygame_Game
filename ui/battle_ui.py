import os
import math
import random
import pygame
from config import *
from entities import items as предметы
from ui.widgets import draw_health_bar, draw_mana_bar, разбить_текст_на_строки, play_ui_sound
from loaders.skill_loader import SkillLoader


# ===== ВСПОМОГАТЕЛЬНЫЕ =====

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


def _draw_panel_bg(surface, rect, bg=(20, 22, 40, 220), border=GOLD, radius=10, corners=True):
    """Универсальная панель с фоном, рамкой и уголками."""
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

    for i in range(rect.height):
        ratio = i / max(1, rect.height - 1)
        r = int(bg[0] + 10 * ratio)
        g = int(bg[1] + 10 * ratio)
        b = int(bg[2] + 15 * ratio)
        pygame.draw.line(panel, (r, g, b, bg[3]), (0, i), (rect.width, i))

    pygame.draw.rect(panel, border, panel.get_rect(), 2, border_radius=radius)

    if corners:
        cs = 10
        for cx, cy in [(0, 0), (rect.width - cs, 0), (0, rect.height - cs), (rect.width - cs, rect.height - cs)]:
            pygame.draw.rect(panel, border, (cx, cy, cs, cs), 2, border_radius=2)

    surface.blit(panel, rect.topleft)


def _draw_panel_title(surface, rect, title, font):
    label = font.render(title, True, GOLD)
    surface.blit(label, (rect.centerx - label.get_width() // 2, rect.y + 6))
    pygame.draw.line(surface, (70, 60, 40),
                     (rect.x + 15, rect.y + 34),
                     (rect.right - 15, rect.y + 34), 1)


def _draw_card(game, rect, title, is_enemy=False):
    """Карточка (героя или врага) с фоном и заголовком."""
    _draw_panel_bg(game.screen, rect, bg=(22, 18, 35, 235) if not is_enemy else (30, 15, 20, 235))
    _draw_panel_title(game.screen, rect, title, game.font_medium)


def _draw_crown(surface, cx, cy, size=28, color=GOLD):
    """Рисует корону примитивами. cx, cy — центр короны."""
    w = size
    h = int(size * 0.7)

    base_rect = pygame.Rect(cx - w // 2, cy, w, int(h * 0.4))
    pygame.draw.rect(surface, color, base_rect, border_radius=3)

    for dx in [-w // 3, 0, w // 3]:
        tip_x = cx + dx
        tip_y = cy - int(h * 0.6)
        left = (cx + dx - w // 6, cy)
        right = (cx + dx + w // 6, cy)
        pygame.draw.polygon(surface, color, [left, (tip_x, tip_y), right])

    for dx in [-w // 3, 0, w // 3]:
        pygame.draw.circle(surface, BLOOD_RED, (cx + dx, cy + int(h * 0.2)), max(2, size // 10))

    pygame.draw.rect(surface, BLACK, base_rect, 1, border_radius=3)


def _get_status_icons(game):
    """Ленивая загрузка иконок статусов. Кэшируется в game.status_icons."""
    if not hasattr(game, 'status_icons'):
        game.status_icons = {}
        paths = {
            "bleed": "assets/ui/status/bleed.png",
            "stun": "assets/ui/status/stun.png",
            "weaken": "assets/ui/status/weaken.png",
        }
        for key, path in paths.items():
            try:
                if os.path.exists(path):
                    img = pygame.image.load(path).convert_alpha()
                    game.status_icons[key] = pygame.transform.scale(img, (28, 28))
                else:
                    print(f"Иконка статуса не найдена: {path}")
                    game.status_icons[key] = None
            except Exception as e:
                print(f"Ошибка загрузки иконки статуса {key}: {e}")
                game.status_icons[key] = None
    return game.status_icons


def _draw_enemy_statuses(game, card_x, card_y, card_w):
    """Рисует иконки статусов врага под HP-баром."""
    icons = _get_status_icons(game)

    статусы = []
    battle = getattr(game, 'battle', None)
    if battle is not None:
        if getattr(battle, 'enemy_bleed_duration', 0) > 0:
            статусы.append(("bleed", battle.enemy_bleed_duration, (200, 50, 50)))
        if getattr(battle, 'enemy_stunned', False):
            статусы.append(("stun", 1, (255, 220, 50)))
        if getattr(battle, 'enemy_weakened_duration', 0) > 0:
            статусы.append(("weaken", battle.enemy_weakened_duration, (80, 150, 255)))

    if not статусы:
        return

    icon_size = 28
    spacing = 6
    total_w = len(статусы) * (icon_size + spacing) - spacing
    start_x = card_x + card_w // 2 - total_w // 2
    y = card_y

    for i, (name, duration, color) in enumerate(статусы):
        x = start_x + i * (icon_size + spacing)
        icon_rect = pygame.Rect(x, y, icon_size, icon_size)

        pygame.draw.rect(game.screen, (20, 20, 30), icon_rect, border_radius=6)
        pygame.draw.rect(game.screen, color, icon_rect, 2, border_radius=6)

        icon = icons.get(name)
        if icon:
            game.screen.blit(icon, (x, y))
        else:
            symbol = {"bleed": "К", "stun": "О", "weaken": "С"}.get(name, "?")
            sym_surf = game.font_small.render(symbol, True, color)
            game.screen.blit(sym_surf, (icon_rect.centerx - sym_surf.get_width() // 2,
                                        icon_rect.centery - sym_surf.get_height() // 2 - 2))

        dur_surf = game.font_tiny.render(str(duration), True, WHITE)
        dur_bg = pygame.Surface((dur_surf.get_width() + 4, dur_surf.get_height()), pygame.SRCALPHA)
        dur_bg.fill((0, 0, 0, 200))
        game.screen.blit(dur_bg, (icon_rect.right - dur_bg.get_width() + 2, icon_rect.bottom - dur_bg.get_height() + 2))
        game.screen.blit(dur_surf, (icon_rect.right - dur_surf.get_width() + 4, icon_rect.bottom - dur_surf.get_height() + 2))


# ===== ОСНОВНОЙ ЭКРАН БОЯ =====

def draw_battle(game):
    """Экран боя в едином стиле."""
    try:
        table_bg = pygame.image.load("assets/backgrounds/battle_table.png").convert()
        table_bg = pygame.transform.scale(table_bg, (WIDTH, HEIGHT))
        game.screen.blit(table_bg, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        game.screen.blit(overlay, (0, 0))
    except Exception:
        game.screen.fill((20, 15, 25))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(0, HEIGHT, 4):
            alpha = int(30 + 20 * (y / HEIGHT))
            pygame.draw.line(overlay, (40, 25, 20, alpha), (0, y), (WIDTH, y))
        game.screen.blit(overlay, (0, 0))

    _draw_player_card(game)
    _draw_enemy_card(game)
    _draw_battle_log(game)
    _draw_action_panel(game)
    draw_skill_buttons(game)
    _draw_belt_panel(game)


# ===== КАРТОЧКА ИГРОКА =====

def _draw_player_card(game):
    card_w = 340
    card_h = 460
    card_x = 40
    card_y = (HEIGHT - card_h) // 2 - 20
    card_rect = pygame.Rect(card_x, card_y, card_w, card_h)

    _draw_card(game, card_rect, "ТЫ")

    sprite_y = card_y + 55
    sprite_x = card_x + card_w // 2 - game.player_size // 2

    offset_x, offset_y, angle = 0, 0, 0
    if getattr(game, 'player_attack_timer', 0) > 0:
        progress = 1 - (game.player_attack_timer / 15.0)
        offset_x = int(40 * math.sin(progress * math.pi))
        angle = 15 * math.sin(progress * math.pi)
        game.player_attack_timer -= 1
    if getattr(game, 'player_hit_timer', 0) > 0:
        offset_x += random.randint(-5, 5)
        game.player_hit_timer -= 1

    if game.player_sprite:
        rotated = pygame.transform.rotozoom(game.player_sprite, angle, 1.0)
        rect = rotated.get_rect(center=(sprite_x + game.player_size // 2 + offset_x,
                                        sprite_y + game.player_size // 2 + offset_y))
        game.screen.blit(rotated, rect)

    hp_y = sprite_y + game.player_size + 15
    draw_health_bar(game, card_x + 25, hp_y, card_w - 50, 22,
                    game.игрок['здоровье'], game.игрок['макс_здоровье'])

    mp_y = hp_y + 30
    draw_mana_bar(game, card_x + 25, mp_y, card_w - 50, 20,
                  game.игрок.get('мана', 0), game.игрок.get('макс_мана', 50))

    eq_y = mp_y + 30
    if game.игрок.get('оружие'):
        weapon_data = предметы.предметы.get(game.игрок['оружие'], {})
        weapon_dmg = weapon_data.get("урон", 0)

        if weapon_dmg > 0:
            w = game.font_small.render(f"Оружие: {game.игрок['оружие']} (+{weapon_dmg})", True, BLOOD_RED)
        else:
            w = game.font_small.render(f"Оружие: {game.игрок['оружие']}", True, BLOOD_RED)

        game.screen.blit(w, (card_x + 25, eq_y))
        eq_y += 22

    if game.игрок.get("броня") and isinstance(game.игрок["броня"], str):
        armor_data = предметы.предметы.get(game.игрок["броня"], {})
        armor_def = armor_data.get("защита", 0)

        if armor_def > 0:
            a = game.font_small.render(f"Броня: {game.игрок['броня']} (+{armor_def})", True, HEALTH_GREEN)
        else:
            a = game.font_small.render(f"Броня: {game.игрок['броня']}", True, HEALTH_GREEN)

        game.screen.blit(a, (card_x + 25, eq_y))


# ===== КАРТОЧКА ВРАГА =====

def _draw_enemy_card(game):
    card_w = 340
    card_h = 480
    card_x = WIDTH - card_w - 40
    card_y = (HEIGHT - card_h) // 2 - 20
    card_rect = pygame.Rect(card_x, card_y, card_w, card_h)

    enemy_name = game.current_enemy.replace('_', ' ').upper()
    _draw_card(game, card_rect, enemy_name, is_enemy=True)

    sprite_y = card_y + 55
    sprite_x = card_x + card_w // 2 - game.enemy_size // 2

    offset_x, offset_y, angle = 0, 0, 0
    if getattr(game, 'enemy_attack_timer', 0) > 0:
        progress = 1 - (game.enemy_attack_timer / 15.0)
        offset_x = -int(40 * math.sin(progress * math.pi))
        angle = -15 * math.sin(progress * math.pi)
        game.enemy_attack_timer -= 1
    if getattr(game, 'enemy_hit_timer', 0) > 0:
        offset_x += random.randint(-5, 5)
        game.enemy_hit_timer -= 1

    if game.enemy_sprite:
        rotated = pygame.transform.rotozoom(game.enemy_sprite, angle, 1.0)
        rect = rotated.get_rect(center=(sprite_x + game.enemy_size // 2 + offset_x,
                                        sprite_y + game.enemy_size // 2 + offset_y))
        game.screen.blit(rotated, rect)

    # ===== КОРОНА ДЛЯ БОССОВ И МИНИ-БОССОВ =====
    особенности = game.enemy_data.get("особенности", {})
    if особенности.get("босс") or особенности.get("мини_босс"):
        crown_y = sprite_y - 60
        _draw_crown(game.screen, card_x + card_w // 2, crown_y, size=28, color=GOLD)

    hp_y = sprite_y + game.enemy_size + 15
    draw_health_bar(game, card_x + 25, hp_y, card_w - 50, 24,
                    game.enemy_health, game.enemy_data["здоровье"])

    # ===== СТАТУСЫ ПОД HP-БАРОМ =====
    _draw_enemy_statuses(game, card_x, hp_y + 30, card_w)

    stats_y = hp_y + 70
    if "сила" in game.enemy_data:
        s = game.font_small.render(f"СИЛА: {game.enemy_data['сила']}", True, BLOOD_RED)
        game.screen.blit(s, (card_x + 25, stats_y))
        stats_y += 22

    if "награда" in game.enemy_data:
        награда = game.enemy_data["награда"]
        if isinstance(награда, (list, tuple)) and len(награда) >= 2:
            if isinstance(награда[0], (list, tuple)):
                items_str = ", ".join(str(x) for x in награда[0])
            else:
                items_str = str(награда[0])

            reward_exp = награда[1]

            full_reward_str = f"НАГРАДА: {items_str} (+{reward_exp} опыта)"
            reward_lines = разбить_текст_на_строки(full_reward_str, card_w - 50, game.font_small)

            for i, line in enumerate(reward_lines[:2]):
                color = GOLD if i == 0 else HEALTH_YELLOW
                r = game.font_small.render(line, True, color)
                game.screen.blit(r, (card_x + 25, stats_y + i * 20))

            stats_y += len(reward_lines[:2]) * 20 + 5

    редкий_дроп = game.enemy_data.get("редкий_дроп", [])
    шанс_редкого = game.enemy_data.get("шанс_редкого_дропа", 0)

    if шанс_редкого == 0 and "особенности" in game.enemy_data:
        шанс_редкого = game.enemy_data["особенности"].get("шанс_редкого_дропа", 0)

    if редкий_дроп:
        if isinstance(редкий_дроп, (list, tuple)):
            rare_items_str = ", ".join(str(x) for x in редкий_дроп)
        else:
            rare_items_str = str(редкий_дроп)

        full_rare_str = f"РЕДКИЙ ДРОП: {rare_items_str}"
        if шанс_редкого > 0:
            full_rare_str += f" ({шанс_редкого}%)"

        rare_lines = разбить_текст_на_строки(full_rare_str, card_w - 50, game.font_small)[:2]

        for i, line in enumerate(rare_lines):
            r = game.font_small.render(line, True, (255, 80, 80))
            game.screen.blit(r, (card_x + 25, stats_y + i * 20))

        stats_y += len(rare_lines[:2]) * 20 + 5

    desc = game.enemy_data.get("описание", "")
    if desc:
        lines = разбить_текст_на_строки(desc, card_w - 50, game.font_small)[:4]
        for i, line in enumerate(lines):
            t = game.font_small.render(line, True, (200, 200, 180))
            game.screen.blit(t, (card_x + 25, stats_y + 10 + i * 20))


# ===== ЛОГ БОЯ =====

def _draw_battle_log(game):
    log_w = 400
    log_h = 120
    log_x = WIDTH // 2 - log_w // 2
    log_y = HEIGHT - 330
    log_rect = pygame.Rect(log_x, log_y, log_w, log_h)

    _draw_panel_bg(game.screen, log_rect, bg=(10, 10, 20, 230))

    current_round = getattr(game.battle, 'round_number', 0)
    _draw_panel_title(game.screen, log_rect, f"ХОД БОЯ (Раунд {current_round})", game.font_small)

    messages = game.battle_log[-6:] if game.battle_log else []
    for i, msg in enumerate(messages):
        color = WHITE
        if "РАУНД" in msg or "Нападает" in msg:
            color = GOLD
        elif "=" * 3 in msg:
            color = (80, 80, 80)
        elif "КРИТИЧЕСКИЙ" in msg:
            color = (255, 215, 0)
        elif "урон" in msg.lower() or "Получено" in msg:
            color = BLOOD_RED
        elif "Вампиризм" in msg or "уклонился" in msg:
            color = HEALTH_GREEN
        elif "КОНТРАТАКА" in msg:
            color = (255, 150, 50)

        t = game.font_small.render(msg, True, color)
        game.screen.blit(t, (log_x + 20, log_y + 45 + i * 18))


# ===== ПАНЕЛЬ ДЕЙСТВИЙ =====

def _draw_action_panel(game):
    panel_w = 400
    panel_h = 80
    panel_x = WIDTH // 2 - panel_w // 2
    panel_y = HEIGHT - 200
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel_bg(game.screen, panel_rect, bg=(20, 22, 40, 230))

    game.battle_buttons = []
    mouse_pos = pygame.mouse.get_pos()

    def draw_btn(rect, text, is_flee=False, sound_key=None):
        hover = rect.collidepoint(mouse_pos)
        if sound_key is not None:
            _hover_sound(game, sound_key, hover)

        shadow = rect.move(0, 2)
        pygame.draw.rect(game.screen, (0, 0, 0, 100), shadow, border_radius=6)

        if hover:
            bg, border, txt_color = GOLD, (255, 230, 140), BLACK
        elif is_flee:
            bg, border, txt_color = (60, 20, 20), BLOOD_RED, (255, 200, 200)
        else:
            bg, border, txt_color = DARK_RED, GOLD, WHITE

        pygame.draw.rect(game.screen, bg, rect, border_radius=6)
        pygame.draw.rect(game.screen, border, rect, 2, border_radius=6)

        t = game.font_medium.render(text, True, txt_color)
        game.screen.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))

    attack_rect = pygame.Rect(panel_x + 40, panel_y + 15, 140, 50)
    flee_rect = pygame.Rect(panel_x + panel_w - 180, panel_y + 15, 140, 50)

    draw_btn(attack_rect, "АТАКА", sound_key=("battle_attack",))
    draw_btn(flee_rect, "ПОБЕГ", is_flee=True, sound_key=("battle_flee",))

    game.battle_buttons.append(("attack", attack_rect))
    game.battle_buttons.append(("flee", flee_rect))


# ===== НАВЫКИ =====

def draw_skill_buttons(game):
    активные_навыки = []
    for skill_id in game.игрок.get("выученные_навыки", []):
        skill = SkillLoader.get_skill_by_id(game.skills_data, skill_id)
        if skill and skill.get("тип") == "активный":
            активные_навыки.append(skill)

    if not активные_навыки:
        game.battle_skill_buttons = []
        return

    slot_size = 64
    spacing = 10
    max_slots = min(len(активные_навыки), 8)
    panel_w = max_slots * (slot_size + spacing) + 10
    panel_h = slot_size + 50

    panel_x = 40
    panel_y = HEIGHT - panel_h - 30
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel_bg(game.screen, panel_rect, bg=(20, 20, 40, 230))
    _draw_panel_title(game.screen, panel_rect, "НАВЫКИ", game.font_small)

    game.battle_skill_buttons = []
    mouse_pos = pygame.mouse.get_pos()

    for i, skill in enumerate(активные_навыки[:max_slots]):
        x = panel_x + 10 + i * (slot_size + spacing)
        y = panel_y + 40
        slot_rect = pygame.Rect(x, y, slot_size, slot_size)

        skill_id = skill.get("id", "")
        стоимость = skill.get("стоимость_маны", 0)
        маны_хватает = game.игрок.get("мана", 0) >= стоимость

        кд_текущий = game.battle.skill_cooldowns.get(skill_id, 0) if hasattr(game.battle, 'skill_cooldowns') else 0
        на_кд = кд_текущий > 0

        доступен = маны_хватает and not на_кд
        hover = slot_rect.collidepoint(mouse_pos) and доступен
        _hover_sound(game, ("battle_skill", skill_id), hover)

        if на_кд:
            bg = (30, 30, 45)
            border = (80, 80, 80)
        elif маны_хватает:
            bg = (40, 45, 70) if not hover else (60, 65, 95)
            border = GOLD
        else:
            bg = (35, 35, 45)
            border = (80, 80, 80)

        pygame.draw.rect(game.screen, bg, slot_rect, border_radius=6)
        pygame.draw.rect(game.screen, border, slot_rect, 2, border_radius=6)

        if skill_id in game.skill_icons_cache:
            icon = game.skill_icons_cache[skill_id]
        else:
            skill_type = skill.get("эффект", "damage")
            icon = _create_skill_icon_1(skill_type)
            icon = pygame.transform.scale(icon, (slot_size - 16, slot_size - 16))

        if на_кд:
            icon = icon.copy()
            icon.set_alpha(80)

        game.screen.blit(icon, (x + 8, y + 8))

        num = game.font_tiny.render(str(i + 1), True, GOLD if доступен else GRAY)
        game.screen.blit(num, (x + 4, y + 2))

        if на_кд:
            overlay = pygame.Surface((slot_size, slot_size), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            game.screen.blit(overlay, (x, y))

            кд_текст = game.font_medium.render(str(кд_текущий), True, (255, 200, 80))
            game.screen.blit(кд_текст, (x + slot_size // 2 - кд_текст.get_width() // 2,
                                        y + slot_size // 2 - кд_текст.get_height() // 2))

        if стоимость > 0:
            mp_color = (100, 200, 255) if маны_хватает else GRAY
            mp = game.font_tiny.render(f"MP{стоимость}", True, mp_color)
            game.screen.blit(mp, (x + slot_size // 2 - mp.get_width() // 2, y + slot_size - 14))

        if slot_rect.collidepoint(mouse_pos):
            tip_text = skill["название"]
            if на_кд:
                tip_text += f" (КД: {кд_текущий})"
            tip = game.font_small.render(tip_text, True, WHITE)
            tip_bg = pygame.Surface((tip.get_width() + 16, 26), pygame.SRCALPHA)
            tip_bg.fill((10, 10, 20, 240))
            pygame.draw.rect(tip_bg, GOLD, tip_bg.get_rect(), 1, border_radius=4)
            tx = x + slot_size // 2 - tip.get_width() // 2
            ty = y - 32
            game.screen.blit(tip_bg, (tx - 8, ty - 2))
            game.screen.blit(tip, (tx, ty))

        game.battle_skill_buttons.append((skill_id, slot_rect))


# ===== ПОЯС =====

def _draw_belt_panel(game):
    пояс = game.игрок.get("пояс", [])
    slot_size = 64
    spacing = 10
    panel_w = 5 * (slot_size + spacing) + 10
    panel_h = slot_size + 50

    panel_x = WIDTH - panel_w - 40
    panel_y = HEIGHT - panel_h - 30
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    _draw_panel_bg(game.screen, panel_rect, bg=(20, 20, 40, 230))
    _draw_panel_title(game.screen, panel_rect, "ПОЯС", game.font_small)

    game.belt_slots = []
    mouse_pos = pygame.mouse.get_pos()

    for i in range(5):
        x = panel_x + 10 + i * (slot_size + spacing)
        y = panel_y + 40
        slot_rect = pygame.Rect(x, y, slot_size, slot_size)

        item = пояс[i] if i < len(пояс) else None
        if item:
            hover = slot_rect.collidepoint(mouse_pos)
            _hover_sound(game, ("battle_belt", i), hover)

            bg = (60, 65, 95) if hover else (40, 45, 70)
            pygame.draw.rect(game.screen, bg, slot_rect, border_radius=6)
            pygame.draw.rect(game.screen, GOLD, slot_rect, 2, border_radius=6)

            if item in game.item_icons:
                icon = pygame.transform.scale(game.item_icons[item], (slot_size - 12, slot_size - 12))
                game.screen.blit(icon, (x + 6, y + 6))
            else:
                n = game.font_tiny.render(item[:8], True, WHITE)
                game.screen.blit(n, (x + slot_size // 2 - n.get_width() // 2, y + slot_size // 2 - 6))

            num = game.font_tiny.render(str(i + 1), True, GOLD)
            game.screen.blit(num, (x + 4, y + 2))

            game.belt_slots.append((i, slot_rect))

            if hover:
                tip = game.font_small.render(item, True, WHITE)
                tip_bg = pygame.Surface((tip.get_width() + 16, 26), pygame.SRCALPHA)
                tip_bg.fill((10, 10, 20, 240))
                pygame.draw.rect(tip_bg, GOLD, tip_bg.get_rect(), 1, border_radius=4)
                tx = x + slot_size // 2 - tip.get_width() // 2
                ty = y - 32
                game.screen.blit(tip_bg, (tx - 8, ty - 2))
                game.screen.blit(tip, (tx, ty))
        else:
            pygame.draw.rect(game.screen, (30, 30, 45), slot_rect, border_radius=6)
            pygame.draw.rect(game.screen, (60, 60, 80), slot_rect, 1, border_radius=6)
            num = game.font_tiny.render(str(i + 1), True, (60, 60, 70))
            game.screen.blit(num, (x + 4, y + 2))


def _create_skill_icon_1(skill_type):
    icon = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(icon, (30, 30, 50), (20, 20), 18)
    pygame.draw.circle(icon, GOLD, (20, 20), 18, 1)
    colors = {
        "damage": (255, 80, 80), "shield": (80, 80, 255),
        "lifesteal": (255, 50, 150), "stun": (255, 200, 50),
        "weaken": (50, 200, 255), "bleed": (200, 50, 50),
        "rage": (255, 100, 0),
    }
    color = colors.get(skill_type, (150, 150, 150))
    pygame.draw.circle(icon, color, (20, 20), 12)
    pygame.draw.circle(icon, (255, 255, 255), (20, 20), 12, 1)
    return icon