import pygame
import random

class SoundManager:
    def __init__(self):
        self.sounds = {}
        pygame.mixer.init()

    def load(self, name, path):
        try:
            self.sounds[name] = pygame.mixer.Sound(path)
        except Exception as e:
            print(f"⚠️ Ошибка загрузки звука {name}: {e}")

    def play(self, name):
        if name in self.sounds:
            # Небольшое рандомное изменение высоты тона (чтобы звуки не приедались)
            # В Pygame нет прямого питча, но можно менять громкость
            sound = self.sounds[name]
            sound.set_volume(random.uniform(0.6, 0.9))
            sound.play()