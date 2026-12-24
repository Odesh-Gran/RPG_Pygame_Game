import pygame
import random


class SoundManager:
    def __init__(self):
        self.sounds = {}
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"Ошибка инициализации микшера: {e}")

    def load(self, name, path):
        try:
            self.sounds[name] = pygame.mixer.Sound(path)
        except Exception as e:
            print(f"Ошибка загрузки звука {name}: {e}")

    def play(self, name):
        if name in self.sounds:
            sound = self.sounds[name]
            sound.set_volume(random.uniform(0.6, 0.9))
            try:
                sound.play()
            except Exception as e:
                print(f"Ошибка воспроизведения {name}: {e}")