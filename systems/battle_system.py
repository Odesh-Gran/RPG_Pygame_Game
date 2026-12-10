# systems/battle_system.py
import random
import os
import pygame
from entities import enemies as враги
from entities import items as предметы
from systems import time_system as время
from ui.sprites import load_enemy_sprite_by_name
from ui.battle_intro import start_battle_animation
from systems.loot_manager import show_loot_panel


class BattleSystem:
    """Управляет боем: атаки, навыки, победа/поражение"""

    def __init__(self, player, game=None):
        self.player = player
        self.game = game

        self.enemy_data = None
        self.enemy_health = 0
        self.current_enemy = None
        self.battle_log = []
        self.round_number = 0
        self.is_boss_battle = False
        self.exploration_in_battle = False

        self.blocking = False
        self.enemy_bleed_duration = 0
        self.enemy_bleed_damage = 5
        self.enemy_stunned = False
        self.enemy_weakened_duration = 0
        self.enemy_damage_multiplier = 1.0

        self.battle_buttons = []
        self.battle_skill_buttons = []

        self.battle_ended = False
        self.victory_result = None

    def _play_sound(self, sound_name):
        if hasattr(self.game, 'sound'):
            self.game.sound.play(sound_name)

    def start_battle(self, enemy_name):
        print(f"\n⚔️ START_BATTLE: {enemy_name}")

        self.battle_ended = False
        self.victory_result = None
        self.enemy_bleed_duration = 0
        self.enemy_bleed_damage = 0
        self.enemy_stunned = False
        self.enemy_weakened_duration = 0
        self.blocking = False
        self.enemy_damage_multiplier = 1.0
        self.enemy_data = None
        self.enemy_health = 0
        self.battle_log = []
        self.round_number = 0

        self.current_enemy = enemy_name
        self.enemy_data = враги.враги[enemy_name].copy()
        self.enemy_health = self.enemy_data["здоровье"]

        self.battle_log = [f"Нападает - {enemy_name.replace('_', ' ')}!"]

        # Предзагрузка иконок навыков
        from loaders.skill_loader import SkillLoader
        if not hasattr(self.game, 'skill_icons_cache'):
            self.game.skill_icons_cache = {}

        for skill_id in self.player.get("выученные_навыки", []):
            skill = SkillLoader.get_skill_by_id(self.game.skills_data, skill_id)
            if skill and skill.get("тип") == "активный":
                effect = skill.get("эффект", "damage")
                path_id = f"assets/skills/{skill_id}.png"
                path_type = f"assets/skills/{effect}.png"
                try:
                    if os.path.exists(path_id):
                        self.game.skill_icons_cache[skill_id] = pygame.transform.scale(
                            pygame.image.load(path_id).convert_alpha(), (48, 48))
                    elif os.path.exists(path_type):
                        self.game.skill_icons_cache[skill_id] = pygame.transform.scale(
                            pygame.image.load(path_type).convert_alpha(), (48, 48))
                except Exception as e:
                    print(f"⚠️ Ошибка загрузки иконки {skill_id}: {e}")

        return {
            "enemy_name": enemy_name,
            "enemy_data": self.enemy_data,
            "enemy_health": self.enemy_health,
            "battle_log": self.battle_log
        }

    def player_attack(self):
        """ТОЛЬКО расчёт урона игрока. Без вызова enemy_attack!"""
        self.round_number += 1
        self.battle_log = []

        if self.battle_ended: return True

        твой_урон = self.calculate_damage(1.0)
        шанс_крита = 5 + (self.player["ловкость"] // 2)
        is_crit = random.randint(1, 100) <= шанс_крита

        if is_crit:
            твой_урон = int(твой_урон * 1.5)
            self.battle_log.append(f"КРИТИЧЕСКИЙ УДАР! {твой_урон} урона!")
            self._play_sound("crit")
        else:
            self.battle_log.append(f"Ты нанёс {твой_урон} урона!")
            self._play_sound("hit")

        self.enemy_health -= твой_урон

        if self.enemy_health <= 0:
            self._play_sound("die")
            result = self.get_victory_result()
            self.battle_ended = True
            self.victory_result = result
            return result

        if self.player.get("вампиризм", False):
            лечение = твой_урон // 3
            if лечение > 0:
                self.player["здоровье"] = min(self.player["здоровье"] + лечение, self.player["макс_здоровье"])
                self.battle_log.append(f"Вампиризм: +{лечение} здоровья!")

        return True

    def enemy_attack(self):
        """ТОЛЬКО расчёт урона врага. Без таймеров анимации!"""
        if self.battle_ended: return
        if self.enemy_health <= 0: return self.get_victory_result()

        if self.enemy_stunned:
            self.battle_log.append("Враг оглушён и пропускает ход!")
            self.enemy_stunned = False
            return

        if self.enemy_bleed_duration > 0:
            self.enemy_health -= self.enemy_bleed_damage
            self.battle_log.append(f"Кровотечение: {self.enemy_bleed_damage} урона!")
            self.enemy_bleed_duration -= 1
            if self.enemy_health <= 0:
                self._play_sound("die")
                return self.get_victory_result()

        if self.blocking:
            self.battle_log.append("Ты заблокировал атаку!")
            self._play_sound("hit")
            self.blocking = False
            return

        сила_врага = self.enemy_data["сила"]
        базовый_урон_врага = random.randint(3, сила_врага)
        бонус_сложности = self.player["уровень"] // 3
        урон_врага = базовый_урон_врага + бонус_сложности

        защита_брони = 0
        if self.player.get("броня") and isinstance(self.player["броня"], str):
            защита_брони = предметы.предметы.get(self.player["броня"], {}).get("защита", 0)
        защита_брони += self.player.get("защита_бонус", 0)

        шанс_уклонения = self.player["ловкость"] // 4
        if random.randint(1, 100) <= шанс_уклонения:
            self.battle_log.append("Ты уклонился от атаки!")
            self._play_sound("miss")
            return

        if self.enemy_weakened_duration > 0:
            урон_врага = int(урон_врага * self.enemy_damage_multiplier)
            self.enemy_weakened_duration -= 1

        урон_после_брони = max(1, урон_врага - защита_брони)
        self.player["здоровье"] -= урон_после_брони
        self.battle_log.append(f"Получено {урон_после_брони} урона")
        self._play_sound("hurt")

        if "counterattack" in self.player.get("выученные_навыки", []):
            if random.randint(1, 100) <= 25:
                урон_контры = self.calculate_damage(0.8)
                self.enemy_health -= урон_контры
                self.battle_log.append(f"КОНТРАТАКА! {урон_контры} урона врагу!")
                self._play_sound("hit")
                if self.enemy_health <= 0:
                    self._play_sound("die")
                    self.victory_result = self.get_victory_result()
                    self.battle_ended = True
                    return self.victory_result

        if self.player["здоровье"] <= 0:
            if self.game:
                self.game.игрок_умер()
            else:
                self.player["здоровье"] = 1

    def calculate_damage(self, множитель=1.0, потерянное_здоровье=0):
        базовый_урон = 2
        if self.player['оружие']:
            базовый_урон = предметы.предметы[self.player['оружие']].get("урон", 2)

        бонус_силы = self.player["сила"] // 2
        бонус_уровня = self.player["уровень"] // 2
        итоговый_урон = (базовый_урон + бонус_силы + бонус_уровня) * множитель

        if "rage" in self.player.get("выученные_навыки", []) and потерянное_здоровье > 0:
            процент_потери = потерянное_здоровье / self.player["макс_здоровье"]
            итоговый_урон = int(итоговый_урон * (1 + (процент_потери * 0.1)))

        return max(1, int(итоговый_урон * random.uniform(0.8, 1.2)))

    def use_active_skill(self, skill_id, skills_data, add_to_log=None):
        """Применяет активный навык. Возвращает результат для анимации."""
        self.round_number += 1
        self.battle_log = []

        from loaders.skill_loader import SkillLoader
        skill = SkillLoader.get_skill_by_id(skills_data, skill_id)
        if not skill:
            if add_to_log: add_to_log(f"Навык {skill_id} не найден!")
            return False

        стоимость_маны = skill.get("стоимость_маны", 0)
        if self.player.get("мана", 0) < стоимость_маны:
            self.battle_log.append(f"Не хватает маны! Нужно {стоимость_маны}")
            return False

        эффект = skill.get("эффект", "")
        значение = skill.get("значение", 0)

        if эффект == "block_and_recover":
            if значение > 0:
                self.player["мана"] = min(self.player.get("мана", 0) + значение, self.player.get("макс_мана", 50))
                self.battle_log.append(f"{skill['название']}: +{значение} маны!")
            else:
                self.battle_log.append(f"{skill['название']}!")
            self.blocking = True
            self.player["мана"] -= стоимость_маны
            return "enemy_turn"

        elif эффект == "lifesteal":
            урон = self.calculate_damage(0.8)
            self.enemy_health -= урон
            if self.enemy_health <= 0:
                self._play_sound("die")
                result = self.get_victory_result()
                self.battle_ended = True
                self.victory_result = result
                return result

            лечение = int(урон * 0.1)
            self.player["здоровье"] = min(self.player["здоровье"] + лечение, self.player["макс_здоровье"])
            self.battle_log.append(f"🧛 {skill['название']}: {урон} урона, +{лечение} HP!")
            self._play_sound("hit")
            self.player["мана"] -= стоимость_маны
            return "enemy_turn"

        elif эффект == "stun_damage":
            урон = self.calculate_damage(1.0)
            self.enemy_health -= урон
            self.battle_log.append(f"{skill['название']}: {урон} урона!")
            self._play_sound("hit")
            if self.enemy_health <= 0:
                self._play_sound("die")
                result = self.get_victory_result()
                self.battle_ended = True
                self.victory_result = result
                return result

            if random.randint(1, 100) <= значение:
                self.enemy_stunned = True
                self.battle_log.append(f"{skill['название']} ОГЛУШИЛ врага!")
            self.player["мана"] -= стоимость_маны
            return "enemy_turn"

        elif эффект == "enemy_damage_reduction":
            урон = self.calculate_damage(0.5)
            self.enemy_health -= урон
            self.battle_log.append(f"{skill['название']}: {урон} урона!")
            self._play_sound("hit")
            if self.enemy_health <= 0:
                self._play_sound("die")
                result = self.get_victory_result()
                self.battle_ended = True
                self.victory_result = result
                return result

            self.enemy_weakened_duration = значение
            self.enemy_damage_multiplier = 0.85
            self.player["мана"] -= стоимость_маны
            return "enemy_turn"

        elif эффект == "bleed":
            урон = self.calculate_damage(0.7)
            self.enemy_health -= урон
            self.battle_log.append(f"{skill['название']}: {урон} урона!")
            self._play_sound("hit")
            if self.enemy_health <= 0:
                self._play_sound("die")
                result = self.get_victory_result()
                self.battle_ended = True
                self.victory_result = result
                return result

            self.enemy_bleed_duration = значение
            self.enemy_bleed_damage = 5
            self.player["мана"] -= стоимость_маны
            return "enemy_turn"

        else:
            множитель = skill.get("значение", 1.0)
            урон = self.calculate_damage(множитель)

            if "lethal_strike" in self.player.get("выученные_навыки", []):
                if self.enemy_health < self.enemy_data["здоровье"] * 0.3:
                    урон = int(урон * 2)
                    self.battle_log.append("СМЕРТЕЛЬНЫЙ УДАР! Урон удвоен!")

            is_crit = random.randint(1, 100) <= (5 + (self.player["ловкость"] // 2))
            if is_crit:
                урон = int(урон * 1.5)
                self.battle_log.append(f"КРИТИЧЕСКИЙ {skill['название']}! {урон} урона!")
                self._play_sound("crit")
            else:
                self.battle_log.append(f"{skill['название']}: {урон} урона!")
                self._play_sound("hit")

            self.enemy_health -= урон
            if self.enemy_health <= 0:
                self._play_sound("die")
                result = self.get_victory_result()
                self.battle_ended = True
                self.victory_result = result
                return result

            self.player["мана"] -= стоимость_маны

            if self.player.get("вампиризм", False):
                лечение = урон // 3
                if лечение > 0:
                    self.player["здоровье"] = min(self.player["здоровье"] + лечение, self.player["макс_здоровье"])
                    self.battle_log.append(f"Вампиризм: +{лечение} здоровья!")

            return "enemy_turn"

    def battle_flee(self):
        шанс = min(90, 30 + (self.player["ловкость"] // 2) + self.player["уровень"])
        if random.randint(1, 100) <= шанс:
            self.battle_log.insert(0, "Ты успешно убежал!")
            время.пройти_время(5)
            self.blocking = False
            self.battle_ended = True
            return True
        else:
            self.battle_log.insert(0, "Не удалось убежать!")
            урон_врага = random.randint(5, self.enemy_data["сила"])

            if random.randint(1, 100) <= (self.player["ловкость"] // 4):
                self.battle_log.insert(0, "Но ты увернулся!")
                self._play_sound("miss")
                self.blocking = False
                return False

            self.player["здоровье"] -= урон_врага
            self.battle_log.insert(0, f"Враг нанёс {урон_врага} урона!")
            self._play_sound("hurt")
            self.blocking = False
            return False

    def get_victory_result(self):
        self.enemy_health = 0
        if self.enemy_data is None:
            return {"victory": True, "loot": ["хлеб"], "exp": 5, "rare_item": None}

        # ===== КВЕСТЫ =====
        if self.game and hasattr(self.game, 'quest_system'):
            try:
                завершенные = self.game.quest_system.обновить_прогресс(self.player, "убить", self.current_enemy)
                if завершенные and hasattr(self.game, 'add_to_log'):
                    for квест_id in завершенные:
                        квест = self.game.quest_system.получить_квест(квест_id)
                        if квест: self.game.add_to_log(f"Квест выполнен: {квест['название']}")

                ежедневные = self.game.quest_system.обновить_ежедневный_прогресс(self.player, "убить",
                                                                                 self.current_enemy)
                if ежедневные and hasattr(self.game, 'add_to_log'):
                    for квест_id in ежедневные:
                        квест = next((q for q in self.game.quest_system.ежедневные_квесты if q.get("id") == квест_id),
                                     None)
                        if квест: self.game.add_to_log(f"Ежедневный квест выполнен: {квест['название']}")
            except Exception as e:
                print(f"Ошибка квестов: {e}")

        # ===== ДОСТИЖЕНИЯ =====
        if self.game and hasattr(self.game, 'api') and self.game.api:
            ach = self._get_achievement_for_enemy(self.current_enemy)
            if ach:
                сохранено = self.game.api.save_achievement(name=ach["name"], description=ach["description"])
                if hasattr(self.game, 'add_to_log'):
                    if сохранено:
                        self.game.add_to_log(f"🏆 Получено достижение: {ach['name']}")
                    else:
                        self.game.add_to_log(f"ℹ️ Достижение «{ach['name']}» уже было получено")

        # ===== ОБЫЧНАЯ НАГРАДА =====
        награда = self.enemy_data.get("награда", ("хлеб", 5))
        if isinstance(награда, (list, tuple)):
            первый = награда[0] if len(награда) > 0 else "хлеб"
            loot_items = первый if isinstance(первый, list) else [первый]
            опыт = награда[1] if len(награда) > 1 else 5
        else:
            loot_items = [награда]
            опыт = 5

        # ===== РЕДКИЙ ДРОП =====
        редкий = None
        дроп = self.enemy_data.get("редкий_дроп", [])

        # Ищем шанс редкого дропа: сначала на верхнем уровне, потом внутри "особенности"
        шанс = self.enemy_data.get("шанс_редкого_дропа", 0)
        if шанс == 0 and "особенности" in self.enemy_data:
            шанс = self.enemy_data["особенности"].get("шанс_редкого_дропа", 0)

        if дроп and шанс > 0:
            roll = random.randint(1, 100)
            if roll <= шанс:
                редкий = random.choice(дроп)
                print(f"💎 ВЫПАЛ РЕДКИЙ ПРЕДМЕТ: {редкий} (шанс {шанс}%, выпало {roll})")
            else:
                print(f"🔍 Редкий дроп не выпал (шанс {шанс}%, выпало {roll})")

        # ===== КРОВАВОЕ ПИРШЕСТВО =====
        if "blood_feast" in self.player.get("выученные_навыки", []):
            self.player["здоровье"] = min(self.player["здоровье"] + int(self.player["макс_здоровье"] * 0.1),
                                          self.player["макс_здоровье"])

        self.blocking = False
        время.пройти_время(15)
        return {"victory": True, "loot": loot_items, "exp": опыт, "rare_item": редкий}

    def get_enemy_health_percent(self):
        return self.enemy_health / self.enemy_data["здоровье"] if self.enemy_data and self.enemy_data[
            "здоровье"] > 0 else 0

    def is_battle_active(self):
        return self.enemy_data is not None and self.enemy_health > 0

    def use_belt_potion(self, slot_index):
        пояс = self.player.get("пояс", [])
        if slot_index >= len(пояс) or пояс[slot_index] is None: return False, "Пустой слот"

        item = пояс[slot_index]
        данные = предметы.предметы.get(item, {})
        if данные.get("тип") != "еда": return False, "Это не зелье!"
        if self.player["здоровье"] >= self.player["макс_здоровье"]: return False, "Здоровье уже полное!"

        лечение = данные.get("здоровье", 5) + self.player.get("кулинария", 0)
        self.player["здоровье"] = min(self.player["здоровье"] + лечение, self.player["макс_здоровье"])
        пояс[slot_index] = None
        return True, f"Использовано {item}! +{лечение} здоровья!"

    def _get_achievement_for_enemy(self, enemy_name):
        achievements = {
            "таракан": {"name": "Король леса пал", "description": "Победил лесного короля"},
            "лесная_ведьма": {"name": "Победитель ведьм", "description": "Одолел лесную ведьму"},
            "повар_призрак": {"name": "Призрак побеждён", "description": "Одолел призрака-повара"},
            "болотник": {"name": "Болотный страж", "description": "Победил болотника"},
            "рыцарь_призрак": {"name": "Призрачный рыцарь", "description": "Одолел рыцаря-призрака"},
            "древний_энт": {"name": "Древний страж", "description": "Победил древнего энта"},
            "лесной_тролль": {"name": "Охотник на троллей", "description": "Уничтожил лесного тролля"},
            "вурдалак": {"name": "Охотник на вампиров", "description": "Победил вурдалака"},
            "ржавый_голем": {"name": "Разрушитель големов", "description": "Уничтожил ржавого голема"},
            "королевский_страж": {"name": "Стражник королевства", "description": "Победил королевского стража"},
        }
        return achievements.get(enemy_name, None)


# ===== ФУНКЦИИ GUI =====

def start_battle_gui(game, враг_имя):
    pygame.event.clear()
    game.music.переключить_плейлист("бой", game.игра_загружена)

    game.enemy_bleed_duration = 0
    game.enemy_bleed_damage = 0
    game.enemy_stunned = False
    game.enemy_weakened_duration = 0
    game.blocking = False
    game.enemy_damage_multiplier = 1.0
    game.battle.battle_ended = False
    game.battle.enemy_data = None

    game.enemy_sprite = load_enemy_sprite_by_name(game, враг_имя)

    if hasattr(game, 'in_dungeon') and game.in_dungeon:
        game.exploration_in_battle = True
        print("⚔️ Бой в данже!")



    battle_data = game.battle.start_battle(враг_имя)

    game.режим = "бой"
    game.current_enemy = battle_data["enemy_name"]
    game.enemy_data = battle_data["enemy_data"]
    game.enemy_health = battle_data["enemy_health"]
    game.battle_log = battle_data["battle_log"]

    game.player_attack_timer = 0
    game.enemy_attack_timer = 0
    game.player_hit_timer = 0
    game.enemy_hit_timer = 0
    game.battle_phase = 'player_idle'

    start_battle_animation(game)
    pygame.time.wait(200)
    время.пройти_время(2)


def handle_battle_click(game, pos):
    """Обработка кликов в бою"""
    if game.battle.battle_ended:
        if hasattr(game.battle, 'victory_result') and game.battle.victory_result:
            result = game.battle.victory_result
            if isinstance(result, dict) and result.get("victory"):
                show_loot_panel(game, result["loot"], result["exp"], result["rare_item"])
                battle_victory(game)
                game.battle.victory_result = None
                return
        return

    # Клик по поясу
    if hasattr(game, 'belt_slots'):
        for slot_index, slot_rect in game.belt_slots:
            if slot_rect.collidepoint(pos):
                успех, сообщение = game.battle.use_belt_potion(slot_index)
                game.add_to_log(сообщение)
                if успех:
                    # Пьем зелье -> запускаем анимацию врага
                    game.battle_phase = 'enemy_attack_anim'
                    game.enemy_attack_timer = 15
                return

    # Кнопки Атака / Побег
    for action, rect in game.battle_buttons:
        if rect.collidepoint(pos):
            if action == "attack":
                # Если сейчас не ход игрока, игнорируем
                if getattr(game, 'battle_phase', 'player_idle') != 'player_idle':
                    return

                game.battle_phase = 'player_attack_anim'
                game.player_attack_timer = 15
                return

            elif action == "flee":
                battle_flee(game)
                return

    # Активные навыки
    if hasattr(game, 'battle_skill_buttons'):
        for skill_id, rect in game.battle_skill_buttons:
            if rect.collidepoint(pos):
                if getattr(game, 'battle_phase', 'player_idle') != 'player_idle':
                    return

                result = game.battle.use_active_skill(skill_id, game.skills_data, game.add_to_log)
                game.enemy_health = game.battle.enemy_health
                game.battle_log = game.battle.battle_log
                game.blocking = game.battle.blocking

                if isinstance(result, dict) and result.get("victory"):
                    show_loot_panel(game, result["loot"], result["exp"], result["rare_item"])
                    battle_victory(game)
                elif result == "enemy_turn":
                    game.battle_phase = 'enemy_attack_anim'
                    game.enemy_attack_timer = 15
                return


def battle_flee(game):
    """Побег из боя (GUI)"""
    успех = game.battle.battle_flee()

    if успех:
        # Если бой был в данже, возвращаемся в режим исследования
        if getattr(game, 'exploration_in_battle', False):
            game.режим = "эксплорейшн"
            game.exploration_in_battle = False
            print("🏰 Успешный побег, возвращаемся в данж")
        else:
            # Если бой был в обычной локации, возвращаемся в игру
            game.режим = "игра"
            print("🎮 Успешный побег, возвращаемся в игру")

        game.music.остановить_музыку()
        if game.music.есть_музыка(game.текущая_локация):
            game.music.переключить_плейлист(game.текущая_локация, game.игра_загружена)

        game.add_to_log("Ты сбежал с поля боя!")

    game.battle_log = game.battle.battle_log

def battle_victory(game):
    game.music.остановить_музыку()
    if game.music.есть_музыка(game.текущая_локация):
        game.music.переключить_плейлист(game.текущая_локация, game.игра_загружена)
    else:
        game.music.остановить_музыку()

    # ===== УДАЛЯЕМ МОБА (по объекту, а не по имени) =====
    if getattr(game, 'exploration_in_battle', False):
        if hasattr(game, 'current_mob') and game.current_mob:
            from entities.enemies import ЛЕСНЫЕ_БОССЫ

            # Проверяем, босс это или обычный моб
            if hasattr(game.current_mob, 'boss_name'):  # босс
                if game.current_mob in game.exploration_zone.bosses:
                    game.exploration_zone.bosses.remove(game.current_mob)
                    game.add_to_log(f"Ты победил {game.current_mob.boss_name.replace('_', ' ')}!")
                    print(f"✅ Босс {game.current_mob.boss_name} удален с карты.")
            else:  # обычный моб
                game.current_mob.is_alive = False
                if game.current_mob in game.exploration_zone.mobs:
                    game.exploration_zone.mobs.remove(game.current_mob)
                    game.add_to_log(f"Ты победил {game.current_mob.enemy_name.replace('_', ' ')}!")
                    print(f"✅ Моб {game.current_mob.enemy_name} удален с карты.")

            game.current_mob = None  # сбрасываем

    game.battle_log = []

    if getattr(game, 'exploration_in_battle', False):
        game.режим = "эксплорейшн"
        game.exploration_in_battle = False
    elif getattr(game, 'in_dungeon', False):
        game.режим = "эксплорейшн"
        game.in_dungeon = False
    elif getattr(game, 'exploration_zone', None) is not None:
        game.режим = "эксплорейшн"
    else:
        game.режим = "игра"

    game.blocking = False
    время.пройти_время(15)


def update_battle_animations(game):
    """Обновляет таймеры и УПРАВЛЯЕТ ФАЗАМИ БОЯ."""
    if not hasattr(game, 'battle_phase'):
        game.battle_phase = 'player_idle'

    # ===== ФАЗА 1: ИГРОК БЬЕТ =====
    if game.battle_phase == 'player_attack_anim':
        if game.player_attack_timer > 0:
            game.player_attack_timer -= 1
        else:
            # Замах окончен - наносим урон
            game.enemy_hit_timer = 10
            result = game.battle.player_attack()
            game.enemy_health = game.battle.enemy_health
            game.battle_log = game.battle.battle_log

            if isinstance(result, dict) and result.get("victory"):
                show_loot_panel(game, result["loot"], result["exp"], result["rare_item"])
                battle_victory(game)
                game.battle_phase = 'player_idle'
                return

            # Если враг жив - даем паузу перед его атакой
            game.battle_phase = 'enemy_wait'
            game.enemy_wait_timer = 20  # ~0.3 сек

    # ===== ФАЗА 2: ПАУЗА ПЕРЕД ВРАГОМ =====
    elif game.battle_phase == 'enemy_wait':
        game.enemy_wait_timer -= 1
        if game.enemy_wait_timer <= 0:
            game.battle_phase = 'enemy_attack_anim'
            game.enemy_attack_timer = 15

    # ===== ФАЗА 3: ВРАГ БЬЕТ =====
    elif game.battle_phase == 'enemy_attack_anim':
        if game.enemy_attack_timer > 0:
            game.enemy_attack_timer -= 1
        else:
            # Замах врага окончен - наносим урон
            game.player_hit_timer = 10
            game.battle.enemy_attack()
            game.enemy_health = game.battle.enemy_health
            game.battle_log = game.battle.battle_log

            if game.battle.battle_ended:
                # Если умер, ничего не делаем, клики заблокируются
                pass

            game.battle_phase = 'player_idle'

    # ===== ТРЯСКА =====
    if getattr(game, 'player_hit_timer', 0) > 0: game.player_hit_timer -= 1
    if getattr(game, 'enemy_hit_timer', 0) > 0: game.enemy_hit_timer -= 1