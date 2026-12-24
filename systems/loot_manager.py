def show_loot_panel(game, items, exp, rare_item=None):
    """Показывает выезжающую панель с лутом"""
    game.loot_panel_active = True
    game.loot_items = list(items) if items else []
    game.loot_exp = exp
    game.loot_rare_item = rare_item
    game.loot_animation_progress = 0
    print(f"Панель лута открыта: {game.loot_items}, опыт: {exp}")


def close_loot_panel(game):
    """Закрывает панель лута и добавляет предметы в инвентарь"""
    print(f"\nclose_loot_panel вызвана")
    print(f"   loot_items: {getattr(game, 'loot_items', [])}")
    print(f"   loot_exp: {getattr(game, 'loot_exp', 0)}")

    for item in getattr(game, 'loot_items', []):
        game.inventory.add_item(item)
        game.add_to_log(f"Получен: {item}")

    rare = getattr(game, 'loot_rare_item', None)
    if rare:
        game.inventory.add_item(rare)
        game.add_to_log(f"РЕДКИЙ ДРОП: {rare}!")

    from entities.player import игрок as глобальный_игрок, изменить_уровень

    глобальный_игрок.update(game.игрок)
    глобальный_игрок["опыт"] += getattr(game, 'loot_exp', 0)
    game.add_to_log(f"+{game.loot_exp} опыта")

    изменить_уровень()
    game.игрок.update(глобальный_игрок)

    game.loot_panel_active = False
    game.loot_items = []
    game.loot_exp = 0
    game.loot_rare_item = None
    game.loot_animation_progress = 0
    print("   Панель лута закрыта")