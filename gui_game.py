# ===== СТАНДАРТНЫЕ БИБЛИОТЕКИ =====
import sys
import os

from systems.sound_manager import SoundManager

# ===== ФИКС ДЛЯ PYINSTALLER =====
if getattr(sys, 'frozen', False):
    os.chdir(sys._MEIPASS)

# ===== СТОРОННИЕ БИБЛИОТЕКИ =====
from pyvidplayer2 import Video

# ===== КОНФИГУРАЦИЯ =====
from config import *

# ===== ИГРОВЫЕ СУЩНОСТИ =====
from entities.player import потратить_ресурсы, проверить_голод
from entities import locations as локации

# ===== ИГРОВЫЕ СИСТЕМЫ =====
from systems.battle_system import BattleSystem, handle_battle_click
from systems.inventory_system import InventorySystem
from systems.quest_system import QuestSystem
from systems import crafting as верстак
from systems import time_system as время
from systems.dungeon_controller import DungeonController
from systems.video_manager import VideoManager
from systems.audio import MusicManager
from systems.skills_system import upgrade_skill, learn_skill
from systems.loot_manager import close_loot_panel
from systems.rest_system import rest_in_hub
from systems.search_system import выполнить_обыск
from systems.log_flavor import фраза_отдых

# ===== ЗАГРУЗЧИКИ =====
from loaders.skill_loader import SkillLoader
from loaders.asset_loader import (
    load_close_icon, load_action_icons, load_backgrounds,
    load_item_icons,
)

# ===== UI: ДИАЛОГИ И ЭКРАНЫ =====
from ui.dialogs.exit_dialog import show_exit_dialog
from ui.main_menu import show_main_menu

# ===== UI: ПАНЕЛИ И ТРЕКЕРЫ =====
from ui.panels.loot_panel import draw_loot_panel
from ui.panels.search_bar import draw_search_bar, запустить_шкалу_обыска
from ui.panels.quests_panel import draw_quests
from ui.quest_tracker import draw_quest_tracker, draw_daily_quest_tracker
from ui.panels.log_panel import draw_log_panel

# ===== UI: ОСНОВНЫЕ ЭКРАНЫ И БОЙ =====
from ui.battle_ui import draw_battle
from ui.battle_intro import update_battle_animation, draw_battle_start_animation
from ui.map_ui import draw_map, handle_map_click
from ui.hud import draw_status, draw_location, draw_actions
from ui.chest_ui import draw_chest, handle_chest_click
from ui.trade_ui import draw_quest_trade_menu, handle_trade_click, draw_trade
from ui.save_menus import show_save_menu
from ui.crafting_ui import draw_craft, handle_craft_click
from ui.inventory_ui import draw_inventory, handle_inventory_click
from ui.skills_menu import draw_skills_menu

# ===== UI: ВИДЖЕТЫ И СПРАЙТЫ =====
from ui.sprites import load_player_sprite

# ===== КОНСТАНТЫ =====
EMOJI_FONT_PATH = "C:/Windows/Fonts/seguiemj.ttf"

# ===== ИНИЦИАЛИЗАЦИЯ =====
pygame.init()
pygame.mixer.init()

try:
    icon = pygame.image.load("assets/icon.png")
    pygame.display.set_icon(icon)
except Exception as e:
    print(f"Не удалось загрузить иконку окна: {e}")

fonts = get_fonts()
font_tiny = fonts["tiny"]
font_small = fonts["small"]
font_medium = fonts["medium"]
font_large = fonts["large"]
font_emoji = pygame.font.Font(EMOJI_FONT_PATH, 28)


