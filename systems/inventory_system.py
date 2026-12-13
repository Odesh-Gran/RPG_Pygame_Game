# systems/inventory_system.py

INVENTORY_SIZE = 45
BELT_SIZE = 5

# Максимальный размер стека по умолчанию
DEFAULT_MAX_STACK = 99

ARMOR_STATS = (
    "сила", "ловкость", "стойкость", "интеллект",
    "кулинария", "алхимия", "кузнечное_дело",
)


def _get_stack_info(item):
    """Возвращает (max_stack, стакается_ли) для предмета."""
    from entities import items as предметы
    данные = предметы.предметы.get(item, {})
    макс = данные.get("макс_стек", DEFAULT_MAX_STACK)
    # Оружие/броня/амулеты/книги — не стакаются
    if данные.get("тип") in ("оружие", "броня", "амулет", "аксессуар", "книга"):
        return 1, False
    return макс, True


class InventorySystem:
    """Инвентарь на слотах. Слот = None или (item, count)."""

    def __init__(self, player, item_icons=None):
        self.player = player
        self.item_icons = item_icons or {}
        self.inventory_items = []
        self.inventory_back = None
        self.inventory_animation_progress = 0

        self.drag_item = None
        self.drag_from_index = None

        # --- Нормализация слотов ---
        if not isinstance(self.player.get("слоты"), list):
            self.player["слоты"] = [None] * INVENTORY_SIZE
        else:
            # Миграция старого формата (item) → (item, count)
            self.player["слоты"] = self._migrate_slots(self.player["слоты"])
            # Дополняем до INVENTORY_SIZE
            if len(self.player["слоты"]) != INVENTORY_SIZE:
                слоты = self.player["слоты"][:INVENTORY_SIZE]
                слоты += [None] * (INVENTORY_SIZE - len(слоты))
                self.player["слоты"] = слоты

        # --- Пояс ---
        if not isinstance(self.player.get("пояс"), list):
            self.player["пояс"] = [None] * BELT_SIZE
        else:
            # 👇 Миграция: если пояс хранит (item, count) — распаковать в item
            новый_пояс = []
            for s in self.player["пояс"]:
                if s is None:
                    новый_пояс.append(None)
                elif isinstance(s, tuple) and len(s) == 2:
                    item, count = s
                    for _ in range(count):
                        if len(новый_пояс) < BELT_SIZE:
                            новый_пояс.append(item)
                else:
                    новый_пояс.append(s)
            # Дополняем до BELT_SIZE
            новый_пояс = новый_пояс[:BELT_SIZE]
            новый_пояс += [None] * (BELT_SIZE - len(новый_пояс))
            self.player["пояс"] = новый_пояс

        if "инвентарь" not in self.player or not isinstance(self.player["инвентарь"], list):
            self.player["инвентарь"] = []

        self._sync_inventory()

    # ==========================================================================
    #  МИГРАЦИЯ СТАРОГО ФОРМАТА
    # ==========================================================================
    @staticmethod
    def _migrate_slots(слоты):
        """Старый формат: [item, item, None] → [(item, 1), (item, 1), None]."""
        результат = []
        for s in слоты:
            if s is None:
                результат.append(None)
            elif isinstance(s, tuple) and len(s) == 2 and isinstance(s[1], int):
                результат.append(s)  # уже новый формат
            else:
                результат.append((s, 1))  # старый формат → (item, 1)
        return результат

    # ==========================================================================
    #  БАЗОВЫЕ ОПЕРАЦИИ
    # ==========================================================================
    def add_item(self, item, count=1):
        """Добавляет предмет с учётом стаков. True — если всё поместилось."""
        if item is None or count <= 0:
            return False
        макс_стек, стакается = _get_stack_info(item)
        слоты = self.player["слоты"]
        остаток = count

        # 1) Сначала доливаем в существующие стеки
        if стакается:
            for i in range(len(слоты)):
                if остаток <= 0:
                    break
                s = слоты[i]
                if s is None:
                    continue
                s_item, s_count = s
                if s_item == item and s_count < макс_стек:
                    добавить = min(макс_стек - s_count, остаток)
                    слоты[i] = (s_item, s_count + добавить)
                    остаток -= добавить

        # 2) Затем создаём новые стеки в пустых слотах
        for i in range(len(слоты)):
            if остаток <= 0:
                break
            if слоты[i] is None:
                добавить = min(макс_стек, остаток)
                слоты[i] = (item, добавить)
                остаток -= добавить

        self._sync_inventory()
        return остаток == 0

    def remove_item(self, item, count=1):
        """Удаляет count предметов. True — если удалено всё."""
        if item is None or count <= 0:
            return False
        слоты = self.player["слоты"]
        остаток = count

        for i in range(len(слоты)):
            if остаток <= 0:
                break
            s = слоты[i]
            if s is None:
                continue
            s_item, s_count = s
            if s_item != item:
                continue
            убрать = min(s_count, остаток)
            новое = s_count - убрать
            слоты[i] = (s_item, новое) if новое > 0 else None
            остаток -= убрать

        self._sync_inventory()
        return остаток == 0

    def count_item(self, item):
        """Суммарное количество предмета по всем слотам."""
        if item is None:
            return 0
        всего = 0
        for s in self.player["слоты"]:
            if s is not None and s[0] == item:
                всего += s[1]
        return всего

    def has_item(self, item, count=1):
        return self.count_item(item) >= count

    def get_inventory_dict(self):
        """{предмет: количество} — для крафта/торговли."""
        счёт = {}
        for s in self.player["слоты"]:
            if s is not None:
                счёт[s[0]] = счёт.get(s[0], 0) + s[1]
        return счёт

    def get_items_list(self):
        """Плоский список предметов с учётом количества (для совместимости)."""
        результат = []
        for s in self.player["слоты"]:
            if s is not None:
                результат.extend([s[0]] * s[1])
        return результат

    def _sync_inventory(self):
        """Обновляет player['инвентарь'] (плоский кэш) из слотов."""
        self.player["инвентарь"] = self.get_items_list()

    # ==========================================================================
    #  ПЕРЕТАСКИВАНИЕ
    # ==========================================================================
    def swap_slots(self, i1, i2):
        """Меняет местами содержимое двух слотов (стеки целиком)."""
        слоты = self.player["слоты"]
        if i1 == i2:
            return False
        if 0 <= i1 < len(слоты) and 0 <= i2 < len(слоты):
            слоты[i1], слоты[i2] = слоты[i2], слоты[i1]
            self._sync_inventory()
            return True
        return False

    def merge_or_swap(self, i1, i2):
        """Drop одного стека на другой: если предмет тот же — сливаем, иначе меняем местами.

        Всегда возвращает (успех: bool, сообщение: str).
        """
        слоты = self.player["слоты"]
        if i1 == i2 or not (0 <= i1 < len(слоты) and 0 <= i2 < len(слоты)):
            return False, ""
        s1, s2 = слоты[i1], слоты[i2]
        if s1 is None:
            return False, ""

        # Если целевой пуст — просто перемещаем
        if s2 is None:
            слоты[i2], слоты[i1] = s1, None
            self._sync_inventory()
            return True, f"Перемещено: {i1} → {i2}"  # ✅ кортеж

        item1, count1 = s1
        item2, count2 = s2
        макс_стек, стакается = _get_stack_info(item1)

        # Если тот же предмет и стакается — сливаем
        if item1 == item2 and стакается:
            добавить = min(макс_стек - count2, count1)
            if добавить > 0:
                count2 += добавить
                count1 -= добавить
                слоты[i2] = (item2, count2)
                слоты[i1] = (item1, count1) if count1 > 0 else None
                self._sync_inventory()
                return True, f"Слито: {item1} ×{добавить}"

        # Иначе — меняем местами
        слоты[i1], слоты[i2] = слоты[i2], слоты[i1]
        self._sync_inventory()
        return True, f"Перемещено: {i1} → {i2}"  # ✅ кортеж

    # ==========================================================================
    #  ИСПОЛЬЗОВАНИЕ
    # ==========================================================================
    def use_item(self, item):
        from entities import items as предметы

        if self.count_item(item) <= 0:
            return False, "Предмета нет"

        данные = предметы.предметы.get(item, {})
        item_type = данные.get("тип")

        if item_type in ("еда", "алхимия"):
            return self._use_consumable(item, данные)
        elif item_type == "броня":
            return self.equip_armor(item)
        elif item_type == "книга":
            from entities.player import проверить_и_повысить_навык
            навык = данные.get("навык", "кулинария")
            повышение = данные.get("повышение", 5)
            успех, _, сообщение = проверить_и_повысить_навык(навык, повышение)
            if успех:
                self.remove_item(item, 1)
            return успех, сообщение
        elif item_type in ("аксессуар", "амулет"):
            return self.equip_amulet(item)
        elif item_type == "оружие":
            return self.equip_weapon(item)
        return False, f"Неизвестный тип: {item_type}"

    def _use_consumable(self, item, данные):
        from entities.player import восстановить_сытость, восстановить_жажду
        части = []

        тип = данные.get("тип")
        бонус = self.player.get("алхимия", 0) if тип == "алхимия" else self.player.get("кулинария", 0)

        if "здоровье" in данные:
            баз = данные["здоровье"]
            леч = баз + бонус if баз > 0 else баз
            старое = self.player["здоровье"]
            self.player["здоровье"] = min(self.player["здоровье"] + леч, self.player["макс_здоровье"])
            вылечено = self.player["здоровье"] - старое
            if вылечено != 0:
                части.append(f"{вылечено:+d} HP")

        if данные.get("сытость", 0) > 0:
            восстановить_сытость(self.player, данные["сытость"])
            части.append(f"+{данные['сытость']} сытости")

        if данные.get("жажда", 0) > 0:
            восстановить_жажду(self.player, данные["жажда"])
            части.append(f"+{данные['жажда']} жажды")

        if "мана" in данные:
            старое = self.player.get("мана", 0)
            макс_мана = self.player.get("макс_мана", 50)
            self.player["мана"] = min(макс_мана, старое + данные["мана"] + бонус)
            реально = self.player["мана"] - старое
            if реально > 0:
                части.append(f"+{реально} маны")

        if not части:
            return False, "Нечего восстанавливать"

        self.remove_item(item, 1)
        return True, "Использовано: " + ", ".join(части)

    # ==========================================================================
    #  ЭКИПИРОВКА
    # ==========================================================================
    def equip_weapon(self, item):
        if self.count_item(item) <= 0:
            return False, "Предмета нет"
        старое = self.player.get("оружие")
        if старое:
            if not self.add_item(старое, 1):
                return False, "Нет места в инвентаре для старого оружия"
        self.remove_item(item, 1)
        self.player["оружие"] = item
        return True, f"Экипирован {item}"

    def equip_armor(self, item):
        from entities import items as предметы
        данные = предметы.предметы.get(item, {})
        if данные.get("тип") != "броня":
            return False, "Это не броня"
        if self.count_item(item) <= 0:
            return False, "Предмета нет"

        старая = self.player.get("броня")
        if старая:
            if not self.add_item(старая, 1):
                return False, "Нет места в инвентаре для старой брони"
            старые_данные = предметы.предметы.get(старая, {})
            for attr in ARMOR_STATS:
                if attr in старые_данные:
                    self.player[attr] = self.player.get(attr, 0) - старые_данные[attr]
            self.player["броня"] = None

        self.remove_item(item, 1)
        self.player["броня"] = item
        for attr in ARMOR_STATS:
            if attr in данные:
                self.player[attr] = self.player.get(attr, 0) + данные[attr]
        self.update_max_health()
        return True, f"Надета {item} (защита +{данные.get('защита', 0)})"

    def equip_amulet(self, item):
        from entities import items as предметы
        данные = предметы.предметы.get(item, {})
        if данные.get("тип") not in ("аксессуар", "амулет"):
            return False, "Это не амулет"
        if self.count_item(item) <= 0:
            return False, "Предмета нет"

        старая = self.player.get("амулет")
        if старая:
            if not self.add_item(старая, 1):
                return False, "Нет места в инвентаре для старого амулета"
            self.player["амулет"] = None

        self.remove_item(item, 1)
        self.player["амулет"] = item
        self.update_amulet_effect()
        return True, f"Надет {item}"

    def update_amulet_effect(self):
        амулет = self.player.get("амулет")
        self.player["вампиризм"] = False
        self.player["сила_бонус"] = 0
        self.player["здоровье_бонус"] = 0
        if not амулет:
            self.update_max_health()
            return
        from entities import items as предметы
        данные = предметы.предметы.get(амулет, {})
        эффект = данные.get("эффект")
        if эффект == "вампиризм":
            self.player["вампиризм"] = True
        elif эффект == "сила":
            self.player["сила_бонус"] = данные.get("сила_бонус", 3)
        elif эффект == "здоровье":
            self.player["здоровье_бонус"] = данные.get("здоровье_бонус", 20)
        self.update_max_health()

    # ==========================================================================
    #  ПОЯС
    # ==========================================================================
    def add_to_belt(self, item):
        """Кладёт ОДИН предмет в первый свободный слот пояса. True — успех.

        Пояс хранит item (строку), а не (item, count). 1 слот = 1 предмет.
        """
        from entities import items as предметы
        данные = предметы.предметы.get(item, {})
        if данные.get("тип") not in ("еда", "алхимия"):
            return False

        if not isinstance(self.player.get("пояс"), list):
            self.player["пояс"] = [None] * BELT_SIZE
        пояс = self.player["пояс"]
        while len(пояс) < BELT_SIZE:
            пояс.append(None)

        for i in range(BELT_SIZE):
            if пояс[i] is None:
                пояс[i] = item  # 👈 строка, не кортеж
                return True
        return False

    def remove_from_belt(self, index):
        """Снимает предмет с пояса. Возвращает item (строку) или None."""
        пояс = self.player.get("пояс", [])
        if 0 <= index < len(пояс) and пояс[index] is not None:
            item = пояс[index]
            пояс[index] = None
            return item
        return None

    # ==========================================================================
    #  HP
    # ==========================================================================
    def update_max_health(self):
        стойкость = self.player.get("стойкость", 0) + self.player.get("стойкость_бонус", 0)
        макс = 10 + стойкость * 10
        макс += self.player.get("здоровье_бонус", 0)
        макс += self.player.get("пассивные_бонусы", {}).get("hp", 0)
        self.player["макс_здоровье"] = макс
        if self.player["здоровье"] > макс:
            self.player["здоровье"] = макс