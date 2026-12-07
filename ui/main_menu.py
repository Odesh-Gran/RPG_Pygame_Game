import pygame
import os
import subprocess
import ctypes
from pyvidplayer2 import Video, VideoPlayer
from config import WIDTH, HEIGHT, GOLD, BLACK, WHITE, BLOOD_RED, FPS
from loaders import save_manager as сохранение
from ui.save_menus import show_load_menu
from systems import barriers as барьеры
from entities.player import создать_нового_игрока
from systems.inventory_system import InventorySystem
from systems.battle_system import BattleSystem
from ui.dialogs.exit_confirmation import show_exit_confirmation
from ui.screens.intro import show_intro
from ui.screens.class_selection import show_class_selection
from ui.widgets import show_message


def _stop_video_safely(video_player):
    if video_player:
        try:
            video_player.stop()
            video_player.close()
        except:
            pass


def show_main_menu(game):
    print("🟢 show_main_menu запущена")
    game.music.переключить_плейлист("меню", game.игра_загружена)
    барьеры.сбросить_открытые_барьеры()

    # ===== СКРЫВАЕМ ФОНОВЫЕ ПРОЦЕССЫ WINDOWS =====
    try:
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE

        _original_popen = subprocess.Popen

        def _hidden_popen(*args, **kwargs):
            if 'startupinfo' not in kwargs:
                kwargs['startupinfo'] = startupinfo
            return _original_popen(*args, **kwargs)

        subprocess.Popen = _hidden_popen
    except Exception:
        pass
    # ==============================================

    # ===== ЗАГРУЗКА ВИДЕО =====
    video_path = "assets/videos/menu_bg.mp4"
    video_player = None

    # Создаем поверхность под оригинальный размер видео (768x768)
    video_surf = pygame.Surface((768, 768))

    try:
        if os.path.exists(video_path):
            raw_video = Video(video_path)
            video_player = VideoPlayer(raw_video, (0, 0, 768, 768), loop=True)

            # ПРОГРЕВ: Принудительно обновляем видео и ждем 100 мс,
            # чтобы ffmpeg успел запустить фоновый процесс без мигания
            video_player.update()
            pygame.time.wait(100)
            print("✅ Видео-фон загружено и прогрето")
        else:
            print(f"⚠️ Видео {video_path} не найдено!")
    except Exception as e:
        print(f"❌ Ошибка загрузки видео: {e}")

    # ===== КНОПКИ =====
    btn_w, btn_h = 340, 64
    btn_gap = 18
    total_height = btn_h * 4 + btn_gap * 3
    center_x = WIDTH - btn_w - 80
    start_y = HEIGHT // 2 - total_height // 2 + 40

    new_rect = pygame.Rect(center_x, start_y, btn_w, btn_h)
    load_rect = pygame.Rect(center_x, start_y + btn_h + btn_gap, btn_w, btn_h)
    logout_rect = pygame.Rect(center_x, start_y + (btn_h + btn_gap) * 2, btn_w, btn_h)
    exit_rect = pygame.Rect(center_x, start_y + (btn_h + btn_gap) * 3, btn_w, btn_h)

    def draw_btn(rect, text, hover, danger=False):
        shadow = rect.move(0, 3)
        pygame.draw.rect(game.screen, (0, 0, 0, 120), shadow, border_radius=8)
        if hover:
            bg, border, txt_color = GOLD, (255, 230, 140), BLACK
        elif danger:
            bg, border, txt_color = (60, 20, 20), BLOOD_RED, (255, 200, 200)
        else:
            bg, border, txt_color = (30, 30, 50), GOLD, WHITE
        pygame.draw.rect(game.screen, bg, rect, border_radius=8)
        pygame.draw.rect(game.screen, border, rect, 2, border_radius=8)
        label = game.font_medium.render(text, True, txt_color)
        game.screen.blit(label, (rect.centerx - label.get_width() // 2,
                                 rect.centery - label.get_height() // 2))

    menu_active = True
    user32 = ctypes.windll.user32
    music_paused = False  # Флаг для паузы музыки в меню

    while menu_active:
        # ===== ПРОВЕРКА АКТИВНОСТИ ОКНА =====
        active_window = user32.GetForegroundWindow()
        game_window = pygame.display.get_wm_info().get('window', 0)
        is_window_active = (active_window == game_window)

        # ===== ПАУЗА МУЗЫКИ =====
        if not is_window_active:
            if not music_paused:
                pygame.mixer.music.pause()
                music_paused = True
        else:
            if music_paused:
                pygame.mixer.music.unpause()
                music_paused = False

        # ===== ОТРИСОВКА ВИДЕО =====
        if video_player:
            if is_window_active:
                # Окно активно — обновляем и рисуем видео
                video_player.update()
                video_player.draw(video_surf)
                scaled_video = pygame.transform.scale(video_surf, (WIDTH, HEIGHT))
                game.screen.blit(scaled_video, (0, 0))
            else:
                # Окно свернуто — не обновляем видео (оно замирает)
                scaled_video = pygame.transform.scale(video_surf, (WIDTH, HEIGHT))
                game.screen.blit(scaled_video, (0, 0))
        else:
            game.screen.fill(BLACK)

        # Затемнение
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        game.screen.blit(overlay, (0, 0))

        # Заголовок и кнопки
        title = game.font_large.render("CASTLE SURVIVAL", True, GOLD)
        title_x = center_x + (btn_w // 2) - (title.get_width() // 2)
        game.screen.blit(title, (title_x, start_y - 100))

        mouse_pos = pygame.mouse.get_pos()
        draw_btn(new_rect, "НОВАЯ ИГРА", new_rect.collidepoint(mouse_pos))
        draw_btn(load_rect, "ЗАГРУЗИТЬ ИГРУ", load_rect.collidepoint(mouse_pos))
        draw_btn(logout_rect, "СМЕНИТЬ АККАУНТ", logout_rect.collidepoint(mouse_pos), danger=True)
        draw_btn(exit_rect, "ВЫХОД", exit_rect.collidepoint(mouse_pos), danger=True)

        pygame.display.flip()

        # События
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _stop_video_safely(video_player)
                return None

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if new_rect.collidepoint(mouse_pos):
                    print("🆕 НАЧАТЬ НОВУЮ ИГРУ")
                    _stop_video_safely(video_player)
                    game.music.остановить_музыку()
                    pygame.mixer.stop()

                    game.игрок = создать_нового_игрока()
                    game.inventory = InventorySystem(game.игрок, game.item_icons)
                    game.battle = BattleSystem(game.игрок, game)
                    game.игра_загружена = True

                    if not show_intro(game):
                        return None

                    выбранный_класс = show_class_selection(game)
                    if выбранный_класс:
                        game.apply_class(выбранный_класс)
                        game.quest_system.добавить_квест(game.игрок, "основной_начало")
                        if game.music.есть_музыка(game.текущая_локация):
                            game.music.переключить_плейлист(game.текущая_локация, game.игра_загружена)
                        else:
                            game.music.остановить_музыку()
                        return True
                    else:
                        return None

                elif load_rect.collidepoint(mouse_pos):
                    print("📂 ПРОДОЛЖИТЬ ИГРУ")
                    saves_info = сохранение.list_saves()
                    if not saves_info:
                        show_message(game, "Нет сохранений!", duration=60)
                        continue

                    selected_slot = show_load_menu(game)
                    if selected_slot:
                        загруженный_игрок, загруженная_локация, chest_inventory = сохранение.загрузить_игру(
                            selected_slot)
                        if загруженный_игрок:
                            _stop_video_safely(video_player)
                            game.music.остановить_музыку()
                            pygame.mixer.stop()
                            game.игрок.update(загруженный_игрок)
                            game.текущая_локация = загруженная_локация
                            game.chest_inventory = chest_inventory
                            game.игра_загружена = True

                            if game.music.есть_музыка(game.текущая_локация):
                                game.music.переключить_плейлист(game.текущая_локация, game.игра_загружена)
                            else:
                                game.music.остановить_музыку()

                            if not game.игрок.get("активные_квесты") and not game.игрок.get("завершенные_квесты"):
                                game.quest_system.добавить_квест(game.игрок, "основной_начало")

                            game._пересчитать_пассивные_бонусы()
                            game.inventory.update_max_health()
                            return True
                    continue

                elif logout_rect.collidepoint(mouse_pos):
                    print("🔓 ВЫЙТИ ИЗ АККАУНТА")
                    if show_exit_confirmation(game):
                        _stop_video_safely(video_player)
                        game.music.остановить_музыку()
                        pygame.mixer.stop()
                        if hasattr(game, 'api') and game.api is not None:
                            try:
                                if hasattr(game.api, 'token_file') and os.path.exists(game.api.token_file):
                                    os.remove(game.api.token_file)
                            except OSError as e:
                                print(f"⚠️ Не удалось удалить токен: {e}")
                            game.api.token = None
                        return "logout"

                elif exit_rect.collidepoint(mouse_pos):
                    print("🚪 ВЫХОД ИЗ ИГРЫ")
                    if show_exit_confirmation(game):
                        _stop_video_safely(video_player)
                        game.music.остановить_музыку()
                        pygame.mixer.stop()
                        return None

        game.clock.tick(FPS)

    _stop_video_safely(video_player)
    return None