class Game:
    def __init__(self, api=None):
        """Инициализация игры"""
        self.api = api
        self.token = self.api.token if self.api else None

        self.WIDTH = 1920
        self.HEIGHT = 1080
        self.fullscreen = True
        self.screen = pygame.display.set_mode(
            (self.WIDTH, self.HEIGHT),
            pygame.FULLSCREEN | pygame.SCALED
        )
        pygame.display.set_caption("castle-survival v0.1")
        try:
            icon = pygame.image.load("assets/icon.png").convert_alpha()
            pygame.display.set_icon(icon)
        except Exception as e:
            print(f"Не удалось загрузить иконку: {e}")
        self.clock = pygame.time.Clock()

        self.font_tiny = font_tiny
        self.font_small = font_small
        self.font_medium = font_medium
        self.font_large = font_large

        from entities.player import создать_нового_игрока
        self.игрок = создать_нового_игрока()
        self.текущая_локация = "Убежище"
        self.игра_активна = True
        self.режим = "игра"
        self.игра_загружена = False
        self.previous_mode = "игра"

        self.quest_system = QuestSystem()
        self.battle = BattleSystem(self.игрок, self)
        self.dungeon = DungeonController(self)

        self.chest_inventory = []
        self.buttons = []
        self.btn_new = None
        self.btn_load = None
        self.btn_exit = None

        self.current_skill_tab = "prof"
        self.skills_data = SkillLoader.load_skills()
        if self.skills_data:
            print("Навыки загружены успешно")
            settings = self.skills_data.get("общие_настройки", {})
            print(f"   Очков за уровень: {settings.get('очков_за_уровень', 1)}")
            print(f"   Цена сброса: {settings.get('цена_сброса_навыков', 500)}")

        self.item_icons = {}
        load_item_icons(self)
        self.inventory = InventorySystem(self.игрок, self.item_icons)

        self.skill_icons_cache = {}
        self.item_icons_cache = {}

        self.close_icon = None
        load_close_icon(self)

        музыка_локаций = {
            "Холл": ["assets/music/hall_1.mp3"],
            "Кухня": ["assets/music/kitchen_1.mp3"],
            "Сад": ["assets/music/garden_1.mp3"],
            "Пруд": ["assets/music/pond_1.mp3"],
            "Мастерская": ["assets/music/workshop_1.mp3"],
            "Лестница": ["assets/music/stairs_1.mp3"],
            "Библиотека": ["assets/music/library_1.mp3"],
            "Коридор": ["assets/music/corridor_1.mp3"],
            "Темница": ["assets/music/dungeon_1.mp3"],
            "Главный зал": ["assets/music/great_hall_1.mp3"],
            "Убежище": [
                "assets/music/ubegische_1.mp3",
                "assets/music/ubegische_2.mp3",
            ],
            "Зачарованный лес": ["assets/music/forest_1.mp3"],
            "Древний склеп": ["assets/music/crypt_1.mp3"],
            "бой": ["assets/music/battle_1.mp3"],
            "меню": ["assets/music/menu_1.mp3"],
        }
        self.music = MusicManager(
            музыка_локаций=музыка_локаций,
            громкость=0.3,
            включена=True
        )
        self.logout_requested = False

        menu_result = show_main_menu(self)
        print(f"Результат show_main_menu(): {menu_result}")

        if menu_result == "logout":
            print("Запрошен выход из аккаунта")
            self.игра_активна = False
            self.logout_requested = True
            return

        if menu_result is None or menu_result is False:
            print("Выход из главного меню, игра завершается")
            self.игра_активна = False
            return

        self.игра_загружена = True

        self.backgrounds = {}
        load_backgrounds(self)
        self.video_manager = VideoManager()

        self.action_icons = {}
        load_action_icons(self)

        self.craft_categories = {
            "ОРУЖИЕ": ["лезвие", "призрачный меч"],
            "БРОНЯ": ["кожаная броня", "кольчужная броня"],
            "ЕДА": ["блины", "рыба", "зелье здоровья"],
            "МАТЕРИАЛЫ": ["шестерёнка"]
        }
        self.craft_category = list(self.craft_categories.keys())[0]
        self.craft_scroll = 0

        self.log_messages = []
        self.max_log_messages = 50
        self.log_scroll = 0

        self.description_timer = 0
        self.show_description = True
        self.description_duration = 300

        self.last_rest_day = None

        self.transition_alpha = 0
        self.transition_target = 0
        self.transition_active = False
        self.transition_speed = 7
        self.next_location = None

        self.player_size = 200
        self.player_pos = [WIDTH // 5 - self.player_size // 2, HEIGHT // 1.5 - self.player_size // 2]
        self.player_sprite = None
        load_player_sprite(self)

        self.enemy_size = 190
        self.enemy_pos = [WIDTH // 2 - self.enemy_size // 2, 100]
        self.enemy_sprite = None
        self.current_enemy_for_display = None

        self.battle_start_animation = False
        self.battle_start_timer = 0
        self.battle_start_alpha = 0
        self.battle_start_scale = 0.5

        self.loot_panel_active = False
        self.loot_items = []
        self.loot_exp = 0
        self.loot_rare_item = None
        self.loot_animation_progress = 0

        self.blocking = False
        self.rage_active = False
        self.enemy_bleed_damage = 5
        self.vampirism_active = False
        self.vampirism_duration = 0
        self.revive_used = False

        self.обыск_активен = False
        self.обыск_прогресс = 0
        self.обыск_таймер = 0
        self.обыск_длительность = 60
        self.обыск_x = WIDTH // 2 - 200
        self.обыск_y = HEIGHT // 2 + 100

        self.показывать_квесты = True
        self.квесты_позиция_x = WIDTH - 340
        self.квесты_позиция_y = 80

        self.sound = SoundManager()
        self.sound.load("hit", "assets/sounds/combat/hit.wav")
        self.sound.load("crit", "assets/sounds/combat/crit.wav")
        self.sound.load("miss", "assets/sounds/combat/miss.wav")
        self.sound.load("die", "assets/sounds/combat/die.wav")
        self.sound.load("hurt", "assets/sounds/combat/hurt.wav")

    def start_transition(self, new_location):
        """Начинает анимацию перехода к новой локации"""
        if self.transition_active:
            return

        self.transition_active = True
        self.transition_target = 255
        self.next_location = new_location
        print(f"Анимация перехода начата -> {new_location}")

    def update_transition(self):
        """Обновляет анимацию перехода"""
        if not self.transition_active:
            return

        if self.transition_alpha < self.transition_target:
            self.transition_alpha = min(self.transition_alpha + self.transition_speed, self.transition_target)
        elif self.transition_alpha > self.transition_target:
            self.transition_alpha = max(self.transition_alpha - self.transition_speed, self.transition_target)

        if self.transition_alpha >= 255 and self.transition_target == 255:
            self.текущая_локация = self.next_location
            self.show_description = True
            self.description_timer = 0
            время.пройти_время(5)
            print(f"Переход в {self.next_location} выполнен")
            self.transition_target = 0

        elif self.transition_alpha <= 0 and self.transition_target == 0:
            self.transition_active = False
            self.next_location = None
            print("Анимация перехода завершена")

    def change_location(self, новая_локация):
        print(f"change_location вызвана! Новая локация: {новая_локация}")
        if self.video_manager.video_transition_active:
            return
        self.video_manager.play_transition_video(self, "assets/videos/transition.mp4", новая_локация)

    def toggle_fullscreen(self):
        """Переключение между оконным и полноэкранным режимом"""
        self.fullscreen = not self.fullscreen

        if self.fullscreen:
            self.screen = pygame.display.set_mode(
                (self.WIDTH, self.HEIGHT),
                pygame.FULLSCREEN | pygame.SCALED
            )
            print("Полноэкранный режим включен")
        else:
            self.screen = pygame.display.set_mode(
                (self.WIDTH, self.HEIGHT)
            )
            print("Оконный режим включен")

        pygame.display.set_caption("castle-survival v0.1")
        try:
            icon = pygame.image.load("assets/icon.png").convert_alpha()
            pygame.display.set_icon(icon)
        except Exception as e:
            print(f"Не удалось загрузить иконку: {e}")

    def apply_class(self, название_класса):
        from systems import classes as классы

        from entities.player import создать_нового_игрока
        self.игрок = создать_нового_игрока()
        self.inventory = InventorySystem(self.игрок, self.item_icons)
        self.battle = BattleSystem(self.игрок, self)

        данные = классы.классы[название_класса]

        self.игрок["класс"] = название_класса

        for атрибут, значение in данные["начальные_атрибуты"].items():
            self.игрок[атрибут] = значение

        for умение, значение in данные["начальные_умения"].items():
            self.игрок[умение] = значение

        self.игрок["макс_здоровье"] = 10 + self.игрок["стойкость"] * 10
        self.игрок["здоровье"] = self.игрок["макс_здоровье"]

        if данные["стартовое_оружие"]:
            self.inventory.add_item(данные["стартовое_оружие"])
        if данные["стартовая_броня"]:
            self.inventory.add_item(данные["стартовая_броня"])

        for предмет in данные["стартовые_предметы"]:
            self.inventory.add_item(предмет)

        self.игрок["монета"] = 50

        print(f"\nТы выбрал путь {название_класса}!")
        print(f"   Атрибуты: Сила={self.игрок['сила']}, Стойкость={self.игрок['стойкость']}")

    def handle_quests_click(self, pos):
        """Обрабатывает клики в окне квестов"""
        if hasattr(self, 'quest_back') and self.quest_back.collidepoint(pos):
            self.режим = "quest_trade_menu"
            return

    def start_trade(self):
        """Начинает торговлю в текущей локации"""
        from systems.merchant import торговцы

        данные_торговца = торговцы.get(self.текущая_локация, {})

        if данные_торговца.get("квесты", False):
            self.режим = "quest_trade_menu"
            self.quest_trade_animation_progress = 0
            print("Показано меню выбора: Квесты / Торговля")
            return

        self.режим = "торговля"
        self.trade_location = self.текущая_локация
        self.trade_mode = "buy"
        self.trade_scroll = 0
        self.trade_animation_progress = 0
        self.current_tip = None

        self.trader_name = данные_торговца.get("имя", "Торговец")
        self.trader_greeting = данные_торговца.get("приветствие", "Добро пожаловать!")

        self.trade_goods = {}
        for предмет, данные in данные_торговца.get("товары", {}).items():
            self.trade_goods[предмет] = {"цена": данные["цена"]}

    def show_quest_trade_menu(self):
        """Показывает меню выбора между квестами и торговлей"""
        self.режим = "quest_trade_menu"
        self.quest_trade_menu_active = True
        self.quest_trade_animation_progress = 0
        print("Показано меню выбора: Квесты / Торговля")

    def handle_quest_trade_click(self, pos):
        """Обрабатывает клики в меню выбора между квестами и торговлей"""
        print(f"handle_quest_trade_click ВЫЗВАНА! pos={pos}")
        print(f"   Кнопок в self.quest_trade_buttons: {len(self.quest_trade_buttons)}")

        for action, rect in self.quest_trade_buttons:
            print(f"   Проверяем: {action}, rect={rect}")
            if rect.collidepoint(pos):
                print(f"   КЛИК ПО: {action}")
                if action == "quests":
                    print("Открываем квесты")
                    self.режим = "квесты"
                    self.quest_animation_progress = 0
                    return
                elif action == "trade":
                    print("Начинаем торговлю")
                    from systems.merchant import торговцы
                    данные_торговца = торговцы.get(self.текущая_локация, {})

                    self.режим = "торговля"
                    self.trade_location = self.текущая_локация
                    self.trade_mode = "buy"
                    self.trade_scroll = 0
                    self.trade_animation_progress = 0
                    self.current_tip = None

                    self.trader_name = данные_торговца.get("имя", "Торговец")
                    self.trader_greeting = данные_торговца.get("приветствие", "Добро пожаловать!")

                    self.trade_goods = {}
                    for предмет, данные in данные_торговца.get("товары", {}).items():
                        self.trade_goods[предмет] = {"цена": данные["цена"]}
                    return
                elif action == "back":
                    print("Возвращаемся в игру")
                    self.режим = "игра"
                    return

        print("   Ни одна кнопка не совпала!")

    def start_craft(self):
        """Начинает крафт в мастерской"""
        self.режим = "крафт"
        self.craft_recipes = верстак.рецепты.copy()
        self.craft_buttons = []
        self.craft_items = []
        self._recipe_rows = []

    def update_max_health(self):
        """Обёртка для вызова метода инвентаря"""
        self.inventory.update_max_health()

    def _create_skill_icon(self, symbol):
        """Создаёт иконку для навыка"""
        icon = pygame.Surface((32, 32), pygame.SRCALPHA)

        pygame.draw.circle(icon, (60, 60, 80), (16, 16), 14)
        pygame.draw.circle(icon, GOLD, (16, 16), 14, 1)

        try:
            font = pygame.font.Font(None, 24)
            text = font.render(symbol, True, GOLD)
            text_rect = text.get_rect(center=(16, 16))
            icon.blit(text, text_rect)
        except Exception:
            pass

        return icon

    def handle_skills_click(self, pos):
        if hasattr(self, 'prof_tab_rect') and self.prof_tab_rect.collidepoint(pos):
            self.current_skill_tab = "prof"
            return

        if hasattr(self, 'combat_tab_rect') and self.combat_tab_rect.collidepoint(pos):
            self.current_skill_tab = "combat"
            return

        if hasattr(self, 'skill_back_button') and self.skill_back_button.collidepoint(pos):
            if hasattr(self, 'previous_mode') and self.previous_mode == "эксплорейшн":
                self.режим = "эксплорейшн"
            else:
                self.режим = "игра"
            return

        if hasattr(self, 'skill_buttons'):
            for item, btn_rect in self.skill_buttons:
                if btn_rect.collidepoint(pos):
                    if self.current_skill_tab == "prof":
                        upgrade_skill(self, item)
                    else:
                        learn_skill(self, item)
                    return

    def handle_click(self, pos):
        """Обработка кликов мыши в режиме 'игра'"""
        if self.режим != "игра":
            return
        if self.обыск_активен:
            return

        from ui.quest_tracker import handle_quest_tracker_click
        if handle_quest_tracker_click(self, pos):
            return

        локация = локации.локации[self.текущая_локация]

        for action, rect in self.buttons:
            if not rect.collidepoint(pos):
                continue

            if action == "й":
                if локация.get("хаб", False):
                    self.add_to_log("В убежище нечего искать...")
                    break

                if self.текущая_локация == "Зачарованный лес":
                    self.add_to_log("В лесу нужно нажать 'Исследовать лес'!")
                    break

                успех, _ = потратить_ресурсы(self.игрок, сытость_цена=3, жажда_цена=5)

                from systems.log_flavor import фраза_обыск
                self.add_to_log(фраза_обыск())

                урон, сообщение_голод = проверить_голод(self.игрок)
                if урон:
                    self.add_to_log(сообщение_голод)
                    if self.игрок["здоровье"] <= 0:
                        self.игрок_умер()
                        break

                запустить_шкалу_обыска(self)
                draw_status(self)
                pygame.display.flip()
                return

            elif action == "ц":
                self.inventory_animation_progress = 0
                self.режим = "инвентарь"

            elif action == "к":
                show_save_menu(self)

            elif action == "у":
                self.режим = "карта"

            elif action == "т" and локация.get("торговец", False):
                self.start_trade()

            elif action == "в" and локация.get("верстак", False):
                self.start_craft()

            elif action == "в_пруд":
                self.add_to_log("Ты смотришь в тёмную воду...")

            elif action == "с":
                if show_exit_dialog(self):
                    self.игра_активна = False
                    self.__init__()
                    return

            elif action == "о":
                self.skills_animation_progress = 0
                self.режим = "обучение"

            elif action == "о_лес":
                успех, сообщение = потратить_ресурсы(self.игрок, сытость_цена=2, жажда_цена=2)
                if not успех:
                    self.add_to_log(сообщение)
                    break

                from systems.log_flavor import фраза_лес
                self.add_to_log(фраза_лес())

                урон, сообщение_голод = проверить_голод(self.игрок)
                if урон:
                    self.add_to_log(сообщение_голод)
                    if self.игрок["здоровье"] <= 0:
                        self.игрок_умер()
                        break

                print("Вход в Зачарованный лес!")
                self.текущая_локация = "Зачарованный лес"
                self.dungeon.init_forest()
                self.режим = "эксплорейшн"
                self.exploration_in_battle = False

            elif action == "о_склеп":
                успех, сообщение = потратить_ресурсы(self.игрок, сытость_цена=2, жажда_цена=2)
                if not успех:
                    self.add_to_log(сообщение)
                    break

                from systems.log_flavor import фраза_склеп
                self.add_to_log(фраза_склеп())

                урон, сообщение_голод = проверить_голод(self.игрок)
                if урон:
                    self.add_to_log(сообщение_голод)
                    if self.игрок["здоровье"] <= 0:
                        self.игрок_умер()
                        break

                print("Вход в Древний склеп!")
                self.текущая_локация = "Древний склеп"
                self.dungeon.init_crypt()
                self.режим = "эксплорейшн"
                self.exploration_in_battle = False

            elif action == "о_хаб":
                self.add_to_log(фраза_отдых())
                rest_in_hub(self)

            elif action == "я":
                self.open_chest()

            elif action == "📜":
                self.режим = "квесты_меню"
                self.quests_tab = "сюжетные"
                self.quests_scroll = 0
                self.quests_animation_progress = 0
                break

            break

    def open_chest(self):
        """Открыть сундук — показать окно хранилища"""
        self.режим = "сундук"
        if not hasattr(self, 'chest_inventory'):
            self.chest_inventory = []

    def run(self):
        """Главный игровой цикл"""

        if hasattr(self, 'quest_system') and hasattr(self, 'игрок'):
            self.quest_system.загрузить_ежедневные_квесты(self.игрок)

        предыдущий_день = время.получить_день()

        try:
            import ctypes
            user32 = ctypes.windll.user32
            has_win32 = True
        except Exception:
            user32 = None
            has_win32 = False

        while self.игра_активна:

            if self.игрок["здоровье"] <= 0:
                self.игрок_умер()
                continue

            if has_win32:
                active_window = user32.GetForegroundWindow()
                game_window = pygame.display.get_wm_info().get('window', 0)

                if active_window != game_window:
                    if not getattr(self, '_music_paused', False):
                        pygame.mixer.music.pause()
                        self._music_paused = True
                else:
                    if getattr(self, '_music_paused', False):
                        pygame.mixer.music.unpause()
                        self._music_paused = False

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    self.игра_активна = False
                    if getattr(self, '_music_paused', False):
                        pygame.mixer.music.unpause()
                        self._music_paused = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11:
                        self.toggle_fullscreen()

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pygame.mouse.get_pos()

                        if self.режим == "игра":
                            self.handle_click(mouse_pos)
                            if hasattr(self, 'loot_button') and self.loot_button.collidepoint(mouse_pos):
                                close_loot_panel(self)

                        elif self.режим == "эксплорейшн":
                            if hasattr(self, 'loot_button') and self.loot_button.collidepoint(mouse_pos):
                                close_loot_panel(self)

                            if hasattr(self, 'exploration_exit_button') and self.exploration_exit_button.collidepoint(
                                    mouse_pos):
                                print("Выход из леса")
                                self.режим = "игра"
                                self.текущая_локация = "Сад"
                                self.in_dungeon = False
                                if hasattr(self, 'exploration_zone'):
                                    delattr(self, 'exploration_zone')

                            for action, rect in self.buttons:
                                if rect.collidepoint(mouse_pos):
                                    print(f"Нажата кнопка в лесу: {action}")

                                    if action == "ц":
                                        print("Открываем инвентарь")
                                        self.inventory_animation_progress = 0
                                        self.режим = "инвентарь"
                                        self.previous_mode = "эксплорейшн"
                                    elif action == "у":
                                        print("Открываем карту")
                                        self.режим = "карта"
                                        self.previous_mode = "эксплорейшн"
                                    elif action == "о":
                                        print("Открываем навыки")
                                        self.skills_animation_progress = 0
                                        self.режим = "обучение"
                                        self.previous_mode = "эксплорейшн"
                                    elif action == "📜":
                                        print("Открываем квесты")
                                        self.режим = "квесты_меню"
                                        self.quests_tab = "сюжетные"
                                        self.quests_scroll = 0
                                        self.quests_animation_progress = 0
                                        self.previous_mode = "эксплорейшн"
                                    elif action == "к":
                                        print("Сохраняем игру")
                                        show_save_menu(self)
                                    elif action == "с":
                                        print("Выход в главное меню")
                                        if show_exit_dialog(self):
                                            self.игра_активна = False
                                    break

                        elif self.режим == "инвентарь":
                            handle_inventory_click(self, mouse_pos)
                        elif self.режим == "бой":
                            handle_battle_click(self, mouse_pos)
                        elif self.режим == "торговля":
                            handle_trade_click(self, mouse_pos)
                        elif self.режим == "quest_trade_menu":
                            self.handle_quest_trade_click(mouse_pos)
                        elif self.режим == "квесты":
                            self.handle_quests_click(mouse_pos)
                        elif self.режим == "квесты_меню":
                            from ui.quests_menu import handle_quests_menu_click
                            handle_quests_menu_click(self, mouse_pos)
                        elif self.режим == "крафт":
                            handle_craft_click(self, mouse_pos)
                        elif self.режим == "карта":
                            handle_map_click(self, mouse_pos)
                        elif self.режим == "обучение":
                            self.handle_skills_click(mouse_pos)
                        elif self.режим == "сундук":
                            handle_chest_click(self, mouse_pos)

                    elif event.button == 3 and self.режим == "инвентарь":
                        from ui.inventory_ui import handle_inventory_right_click
                        handle_inventory_right_click(self, pygame.mouse.get_pos())

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1 and self.режим == "инвентарь":
                        inv = self.inventory
                        if inv.drag_item is not None:
                            from ui.inventory_ui import get_slot_index_at, get_belt_slot_at
                            from entities import items as предметы

                            drop_pos = pygame.mouse.get_pos()
                            handled = False

                            belt_index = get_belt_slot_at(self, drop_pos)
                            if belt_index is not None:
                                item = inv.drag_item
                                данные = предметы.предметы.get(item, {})
                                if данные.get("тип") in ("еда", "алхимия"):
                                    if inv.add_to_belt(item):
                                        inv.remove_item(item, 1)
                                        self.add_to_log(f"{item} помещён на пояс")
                                    else:
                                        self.add_to_log("Пояс полон!")
                                else:
                                    self.add_to_log("На пояс можно только еду и зелья!")
                                handled = True

                            if not handled and hasattr(self,
                                                       'equip_weapon_rect') and self.equip_weapon_rect.collidepoint(
                                drop_pos):
                                успех, сообщение = inv.use_item(inv.drag_item)
                                self.add_to_log(сообщение)
                                handled = True
                            elif not handled and hasattr(self,
                                                         'equip_armor_rect') and self.equip_armor_rect.collidepoint(
                                drop_pos):
                                успех, сообщение = inv.use_item(inv.drag_item)
                                self.add_to_log(сообщение)
                                handled = True
                            elif not handled and hasattr(self,
                                                         'equip_amulet_rect') and self.equip_amulet_rect.collidepoint(
                                drop_pos):
                                успех, сообщение = inv.use_item(inv.drag_item)
                                self.add_to_log(сообщение)
                                handled = True

                            if not handled:
                                target_index = get_slot_index_at(self, drop_pos)
                                if target_index is not None and target_index != inv.drag_from_index:
                                    inv.merge_or_swap(inv.drag_from_index, target_index)

                            inv.drag_item = None
                            inv.drag_from_index = None

                elif event.type == pygame.MOUSEWHEEL:
                    self._handle_scroll(event.y)

            текущий_день = время.получить_день()
            if текущий_день != предыдущий_день:
                if hasattr(self, 'last_rest_day'):
                    self.last_rest_day = None
                self.add_to_log(f"Наступил новый день! (День {текущий_день})")
                print("Новый день! Отдых снова доступен.")
                self.quest_system.загрузить_ежедневные_квесты(self.игрок)
                print("Ежедневные квесты обновлены!")
                предыдущий_день = текущий_день

            if self.обыск_активен:
                self.обыск_таймер += 1
                self.обыск_прогресс = self.обыск_таймер / self.обыск_длительность
                if self.обыск_прогресс >= 1:
                    self.обыск_активен = False
                    self.обыск_прогресс = 1
                    выполнить_обыск(self)

            self.update_transition()
            self.video_manager.update_transition_video(self)
            update_battle_animation(self)

            if getattr(self, 'крафт_активен', False):
                from systems.crafting import обновить_крафт
                обновить_крафт(self, 0.1)

            if self.режим == "игра":
                draw_location(self)
                draw_status(self)
                draw_actions(self)
                draw_log_panel(self)
                draw_battle_start_animation(self)
                draw_loot_panel(self)
                draw_quest_tracker(self)
                draw_daily_quest_tracker(self)
                draw_search_bar(self)

            elif self.режим == "инвентарь":
                draw_inventory(self)

            elif self.режим == "обучение":
                draw_skills_menu(self)

            elif self.режим == "бой":
                from systems.battle_system import update_battle_animations
                update_battle_animations(self)
                draw_battle(self)
                draw_battle_start_animation(self)

            elif self.режим == "торговля":
                draw_trade(self)

            elif self.режим == "quest_trade_menu":
                draw_quest_trade_menu(self)

            elif self.режим == "квесты":
                draw_quests(self)

            elif self.режим == "квесты_меню":
                from ui.quests_menu import draw_quests_menu
                draw_quests_menu(self)

            elif self.режим == "крафт":
                draw_craft(self)

            elif self.режим == "карта":
                draw_map(self)

            elif self.режим == "сундук":
                draw_chest(self)

            elif self.режим == "эксплорейшн":
                if hasattr(self, 'exploration_zone'):
                    self.dungeon.handle()
                    draw_loot_panel(self)
                else:
                    print("exploration_zone не существует!")
                    self.режим = "игра"

            pygame.display.flip()
            self.clock.tick(FPS)

    def _handle_scroll(self, y):
        """Обработка прокрутки колесиком мыши."""
        mouse_pos = pygame.mouse.get_pos()

        if self.режим == "игра":
            panel_x = 10
            panel_y = HEIGHT - 200 - 10
            panel_rect = pygame.Rect(panel_x, panel_y, 350, 200)

            if panel_rect.collidepoint(mouse_pos):
                from ui.widgets import разбить_текст_на_строки

                max_text_width = 350 - 30
                всего_строк = 0
                for msg in self.log_messages:
                    всего_строк += len(разбить_текст_на_строки(msg, max_text_width, self.font_small)) + 1

                max_lines = (200 - 42 - 8) // 18
                max_scroll = max(0, всего_строк - max_lines)

                if max_scroll == 0:
                    self.log_scroll = 0
                elif y > 0:
                    self.log_scroll = min(max_scroll, self.log_scroll + 1)
                else:
                    self.log_scroll = max(0, self.log_scroll - 1)
                return

        elif self.режим == "квесты_меню":
            from ui.quests_menu import VISIBLE_ROWS
            if not hasattr(self, "quests_scroll"):
                self.quests_scroll = 0
            квесты = self.quest_system.получить_квесты_для_отображения(self.игрок, self.quests_tab)
            max_scroll = max(0, len(квесты) - VISIBLE_ROWS)
            if y > 0:
                self.quests_scroll = max(0, self.quests_scroll - 1)
            else:
                self.quests_scroll = min(max_scroll, self.quests_scroll + 1)

        elif self.режим == "торговля":
            if self.trade_mode == "sell":
                подсчёт = {}
                for предмет in self.игрок["инвентарь"]:
                    подсчёт[предмет] = подсчёт.get(предмет, 0) + 1
                max_scroll = max(0, len(подсчёт) - 6)
                if y > 0:
                    self.trade_scroll = max(0, self.trade_scroll - 1)
                else:
                    self.trade_scroll = min(max_scroll, self.trade_scroll + 1)

            elif self.trade_mode == "buy":
                max_scroll = max(0, len(self.trade_goods) - 6)
                if y > 0:
                    self.trade_scroll = max(0, self.trade_scroll - 1)
                else:
                    self.trade_scroll = min(max_scroll, self.trade_scroll + 1)

        elif self.режим == "крафт":
            if hasattr(self, 'craft_scroll'):
                рецепты_категории = []
                for recipe_name in self.craft_categories[self.craft_category]:
                    if recipe_name in self.craft_recipes:
                        рецепты_категории.append(recipe_name)
                max_scroll = max(0, len(рецепты_категории) - 7)
                if y > 0:
                    self.craft_scroll = max(0, self.craft_scroll - 1)
                else:
                    self.craft_scroll = min(max_scroll, self.craft_scroll + 1)

        elif self.режим == "сундук":
            from ui.chest_ui import get_chest_layout
            L = get_chest_layout()
            left_col, right_col = L["left_col"], L["right_col"]
            visible_rows = L["visible_rows"]

            if not hasattr(self, 'chest_scroll_left'):
                self.chest_scroll_left = 0
            if not hasattr(self, 'chest_scroll_right'):
                self.chest_scroll_right = 0

            if left_col.collidepoint(mouse_pos):
                подсчёт = {}
                for предмет in self.игрок["инвентарь"]:
                    подсчёт[предмет] = подсчёт.get(предмет, 0) + 1
                max_scroll = max(0, len(подсчёт) - visible_rows)
                if y > 0:
                    self.chest_scroll_left = max(0, self.chest_scroll_left - 1)
                else:
                    self.chest_scroll_left = min(max_scroll, self.chest_scroll_left + 1)

            elif right_col.collidepoint(mouse_pos):
                подсчёт = {}
                for предмет in self.chest_inventory:
                    подсчёт[предмет] = подсчёт.get(предмет, 0) + 1
                max_scroll = max(0, len(подсчёт) - visible_rows)
                if y > 0:
                    self.chest_scroll_right = max(0, self.chest_scroll_right - 1)
                else:
                    self.chest_scroll_right = min(max_scroll, self.chest_scroll_right + 1)

    def игрок_умер(self):
        """Обработка смерти игрока — красивый экран возрождения."""

        self.music.остановить_музыку()
        pygame.mixer.stop()
        print("Музыка остановлена из-за смерти игрока")

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        self.screen.blit(overlay, (0, 0))

        panel_w, panel_h = 800, 320
        panel_x = (WIDTH - panel_w) // 2
        panel_y = (HEIGHT - panel_h) // 2

        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((25, 10, 10, 235))
        pygame.draw.rect(panel, (120, 30, 30), panel.get_rect(), 3, border_radius=14)
        pygame.draw.rect(panel, (60, 15, 15), panel.get_rect().inflate(-14, -14), 1, border_radius=10)

        corner = 18
        for cx, cy in [(0, 0), (panel_w - corner, 0),
                       (0, panel_h - corner), (panel_w - corner, panel_h - corner)]:
            pygame.draw.rect(panel, (180, 60, 60), (cx, cy, corner, corner), 2, border_radius=3)

        self.screen.blit(panel, (panel_x, panel_y))

        try:
            skull = font_emoji.render("💀", True, (220, 60, 60))
        except Exception:
            skull = font_large.render("X", True, (220, 60, 60))
        self.screen.blit(skull, (panel_x + panel_w // 2 - skull.get_width() // 2,
                                 panel_y + 30))

        title = font_large.render("ТЫ ПОГИБ В ЗАМКЕ...", True, BLOOD_RED)
        self.screen.blit(title, (panel_x + panel_w // 2 - title.get_width() // 2,
                                 panel_y + 100))

        sub = font_medium.render("Тьма поглотила тебя, но Убежище ждёт...", True, (200, 180, 180))
        self.screen.blit(sub, (panel_x + panel_w // 2 - sub.get_width() // 2,
                               panel_y + 150))

        bar_w, bar_h = 520, 22
        bar_x = panel_x + panel_w // 2 - bar_w // 2
        bar_y = panel_y + 210

        pygame.draw.rect(self.screen, (50, 30, 30), (bar_x, bar_y, bar_w, bar_h), border_radius=10)
        pygame.draw.rect(self.screen, (120, 50, 50), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=10)

        respawn_text = font_small.render("Возрождение в Убежище...", True, (220, 200, 200))
        self.screen.blit(respawn_text, (panel_x + panel_w // 2 - respawn_text.get_width() // 2,
                                        bar_y + bar_h + 12))

        duration = 3000
        start_ticks = pygame.time.get_ticks()

        while True:
            elapsed = pygame.time.get_ticks() - start_ticks
            if elapsed >= duration:
                break

            progress = elapsed / duration
            fill_w = int(bar_w * progress)

            pygame.draw.rect(self.screen, (50, 30, 30), (bar_x, bar_y, bar_w, bar_h), border_radius=10)
            if fill_w > 0:
                pygame.draw.rect(self.screen, (200, 60, 60), (bar_x, bar_y, fill_w, bar_h), border_radius=10)
            pygame.draw.rect(self.screen, (120, 50, 50), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=10)

            pct = font_small.render(f"{int(progress * 100)}%", True, WHITE)
            self.screen.blit(pct, (bar_x + bar_w // 2 - pct.get_width() // 2,
                                   bar_y + bar_h // 2 - pct.get_height() // 2))

            pygame.display.flip()
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.игра_активна = False
                    return

        if "indestructible" in self.игрок.get("выученные_навыки", []) and not self.revive_used:
            self.revive_used = True
            лечение = int(self.игрок["макс_здоровье"] * 0.2)
            self.игрок["здоровье"] = лечение
            self.текущая_локация = "Убежище"
            self.режим = "игра"
            if hasattr(self, 'battle_log'):
                self.battle_log = []
            self.add_to_log("НЕСОКРУШИМЫЙ! Ты восстал с 20% здоровья!")
            время.пройти_время(60)
            print("Игрок возродился благодаря Несокрушимому")
            return

        self.текущая_локация = "Убежище"

        self.игрок["здоровье"] = self.игрок["макс_здоровье"] // 2
        if self.игрок["здоровье"] < 1:
            self.игрок["здоровье"] = 1
        self.inventory.update_max_health()

        self.режим = "игра"

        self.in_dungeon = False
        self.exploration_in_battle = False
        if hasattr(self, 'exploration_zone'):
            delattr(self, 'exploration_zone')

        self.крафт_активен = False
        self.крафт_прогресс = 0
        self.крафт_название = ""

        if hasattr(self, 'battle'):
            self.battle.battle_ended = True
            self.battle.enemy_data = None
            self.battle.enemy_health = 0
            self.battle.victory_result = None

        if hasattr(self, 'battle_phase'):
            self.battle_phase = 'player_idle'

        if hasattr(self, 'battle_log'):
            self.battle_log = []

        self.add_to_log("Ты погиб и возродился в Убежище с половиной здоровья!")
        время.пройти_время(60)
        print("Игрок возродился в Убежище")

    def add_to_log(self, message):
        """Добавляет сообщение в лог событий"""
        if not hasattr(self, 'log_messages'):
            self.log_messages = []
            self.max_log_messages = 50

        self.log_messages.append(message)
        if len(self.log_messages) > self.max_log_messages:
            self.log_messages.pop(0)

        self.log_scroll = 0
        print(f" Лог: {message}")

    def _пересчитать_пассивные_бонусы(self):
        """Пересчитывает все пассивные бонусы при загрузке игры."""
        print("\n" + "=" * 50)
        print("ПЕРЕСЧЁТ ПАССИВНЫХ БОНУСОВ ПРИ ЗАГРУЗКЕ")
        print("=" * 50)

        if "пассивные_бонусы" not in self.игрок:
            self.игрок["пассивные_бонусы"] = {}
        else:
            self.игрок["пассивные_бонусы"] = {}

        self.игрок["защита_бонус"] = 0
        self.игрок["counter_chance"] = 0
        self.игрок["revive_hp"] = 0
        self.игрок["heal_on_kill_bonus"] = 0
        self.игрок["rage_bonus"] = 0

        выученные = self.игрок.get("выученные_навыки", [])
        print(f"Найдено выученных навыков: {len(выученные)}")

        for skill_id in выученные:
            skill = SkillLoader.get_skill_by_id(self.skills_data, skill_id)
            if not skill:
                print(f"   Навык {skill_id} не найден в данных!")
                continue

            if skill.get("тип") == "пассивный":
                эффект = skill.get("эффект")
                значение = skill.get("значение", 0)

                print(f"   Обработка: {skill.get('название')} (эффект: {эффект}, значение: {значение})")

                if эффект == "hp_bonus":
                    if "пассивные_бонусы" not in self.игрок:
                        self.игрок["пассивные_бонусы"] = {}
                    старое = self.игрок["пассивные_бонусы"].get("hp", 0)
                    self.игрок["пассивные_бонусы"]["hp"] = старое + значение
                    print(f"      HP бонус: {старое} -> {self.игрок['пассивные_бонусы']['hp']}")

                elif эффект == "armor_bonus":
                    старое = self.игрок.get("защита_бонус", 0)
                    self.игрок["защита_бонус"] = старое + значение
                    print(f"      Защита бонус: {старое} -> {self.игрок['защита_бонус']}")


                elif эффект == "rage_bonus":
                    старое = self.игрок.get("rage_bonus", 0)
                    self.игрок["rage_bonus"] = старое + значение
                    print(f"      Бонус ярости: {старое} -> {self.игрок['rage_bonus']}")

                elif эффект == "counter_chance":
                    старое = self.игрок.get("counter_chance", 0)
                    self.игрок["counter_chance"] = старое + значение
                    print(f"      Шанс контратаки: {старое} -> {self.игрок['counter_chance']}%")

                elif эффект == "revive":
                    старое = self.игрок.get("revive_hp", 0)
                    self.игрок["revive_hp"] = старое + значение
                    print(f"      Возрождение: {старое} -> {self.игрок['revive_hp']}%")

                elif эффект == "heal_on_kill":
                    старое = self.игрок.get("heal_on_kill_bonus", 0)
                    self.игрок["heal_on_kill_bonus"] = старое + значение
                    print(f"      Лечение при убийстве: {старое} -> {self.игрок['heal_on_kill_bonus']}%")

                else:
                    print(f"      Неизвестный эффект: {эффект}")

        print(f"\nИТОГОВЫЕ БОНУСЫ:")
        print(f"   Пассивные бонусы HP: {self.игрок['пассивные_бонусы'].get('hp', 0)}")
        print(f"   Защита бонус: {self.игрок.get('защита_бонус', 0)}")
        print(f"   Шанс контратаки: {self.игрок.get('counter_chance', 0)}%")
        print(f"   Возрождение: {self.игрок.get('revive_hp', 0)}%")
        print(f"   Лечение при убийстве: {self.игрок.get('heal_on_kill_bonus', 0)}%")
        print(f"   Бонус ярости: {self.игрок.get('rage_bonus', 0)}")
        print("=" * 50)


if __name__ == "__main__":
    from game_api import GameAPI
    from ui.tk_login import TkLoginScreen

    api = GameAPI()
    pygame.init()

    while True:
        token = None

        saved_token = api.load_token()
        if saved_token:
            print("Найден сохранённый токен, проверяем на сервере...")
            if api.verify_token(saved_token):
                token = saved_token
                print("Токен действителен — вход без пароля")
            else:
                print("Токен недействителен, потребуется вход")
                try:
                    os.remove(api.token_file)
                except OSError:
                    pass
                api.token = None
        else:
            print("Сохранённого токена нет")

        if not token:
            print("Запуск окна авторизации (Tkinter)")
            login_window = TkLoginScreen(api)
            token = login_window.run()

            if not token:
                print("Вход не выполнен. Выход.")
                pygame.quit()
                sys.exit()

        print("Вход выполнен! Запуск игры...")

        game = Game(api=api)
        game.run()

        if getattr(game, "logout_requested", False):
            print("Выход из аккаунта — возвращаемся к логину")
            pygame.display.quit()
            pygame.display.init()
            continue
        else:
            break

    pygame.quit()
    sys.exit()