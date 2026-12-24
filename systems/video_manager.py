import os
from pyvidplayer2 import Video


class VideoManager:
    def __init__(self):
        self.transition_video = None
        self.next_location = None
        self.video_transition_active = False

    def _safe_stop_music(self, game):
        """Безопасно останавливает музыку, если объект music доступен."""
        try:
            if getattr(game, 'music', None) is not None:
                game.music.остановить_музыку()
        except Exception as e:
            print(f"Ошибка остановки музыки: {e}")

    def _safe_switch_music(self, game):
        """Безопасно переключает плейлист под текущую локацию."""
        try:
            if getattr(game, 'music', None) is None:
                return
            локация = getattr(game, 'текущая_локация', None)
            if локация and локация != "меню" and game.music.есть_музыка(локация):
                game.music.переключить_плейлист(локация, getattr(game, 'игра_загружена', False))
            else:
                game.music.остановить_музыку()
        except Exception as e:
            print(f"Ошибка переключения музыки: {e}")

    def _close_video(self):
        """Закрывает текущее видео, если оно есть."""
        if self.transition_video is not None:
            try:
                self.transition_video.close()
            except Exception as e:
                print(f"Ошибка закрытия видео: {e}")
            self.transition_video = None
        self.video_transition_active = False

    def play_transition_video(self, game, video_path, target_location):
        """Запускает видео-переход. game передается для доступа к музыке, режиму и т.д."""
        try:
            print(f"play_transition_video: {video_path} -> {target_location}")
            self._safe_stop_music(game)

            print(f"Загрузка видео: {video_path}")
            self.transition_video = Video(video_path)
            self.transition_video.play()
            self.next_location = target_location
            self.video_transition_active = True
            game.режим = "видео_переход"
            print(f"Видео воспроизводится, переход к {target_location}")
            print(f"РЕЖИМ УСТАНОВЛЕН: {game.режим}")
        except Exception as e:
            print(f"Ошибка загрузки видео: {e}")
            self._close_video()
            self.next_location = target_location
            game.текущая_локация = target_location
            game.show_description = True
            game.description_timer = 0
            game.режим = "игра"
            self._safe_switch_music(game)

    def update_transition_video(self, game):
        """Обновляет состояние видео-перехода. Вызывается из игрового цикла."""
        if game.режим != "видео_переход":
            return

        if self.transition_video is None:
            game.режим = "игра"
            return

        if not self.transition_video.active:
            print("Видео завершено, обновляем квесты...")
            game.текущая_локация = self.next_location
            game.show_description = True
            game.description_timer = 0

            from systems import time_system as время
            время.пройти_время(5)

            self._close_video()
            game.режим = "игра"

            if hasattr(game, 'quest_system') and hasattr(game, 'игрок'):
                inv = getattr(game, 'inventory', None)
                print(f"   Текущая локация: {game.текущая_локация}")

                # ===== ОСНОВНЫЕ КВЕСТЫ (посетить) =====
                print(f"   Вызываем обновить_прогресс(посетить, {game.текущая_локация})")
                завершенные_основные = game.quest_system.обновить_прогресс(
                    game.игрок,
                    "посетить",
                    game.текущая_локация,
                    inventory=inv,
                )
                print(f"   Основные завершены: {завершенные_основные}")
                if завершенные_основные:
                    for квест_id in завершенные_основные:
                        квест = game.quest_system.получить_квест(квест_id)
                        if квест:
                            game.add_to_log(f"Квест выполнен: {квест['название']}")

                # ===== ЕЖЕДНЕВНЫЕ КВЕСТЫ (посетить) =====
                if "ежедневные_квесты" in game.игрок:
                    print(f"   Вызываем обновить_ежедневный_прогресс(посетить, {game.текущая_локация})")
                    завершенные = game.quest_system.обновить_ежедневный_прогресс(
                        game.игрок,
                        "посетить",
                        game.текущая_локация,
                        inventory=inv,
                    )
                    print(f"   Ежедневные завершены: {завершенные}")
                    if завершенные:
                        for квест_id in завершенные:
                            for q in game.quest_system.ежедневные_квесты:
                                if q.get("id") == квест_id:
                                    game.add_to_log(f"Ежедневный квест выполнен: {q['название']}")
                                    break
                else:
                    print("   Нет ежедневные_квесты в игроке!")
            else:
                print("   Нет quest_system или игрока!")

            self._safe_switch_music(game)
            print(f"Видео-переход завершён: {game.текущая_локация}")
            return

        try:
            self.transition_video.draw(game.screen, (0, 0), force_draw=True)
        except Exception as e:
            print(f"Ошибка отрисовки видео: {e}")
            self._close_video()
            self.next_location = game.текущая_локация
            game.режим = "игра"
            self._safe_switch_music(game)