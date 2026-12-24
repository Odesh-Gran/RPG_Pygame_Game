import pygame
from config import WIDTH, HEIGHT, BLACK, WHITE, GRAY, GOLD, FPS


def show_intro(game):
    """Показывает вступительную заставку с историей."""

    intro_text = [
        "Ты родился в маленькой деревне, где каждый день был похож на другой.",
        "Однажды ты решил, что достоин большего. Ты бросил всё и отправился в путь.",
        "Но мир оказался жесток. Тебя гнали из каждого селения.",
        "Ты стал изгоем.",
        "",
        "В тот вечер ты зашёл в таверну, чтобы согреться и забыться.",
        "Карты — твоё последнее утешение. Но удача отвернулась от тебя.",
        "Ты проиграл всё, что имел. А когда денег не осталось,",
        "разъярённые игроки решили отыграться на твоей шкуре.",
        "",
        "Ты бежал в ночь, не разбирая дороги, пока не наткнулся на старый замок.",
        "Дверь со скрипом открылась, и ты скользнул внутрь, захлопнув её за собой...",
        "",
        "Теперь ты здесь. В этом тёмном, забытом месте.",
        "Найди ли ты выход? Или останешься здесь навсегда?"
    ]

    # Кэшируем шрифт в game, чтобы не пересоздавать при повторном вызове
    if not hasattr(game, 'font_intro'):
        game.font_intro = pygame.font.Font(None, 30)
    font_intro = game.font_intro

    # Защита от отсутствующих шрифтов
    font_small = getattr(game, 'font_small', None) or font_intro
    font_tiny = getattr(game, 'font_tiny', None) or font_small

    line_height = 34

    total_lines = len(intro_text)
    total_height = total_lines * line_height
    y_start = HEIGHT // 2 - total_height // 2 - 20

    # ===== СОСТОЯНИЕ =====
    # "waiting" -> "typing" -> "done"
    state = "waiting"
    current_line_idx = 0
    char_idx = 0

    CHAR_DELAY = 30   # мс на символ
    LINE_DELAY = 300  # мс после строки
    EMPTY_DELAY = 150 # мс на пустую строку

    last_update = pygame.time.get_ticks()

    # ===== ГЛАВНЫЙ ЦИКЛ =====
    running = True
    while running:
        now = pygame.time.get_ticks()

        # --- ОБРАБОТКА СОБЫТИЙ ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if state == "waiting":
                    state = "typing"
                    last_update = now
                elif state == "typing":
                    state = "done"
                elif state == "done":
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "waiting":
                    state = "typing"
                    last_update = now
                elif state == "typing":
                    state = "done"
                elif state == "done":
                    running = False

        # --- ЛОГИКА ПЕЧАТИ ---
        if state == "typing":
            if current_line_idx < total_lines:
                line = intro_text[current_line_idx]

                if line == "":
                    if now - last_update > EMPTY_DELAY:
                        current_line_idx += 1
                        char_idx = 0
                        last_update = now
                else:
                    if char_idx < len(line):
                        if now - last_update > CHAR_DELAY:
                            char_idx += 1
                            last_update = now
                    else:
                        if now - last_update > LINE_DELAY:
                            current_line_idx += 1
                            char_idx = 0
                            last_update = now
            else:
                state = "done"

        # --- ОТРИСОВКА ---
        game.screen.fill((10, 10, 15))

        for i, line in enumerate(intro_text):
            if not line:
                continue

            y = y_start + i * line_height

            if state == "done":
                visible = line
            elif state == "typing":
                if i < current_line_idx:
                    visible = line
                elif i == current_line_idx:
                    visible = line[:char_idx]
                else:
                    continue
            else:
                continue

            if visible:
                text_surface = font_intro.render(visible, True, WHITE)
                game.screen.blit(
                    text_surface,
                    (WIDTH // 2 - text_surface.get_width() // 2, y)
                )

                if (
                    state == "typing"
                    and i == current_line_idx
                    and now % 500 < 250
                ):
                    cursor_x = WIDTH // 2 + text_surface.get_width() // 2 + 2
                    pygame.draw.line(
                        game.screen, WHITE,
                        (cursor_x, y + 5),
                        (cursor_x, y + line_height - 10),
                        2
                    )

        # --- ПОДСКАЗКИ ВНИЗУ ---
        if state == "waiting":
            hint = font_small.render(
                "Нажми любую клавишу, чтобы начать...", True, GRAY
            )
            game.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 50))
        elif state == "typing":
            hint = font_tiny.render(
                "Клик или клавиша — пропустить", True, (80, 80, 80)
            )
            game.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 30))
        elif state == "done":
            if now % 1000 < 500:
                hint = font_small.render(
                    "Нажми любую клавишу или кликни...", True, GRAY
                )
                game.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 40))

        pygame.display.flip()
        game.clock.tick(FPS)

    return True