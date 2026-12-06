import math
import random
import pygame
from config import WIDTH, HEIGHT, GOLD, BLOOD_RED

# ===== КОНСТАНТЫ АНИМАЦИИ =====
BATTLE_ANIM_DURATION = 60  # кадров (1 секунда при 60 FPS)


def start_battle_animation(game):
    """Запускает анимацию начала боя."""
    game.battle_start_animation = True
    game.battle_start_timer = BATTLE_ANIM_DURATION
    game.battle_start_alpha = 0
    game.battle_start_scale = 0.3

    # Предгенерируем "звёзды" и "осколки", чтобы они не прыгали каждый кадр
    game.battle_sparks = [
        {
            "angle": random.uniform(0, math.tau),
            "dist": random.uniform(100, 500),
            "speed": random.uniform(2.0, 6.0),
            "size": random.randint(2, 5),
            "color": random.choice([(255, 255, 200), (255, 215, 0), (255, 140, 0)]),
        }
        for _ in range(40)
    ]
    print("🎬 Анимация начала боя запущена!")


def update_battle_animation(game):
    if not game.battle_start_animation:
        return

    game.battle_start_timer -= 1
    progress = 1 - (game.battle_start_timer / BATTLE_ANIM_DURATION)

    # === ФАЗЫ ===
    # 0.0 - 0.1 — белая вспышка
    # 0.1 - 0.25 — вспышка гаснет
    # 0.1 - 0.6 — текст «БОЙ!» появляется с отскоком
    # 0.6 - 1.0 — всё затухает

    if progress < 0.1:
        # Резкая вспышка
        game.battle_start_alpha = int(255 * (progress / 0.1))
        game.battle_start_scale = 0.5 + progress * 5
    elif progress < 0.25:
        # Спад вспышки
        phase = (progress - 0.1) / 0.15
        game.battle_start_alpha = int(255 * (1 - phase * 0.7))
        game.battle_start_scale = 1.0 + phase * 0.3
    elif progress < 0.6:
        # Текст на месте
        game.battle_start_alpha = int(255 * 0.8)
        # Небольшое "дыхание"
        game.battle_start_scale = 1.0 + math.sin(progress * 20) * 0.03
    else:
        # Плавное затухание
        phase = (progress - 0.6) / 0.4
        game.battle_start_alpha = int(255 * 0.8 * (1 - phase))
        game.battle_start_scale = 1.0 + phase * 0.15

    if game.battle_start_timer <= 0:
        game.battle_start_animation = False
        game.battle_start_alpha = 0
        print("✨ Анимация начала боя завершена!")


