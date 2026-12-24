# 🏰 Убежище в замке

RPG-игра на Python (Pygame): 12 локаций, боевая система, крафт, торговля, квесты, навыки и синхронизация достижений с API.

**Связанные проекты:**
- 🚀 [Game API](https://github.com/Odesh-Gran/Game-API) — backend (FastAPI)
- 🌐 [Game Website](https://github.com/Odesh-Gran/Game-Website) — сайт

---

## 📋 О проекте

Полноценная 2D-RPG с открытым миром. Игрок исследует замок и окрестности, сражается с врагами, крафтит предметы, торгует с NPC, выполняет квесты и прокачивает навыки.

При запуске игра подключается к [Game API](https://github.com/Odesh-Gran/Game-API) через JWT-аутентификацию и синхронизирует достижения игрока.

---

## 🛠 Стек

- Python 3.12+
- Pygame (pygame-ce)
- pyvidplayer2 (видео-переходы, требует `ffmpeg.exe` / `ffprobe.exe` локально)
- requests (API-запросы)
- JSON (сохранения, данные)
- customtkinter (окно логина)

---

## ✨ Возможности

### Геймплей
- ✅ **12 уникальных локаций** (замок, сад, пруд, библиотека, темница, лес, склеп)
- ✅ **Боевая система**: кровотечение, оглушение, ослабление, вампиризм, ярость, контратака, критические удары
- ✅ **Статусы врагов** отображаются иконками под HP-баром с числом оставшихся ходов
- ✅ **Корона** над спрайтом мини-боссов и боссов
- ✅ **Крафт** (верстак) — оружие, броня, еда, материалы
- ✅ **Торговля** с NPC (покупка/продажа, советы торговца)
- ✅ **Квесты**: сюжетные + ежедневные
- ✅ **Навыки**: профессиональные (кулинария, алхимия, кузнечное дело) и боевые (3 ветки)
- ✅ **Данжи**: Зачарованный лес, Древний склеп (с боссами)
- ✅ **Шанс 10% на мини-босса** при обыске в обычных локациях

### Интерфейс
- ✅ Инвентарь, экипировка (оружие, броня, амулет), пояс с зельями (5 слотов)
- ✅ Карта мира с открытием локаций через барьеры
- ✅ Лог событий и боевой лог
- ✅ Музыка для каждой локации
- ✅ Видео-переходы между локациями
- ✅ UI-звуки (hover / click) для кнопок
- ✅ Тултипы на предметах, статусах, кнопках

### Сохранения и API
- ✅ **5 слотов сохранений** (JSON)
- ✅ **Удаление сохранений** с подтверждением
- ✅ **Синхронизация достижений** с [Game API](https://github.com/Odesh-Gran/Game-API) (JWT)
- ✅ **Авто-логин** через `token.json`

---

## 🏗 Структура проекта

Проект имеет модульную архитектуру: сущности, игровые системы и интерфейс разделены по отдельным пакетам.

```
game/
├── gui_game.py # Главный файл (UI + игровой цикл)
├── config.py # Настройки (размер экрана, цвета, шрифты)
├── game_api.py # Клиент для Game API
├── token.json # Токен авторизации (в .gitignore)
├── remembered_account.json # Сохранённый логин (в .gitignore)
├── test_balance.py # Тесты баланса
│
├── entities/ # Игровые сущности
│ ├── player.py # Логика игрока (статы, здоровье, мана, опыт)
│ ├── enemies.py # Враги, мини-боссы, боссы
│ ├── items.py # Предметы и их свойства
│ └── locations.py # Описание локаций
│
├── systems/ # Игровые механики
│ ├── battle_system.py # Боевая система
│ ├── inventory_system.py # Инвентарь и экипировка
│ ├── quest_system.py # Квесты (сюжетные + ежедневные)
│ ├── crafting.py # Рецепты крафта
│ ├── merchant.py # NPC-торговцы
│ ├── barriers.py # Блокировки локаций
│ ├── time_system.py # Игровое время (день/ночь)
│ ├── classes.py # Классы (Воин, Маг, Вор)
│ ├── exploration.py # Исследование данжей
│ ├── randomizer.py # Рандомизация событий + шанс на мини-босса
│ ├── audio.py # Менеджер музыки
│ ├── video_manager.py # Менеджер видео-переходов
│ ├── loot_manager.py # Управление лутом
│ ├── rest_system.py # Отдых в убежище
│ ├── search_system.py # Обыск локаций
│ ├── skills_system.py # Навыки и их эффекты
│ ├── sound_manager.py # Менеджер боевых звуков
│ └── log_flavor.py # Атмосферные фразы для лога
│
├── ui/ # Интерфейс
│ ├── battle_ui.py # Отрисовка боя (статусы, корона)
│ ├── battle_intro.py # Анимация начала боя
│ ├── inventory_ui.py # Инвентарь
│ ├── skills_menu.py # Меню навыков
│ ├── save_menus.py # Меню сохранений (с удалением)
│ ├── quest_tracker.py # Трекер квестов
│ ├── quests_menu.py # Книга квестов
│ ├── map_ui.py # Карта мира
│ ├── trade_ui.py # Торговля
│ ├── chest_ui.py # Сундук
│ ├── crafting_ui.py # Верстак
│ ├── hud.py # HUD (статус, локация, действия)
│ ├── main_menu.py # Главное меню
│ ├── widgets.py # Вспомогательные виджеты + UI-звуки
│ ├── sprites.py # Спрайты
│ ├── tk_login.py # Окно логина (customtkinter)
│ ├── dialogs/ # Диалоговые окна
│ │ ├── exit_dialog.py
│ │ ├── exit_confirmation.py
│ │ └── save_confirmation.py
│ └── panels/ # Панели
│ ├── loot_panel.py
│ ├── search_bar.py
│ ├── quests_panel.py
│ └── log_panel.py
│
├── loaders/ # Загрузчики
│ ├── skill_loader.py # Загрузка навыков
│ ├── asset_loader.py # Загрузка ресурсов
│ └── save_manager.py # Сохранения + удаление
│
├── data/ # Игровые данные (JSON)
│ ├── skills.json
│ └── quests.json
│
├── assets/ # Ресурсы
│ ├── backgrounds/
│ ├── music/
│ ├── videos/
│ ├── player/
│ ├── enemy/
│ ├── items/
│ ├── ui/
│ │ ├── buttons/
│ │ └── status/ # Иконки статусов (bleed, stun, weaken)
│ ├── skills/
│ ├── dungeon/
│ ├── cards/
│ └── sounds/
│ ├── combat/
│ └── ui/ # hover.wav, click.wav
│
└── saves/ # Сохранения (5 слотов, в .gitignore)
```

---

## 🚀 Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/Odesh-Gran/RPG_Pygame_Game.git
cd RPG_Pygame_Game
```

### 2. Установить зависимости

```bash
pip install pygame pyvidplayer2 requests customtkinter
```

### 3. Положить `ffmpeg.exe` и `ffprobe.exe` в корень проекта

Они **не в репозитории** (в `.gitignore` — превышают лимит GitHub 100 МБ). Скачайте с [ffmpeg.org](https://ffmpeg.org/download.html) и положите рядом с `gui_game.py`.

### 4. Запустить игру

```bash
python gui_game.py
```
---

## 🎮 Управление

- **WASD / стрелки** — движение в данжах
- **ЛКМ** — выбор, действия, бой
- **F11** — полноэкранный режим
- **ESC** — выход из меню/диалога

---

## 🔗 Связанные проекты

- 🚀 [Game API](https://github.com/Odesh-Gran/Game-API) — backend (FastAPI, JWT)
- 🌐 [Game Website](https://github.com/Odesh-Gran/Game-Website) — сайт с достижениями

---

## 👤 Автор

**Олег** — студент 2 курса ИТ (ИБ)  
GitHub: [@Odesh-Gran](https://github.com/Odesh-Gran)

## Что изменено

| Что | Было | Стало |
|---|---|---|
| `login_screen.py` | Указан в структуре | Заменён на `tk_login.py` (customtkinter) |
| `dialogs/` | Только `exit_dialog.py` | Добавлены `exit_confirmation.py`, `save_confirmation.py` |
| `ui/` | Нет `quests_menu.py`, `tk_login.py` | Добавлены |
| `systems/` | Нет `sound_manager.py`, `log_flavor.py` | Добавлены |
| `assets/ui/` | Без `status/` | Добавлен `status/` (bleed, stun, weaken) |
| `assets/sounds/` | Без `ui/` | Добавлен `ui/` (hover, click) |
| Возможности | Нет статусов, короны, удаления сохранений, UI-звуков | Добавлены |
| Шанс мини-босса | Не указан | Указан 10% |
| `ffmpeg.exe` | Не упомянут | Указано, что не в репозитории, скачать отдельно |
| `token.json` | Указан в структуре | Помечен как «в .gitignore» |
| `remembered_account.json` | Не указан | Добавлен |
| `test_balance.py` | Не указан | Добавлен |
| Управление | Без ПКМ и колеса | Добавлены |
| Стек | Без `customtkinter` | Добавлен |