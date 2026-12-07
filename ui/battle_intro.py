import pygame
import math
import random
from config import WIDTH, HEIGHT, GOLD

BATTLE_ANIM_DURATION = 60


def start_battle_animation(game):
    game.battle_start_animation = True
    game.battle_start_timer = BATTLE_ANIM_DURATION
    game.battle_start_alpha = 0
    game.battle_start_scale = 0.3

    # 1. КЭШИРУЕМ ШРИФТ
    try:
        game.battle_font = pygame.font.Font(None, 120)
        game.battle_font_shadow = pygame.font.Font(None, 120)
        game.battle_text = game.battle_font.render("БОЙ!", True, GOLD)
        game.battle_text_shadow = game.battle_font_shadow.render("БОЙ!", True, (40, 10, 0))
    except:
        game.battle_font = game.font_large
        game.battle_text = game.font_large.render("БОЙ!", True, GOLD)
        game.battle_text_shadow = game.font_large.render("БОЙ!", True, (40, 10, 0))

    # 2. КЭШИРУЕМ ИСКРЫ (создаем поверхность для каждой искры один раз)
    game.battle_sparks = []
    for _ in range(40):
        size = random.randint(2, 6)
        color = random.choice([(255, 255, 200), (255, 215, 0), (255, 140, 0)])
        surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (size, size), size)

        game.battle_sparks.append({
            "angle": random.uniform(0, math.tau),
            "dist": random.uniform(100, 500),
            "speed": random.uniform(2.0, 6.0),
            "surf": surf,
            "size": size
        })

    # 3. КЭШИРУЕМ КОЛЬЦА (создаем 3 заготовки разного размера)
    game.battle_rings = []
    for i in range(3):
        radius = 300
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 215, 0), (radius, radius), radius, width=8)
        game.battle_rings.append(surf)

    print("🎬 Анимация начала боя запущена (оптимизировано)!")


def update_battle_animation(game):
    if not getattr(game, 'battle_start_animation', False):
        return

    game.battle_start_timer -= 1
    progress = 1 - (game.battle_start_timer / BATTLE_ANIM_DURATION)

    if progress < 0.1:
        game.battle_start_alpha = int(255 * (progress / 0.1))
        game.battle_start_scale = 0.5 + progress * 5
    elif progress < 0.25:
        phase = (progress - 0.1) / 0.15
        game.battle_start_alpha = int(255 * (1 - phase * 0.7))
        game.battle_start_scale = 1.0 + phase * 0.3
    elif progress < 0.6:
        game.battle_start_alpha = int(255 * 0.8)
        game.battle_start_scale = 1.0 + math.sin(progress * 20) * 0.03
    else:
        phase = (progress - 0.6) / 0.4
        game.battle_start_alpha = int(255 * 0.8 * (1 - phase))
        game.battle_start_scale = 1.0 + phase * 0.15

    if game.battle_start_timer <= 0:
        game.battle_start_animation = False


def draw_battle_start_animation(game):
    if not getattr(game, 'battle_start_animation', False):
        return

    screen = game.screen
    progress = 1 - (game.battle_start_timer / BATTLE_ANIM_DURATION)
    center_x, center_y = WIDTH // 2, HEIGHT // 2

    # 1. Вспышка
    if progress < 0.15:
        flash_alpha = int(255 * (1 - progress / 0.15))
        flash_surf = pygame.Surface((WIDTH, HEIGHT))
        flash_surf.fill((255, 255, 255))
        flash_surf.set_alpha(flash_alpha)
        screen.blit(flash_surf, (0, 0))

    # 2. Кольца (просто масштабируем и меняем прозрачность готовых поверхностей)
    if 0.05 < progress < 0.6:
        for ring_idx in range(3):
            ring_phase = (progress - 0.05 - ring_idx * 0.08) / 0.3
            if 0 < ring_phase < 1:
                scale = ring_phase * 2.0  # От 0 до 2
                alpha = int(200 * (1 - ring_phase))

                if alpha > 0 and scale > 0:
                    ring = game.battle_rings[ring_idx]
                    new_size = int(ring.get_width() * scale)
                    scaled_ring = pygame.transform.scale(ring, (new_size, new_size))
                    scaled_ring.set_alpha(alpha)
                    screen.blit(scaled_ring, (center_x - new_size // 2, center_y - new_size // 2))

    # 3. Искры (просто блитим готовые картинки)
    if 0.1 < progress < 0.7 and hasattr(game, "battle_sparks"):
        spark_phase = (progress - 0.1) / 0.6
        for spark in game.battle_sparks:
            dist = spark["dist"] * spark_phase * spark["speed"] * 0.3
            x = center_x + math.cos(spark["angle"]) * dist
            y = center_y + math.sin(spark["angle"]) * dist
            alpha = int(255 * (1 - spark_phase))

            if 0 <= x <= WIDTH and 0 <= y <= HEIGHT and alpha > 0:
                spark_surf = spark["surf"].copy()
                spark_surf.set_alpha(alpha)
                screen.blit(spark_surf, (x - spark["size"], y - spark["size"]))

    # 4. Текст (БОЙ!)
    if 0.05 < progress < 0.7 and game.battle_start_alpha > 0:
        if progress < 0.15:
            scale_t = (progress - 0.05) / 0.1
            scale = 0.3 + scale_t * 1.3
        elif progress < 0.25:
            scale_t = (progress - 0.15) / 0.1
            scale = 1.6 - scale_t * 0.6
        else:
            scale = 1.0 + math.sin((progress - 0.25) * 15) * 0.02

        if scale > 0:
            # Масштабируем уже готовый текст
            text = pygame.transform.smoothscale(game.battle_text, (int(game.battle_text.get_width() * scale),
                                                                   int(game.battle_text.get_height() * scale)))
            shadow = pygame.transform.smoothscale(game.battle_text_shadow,
                                                  (int(game.battle_text_shadow.get_width() * scale),
                                                   int(game.battle_text_shadow.get_height() * scale)))

            text_rect = text.get_rect(center=(center_x, center_y))

            # Тень
            shadow_surf = pygame.Surface(text_rect.size, pygame.SRCALPHA)
            shadow_surf.blit(shadow, (0, 0))
            shadow_surf.set_alpha(game.battle_start_alpha)

            for offx, offy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (0, 5)]:
                screen.blit(shadow_surf, (text_rect.x + offx, text_rect.y + offy))

            # Сам текст
            text_surf = pygame.Surface(text_rect.size, pygame.SRCALPHA)
            text_surf.blit(text, (0, 0))
            text_surf.set_alpha(game.battle_start_alpha)
            screen.blit(text_surf, text_rect)