def draw_battle_start_animation(game):
    if not game.battle_start_animation:
        return

    screen = game.screen
    progress = 1 - (game.battle_start_timer / BATTLE_ANIM_DURATION)
    center_x, center_y = WIDTH // 2, HEIGHT // 2

    # ===== СЛОЙ 1: БЕЛАЯ ВСПЫШКА (0.0 - 0.15) =====
    if progress < 0.15:
        flash_alpha = int(255 * (1 - progress / 0.15))
        flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        flash_surf.fill((255, 255, 255, flash_alpha))
        screen.blit(flash_surf, (0, 0))

    # ===== СЛОЙ 2: РАСХОДЯЩИЕСЯ КОЛЬЦА (0.05 - 0.6) =====
    if 0.05 < progress < 0.6:
        rings_alpha = game.battle_start_alpha
        for ring_idx in range(3):
            ring_phase = (progress - 0.05 - ring_idx * 0.08) / 0.3
            if 0 < ring_phase < 1:
                radius = int(80 + 400 * ring_phase)
                alpha = int(200 * (1 - ring_phase))
                if alpha > 0:
                    ring_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    pygame.draw.circle(
                        ring_surf, (255, 215, 0, alpha),
                        (center_x, center_y), radius,
                        width=max(2, int(8 * (1 - ring_phase)))
                    )
                    screen.blit(ring_surf, (0, 0))

    # ===== СЛОЙ 3: РАЗЛЕТАЮЩИЕСЯ ИСКРЫ (0.1 - 0.7) =====
    if 0.1 < progress < 0.7 and hasattr(game, "battle_sparks"):
        spark_phase = (progress - 0.1) / 0.6
        for spark in game.battle_sparks:
            dist = spark["dist"] * spark_phase * spark["speed"] * 0.3
            x = center_x + math.cos(spark["angle"]) * dist
            y = center_y + math.sin(spark["angle"]) * dist
            alpha = int(255 * (1 - spark_phase))
            size = max(1, int(spark["size"] * (1 - spark_phase * 0.5)))

            if 0 <= x <= WIDTH and 0 <= y <= HEIGHT and alpha > 0:
                spark_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(spark_surf, (*spark["color"], alpha), (size, size), size)
                screen.blit(spark_surf, (x - size, y - size))

    # ===== СЛОЙ 4: ТЕКСТ "БОЙ!" С ОТСКОКОМ (0.05 - 0.7) =====
    if 0.05 < progress < 0.7 and game.battle_start_alpha > 0:
        # Расчёт масштаба с отскоком
        if progress < 0.15:
            # Появление из 0
            scale_t = (progress - 0.05) / 0.1
            scale = 0.3 + scale_t * 1.3  # перелёт
        elif progress < 0.25:
            # Отскок назад
            scale_t = (progress - 0.15) / 0.1
            scale = 1.6 - scale_t * 0.6  # 1.6 -> 1.0
        else:
            # Дыхание
            scale = 1.0 + math.sin((progress - 0.25) * 15) * 0.02

        font_size = int(120 * scale)
        if font_size > 0:
            try:
                battle_font = pygame.font.Font(None, font_size)
            except Exception:
                battle_font = game.font_large

            text = battle_font.render("БОЙ!", True, GOLD)

            # Тёмная обводка (тень)
            for offx, offy in [(-4, -4), (4, -4), (-4, 4), (4, 4), (0, 6)]:
                shadow = battle_font.render("БОЙ!", True, (40, 10, 0))
                shadow_rect = shadow.get_rect(center=(center_x + offx, center_y + offy))
                screen.blit(shadow, shadow_rect)

            # Сам текст
            text_rect = text.get_rect(center=(center_x, center_y))
            text_surf = pygame.Surface(text_rect.size, pygame.SRCALPHA)
            text_surf.blit(text, (0, 0))
            text_surf.set_alpha(game.battle_start_alpha)
            screen.blit(text_surf, text_rect)

    # ===== СЛОЙ 5: ЛЁГКАЯ ТРЯСКА ЭКРАНА (0.1 - 0.3) =====
    if 0.1 < progress < 0.3:
        shake_phase = (progress - 0.1) / 0.2
        shake_amp = int(8 * (1 - shake_phase))
        if shake_amp > 0:
            # Берём кусок экрана и сдвигаем
            shake_offset_x = random.randint(-shake_amp, shake_amp)
            shake_offset_y = random.randint(-shake_amp, shake_amp)
            screen_scroll = screen.copy()
            screen.fill((0, 0, 0))
            screen.blit(screen_scroll, (shake_offset_x, shake_offset_y))

    # ===== СЛОЙ 6: ВИНЬЕТКА (0.5 - 1.0) =====
    if progress > 0.5:
        vignette_alpha = int(150 * ((progress - 0.5) / 0.5))
        vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        # Затемняем края
        max_dist = math.hypot(WIDTH // 2, HEIGHT // 2)
        for i in range(20):
            radius = int((max_dist / 20) * i)
            alpha = int(vignette_alpha * (1 - i / 20))
            pygame.draw.circle(vignette, (0, 0, 0, alpha), (WIDTH // 2, HEIGHT // 2), radius)
        screen.blit(vignette, (0, 0))