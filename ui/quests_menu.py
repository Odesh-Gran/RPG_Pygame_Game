# ui/quests_menu.py
import pygame
from config import *
from ui.widgets import play_ui_sound


# ===== НАСТРОЙКИ КНИГИ =====
BOOK_W = 1200
BOOK_H = 780
BOOK_X = (WIDTH - BOOK_W) // 2
BOOK_Y = (HEIGHT - BOOK_H) // 2
SPINE_W = 16
PAGE_PAD = 30

LEFT_X = BOOK_X + PAGE_PAD
LEFT_Y = BOOK_Y + 90
LEFT_W = BOOK_W // 2 - PAGE_PAD * 2
LEFT_H = BOOK_H - 90 - 90
ITEM_H = 56
ITEM_GAP = 8
VISIBLE_ROWS = (LEFT_H + ITEM_GAP) // (ITEM_H + ITEM_GAP)

RIGHT_X = BOOK_X + BOOK_W // 2 + SPINE_W // 2 + PAGE_PAD
RIGHT_Y = BOOK_Y + 90
RIGHT_W = BOOK_W // 2 - SPINE_W // 2 - PAGE_PAD * 2
RIGHT_H = BOOK_H - 90 - 90

TAB_W = 150
TAB_H = 56
TAB_GAP = 10
TAB_X = BOOK_X - TAB_W + 10


def _hover_sound(self, key, is_hover):
    """Проигрывает hover-звук при входе курсора на элемент."""
    if not hasattr(self, '_hover_rects'):
        self._hover_rects = set()
    was_hover = key in self._hover_rects
    if is_hover and not was_hover:
        play_ui_sound("hover", volume=0.35)
    if is_hover:
        self._hover_rects.add(key)
    else:
        self._hover_rects.discard(key)


def _draw_book(self):
    """Рисует раскрытую книгу (фон, корешок, страницы)."""
    shadow = pygame.Surface((BOOK_W + 40, BOOK_H + 40), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, 120), shadow.get_rect(), border_radius=20)
    self.screen.blit(shadow, (BOOK_X - 20, BOOK_Y - 10))

    left_rect = pygame.Rect(BOOK_X, BOOK_Y, BOOK_W // 2, BOOK_H)
    pygame.draw.rect(self.screen, (230, 220, 190), left_rect, border_radius=6)
    right_rect = pygame.Rect(BOOK_X + BOOK_W // 2, BOOK_Y, BOOK_W // 2, BOOK_H)
    pygame.draw.rect(self.screen, (235, 225, 195), right_rect, border_radius=6)

    spine = pygame.Rect(BOOK_X + BOOK_W // 2 - SPINE_W // 2, BOOK_Y, SPINE_W, BOOK_H)
    pygame.draw.rect(self.screen, (120, 90, 60), spine)
    pygame.draw.line(self.screen, (90, 65, 40),
                     (spine.x + 3, BOOK_Y), (spine.x + 3, BOOK_Y + BOOK_H), 1)
    pygame.draw.line(self.screen, (160, 130, 90),
                     (spine.right - 3, BOOK_Y), (spine.right - 3, BOOK_Y + BOOK_H), 1)

    pygame.draw.rect(self.screen, (90, 65, 40), pygame.Rect(BOOK_X, BOOK_Y, BOOK_W, BOOK_H),
                     3, border_radius=6)


def _wrap_text(text, max_width, font):
    """Разбивает текст на строки по ширине."""
    words = text.split()
    lines = []
    current = ""
    for w in words:
        test = (current + " " + w).strip()
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines


def draw_quests_menu(self):
    """Книга квестов: закладки слева, список слева, детали справа."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    self.screen.blit(overlay, (0, 0))

    _draw_book(self)

    # ===== ЗАКЛАДКИ (выступают слева) =====
    tabs = [
        ("сюжетные", "Сюжетные", (180, 90, 70)),
        ("дополнительные", "Дополнительные", (90, 140, 180)),
        ("ежедневные", "Ежедневные", (160, 140, 70)),
    ]
    self.quests_tab_buttons = []
    tab_y = BOOK_Y + 90
    mouse_pos = pygame.mouse.get_pos()

    for key, label, color in tabs:
        rect = pygame.Rect(TAB_X, tab_y, TAB_W, TAB_H)
        active = (self.quests_tab == key)
        hover = rect.collidepoint(mouse_pos)
        _hover_sound(self, ("quest_tab", key), hover)

        bg = color if active else tuple(max(0, c - 50) for c in color)
        if hover and not active:
            bg = tuple(min(255, c + 20) for c in bg)
        pygame.draw.rect(self.screen, bg, rect, border_radius=6)
        pygame.draw.rect(self.screen, (90, 65, 40), rect, 2, border_radius=6)
        text = self.font_small.render(label, True, (255, 245, 230) if active else (220, 210, 190))
        self.screen.blit(text, (rect.centerx - text.get_width() // 2,
                                rect.centery - text.get_height() // 2))
        self.quests_tab_buttons.append((key, rect))
        tab_y += TAB_H + TAB_GAP

    # ===== СПИСОК КВЕСТОВ (левая страница) =====
    квесты = self.quest_system.получить_квесты_для_отображения(self.игрок, self.quests_tab)

    if not hasattr(self, "quests_scroll"):
        self.quests_scroll = 0
    max_scroll = max(0, len(квесты) - VISIBLE_ROWS)
    self.quests_scroll = max(0, min(self.quests_scroll, max_scroll))

    if not hasattr(self, "quests_selected"):
        self.quests_selected = квесты[0]["id"] if квесты else None

    left_rect = pygame.Rect(LEFT_X, LEFT_Y, LEFT_W, LEFT_H)
    prev_clip = self.screen.get_clip()
    self.screen.set_clip(left_rect)

    self.quests_item_buttons = []
    for i in range(self.quests_scroll, min(len(квесты), self.quests_scroll + VISIBLE_ROWS + 1)):
        квест = квесты[i]
        row = i - self.quests_scroll
        y = LEFT_Y + row * (ITEM_H + ITEM_GAP)
        rect = pygame.Rect(LEFT_X, y, LEFT_W, ITEM_H)

        статус = квест["статус"]
        цвет = {
            "доступен": (60, 50, 30),
            "активен": (150, 110, 20),
            "выполнен": (40, 110, 40),
            "заблокирован": (120, 110, 100),
        }.get(статус, (60, 50, 30))

        selected = (self.quests_selected == квест["id"])
        hover = rect.collidepoint(mouse_pos)
        _hover_sound(self, ("quest_row", квест["id"]), hover)

        if selected:
            bg = (200, 180, 140)
        elif hover:
            bg = (220, 205, 170)
        else:
            bg = (210, 195, 160)
        pygame.draw.rect(self.screen, bg, rect, border_radius=6)
        pygame.draw.rect(self.screen, цвет, rect, 2, border_radius=6)

        name = self.font_medium.render(квест["название"], True, цвет)
        self.screen.blit(name, (rect.x + 14, rect.y + 8))

        st = self.font_small.render(f"[{статус}]", True, цвет)
        self.screen.blit(st, (rect.right - st.get_width() - 14, rect.y + 10))

        self.quests_item_buttons.append((квест["id"], rect))

    self.screen.set_clip(prev_clip)

    if max_scroll > 0:
        track = pygame.Rect(LEFT_X + LEFT_W + 6, LEFT_Y, 8, LEFT_H)
        pygame.draw.rect(self.screen, (190, 175, 140), track, border_radius=4)
        thumb_h = max(30, int(LEFT_H * VISIBLE_ROWS / len(квесты)))
        thumb_y = LEFT_Y + int((LEFT_H - thumb_h) * (self.quests_scroll / max_scroll))
        thumb = pygame.Rect(track.x, thumb_y, 8, thumb_h)
        pygame.draw.rect(self.screen, (120, 95, 60), thumb, border_radius=4)

    # ===== ДЕТАЛИ КВЕСТА (правая страница) =====
    выбранный = None
    for к in квесты:
        if к["id"] == self.quests_selected:
            выбранный = к
            break

    if выбранный:
        title = self.font_large.render(выбранный["название"], True, (70, 45, 25))
        self.screen.blit(title, (RIGHT_X, RIGHT_Y))

        статус = выбранный["статус"]
        цвет = {
            "доступен": (60, 50, 30),
            "активен": (150, 110, 20),
            "выполнен": (40, 110, 40),
            "заблокирован": (120, 110, 100),
        }.get(статус, (60, 50, 30))
        st = self.font_small.render(f"[{статус}]", True, цвет)
        self.screen.blit(st, (RIGHT_X + RIGHT_W - st.get_width(), RIGHT_Y + 6))

        pygame.draw.line(self.screen, (120, 100, 70),
                         (RIGHT_X, RIGHT_Y + 44), (RIGHT_X + RIGHT_W, RIGHT_Y + 44), 1)

        desc = выбранный.get("описание", "")
        lines = _wrap_text(desc, RIGHT_W, self.font_small)
        line_y = RIGHT_Y + 58
        for line in lines[:8]:
            surf = self.font_small.render(line, True, (70, 55, 35))
            self.screen.blit(surf, (RIGHT_X, line_y))
            line_y += 22

        # ===== НАГРАДА =====
        награда = self.quest_system.квесты.get(выбранный["id"], {}).get("награда", {})
        if награда:
            line_y += 10
            rew_title = self.font_medium.render("Награда:", True, (70, 45, 25))
            self.screen.blit(rew_title, (RIGHT_X, line_y))
            line_y += 28

            if "опыт" in награда:
                t = self.font_small.render(f"Опыт: +{награда['опыт']}", True, (90, 75, 55))
                self.screen.blit(t, (RIGHT_X + 10, line_y))
                line_y += 22
            if "монеты" in награда:
                t = self.font_small.render(f"Монеты: +{награда['монеты']}", True, (90, 75, 55))
                self.screen.blit(t, (RIGHT_X + 10, line_y))
                line_y += 22
            if "предметы" in награда:
                for предмет in награда["предметы"]:
                    t = self.font_small.render(f"Предмет: {предмет}", True, (90, 75, 55))
                    self.screen.blit(t, (RIGHT_X + 10, line_y))
                    line_y += 22

        # ===== КНОПКА "ПРИНЯТЬ" =====
        btn_w, btn_h = 220, 50
        btn_rect = pygame.Rect(RIGHT_X + RIGHT_W // 2 - btn_w // 2,
                               BOOK_Y + BOOK_H - 130, btn_w, btn_h)
        can_accept = (статус == "доступен")
        hover = btn_rect.collidepoint(mouse_pos) and can_accept
        _hover_sound(self, ("quest_accept",), hover)

        if can_accept:
            bg = (150, 120, 60) if hover else (130, 100, 50)
            text_color = (255, 245, 225)
            label = "Принять квест"
        elif статус == "активен":
            bg = (100, 100, 100)
            text_color = (180, 180, 180)
            label = "Уже активен"
        elif статус == "выполнен":
            bg = (60, 110, 60)
            text_color = (200, 230, 200)
            label = "Выполнен"
        else:
            bg = (90, 85, 80)
            text_color = (150, 145, 140)
            label = "Заблокирован"

        pygame.draw.rect(self.screen, bg, btn_rect, border_radius=8)
        pygame.draw.rect(self.screen, (90, 65, 40), btn_rect, 2, border_radius=8)
        btn_text = self.font_medium.render(label, True, text_color)
        self.screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2,
                                    btn_rect.centery - btn_text.get_height() // 2))
        self.quests_accept_button = btn_rect if can_accept else None
    else:
        empty = self.font_medium.render("Выбери квест слева", True, (120, 100, 70))
        self.screen.blit(empty, (RIGHT_X + RIGHT_W // 2 - empty.get_width() // 2,
                                 RIGHT_Y + 40))
        self.quests_accept_button = None

    # ===== Кнопка "Назад" =====
    back_w, back_h = 180, 46
    back_rect = pygame.Rect(BOOK_X + PAGE_PAD, BOOK_Y + BOOK_H - 60, back_w, back_h)
    back_hover = back_rect.collidepoint(mouse_pos)
    _hover_sound(self, ("quest_back",), back_hover)

    pygame.draw.rect(self.screen, (190, 150, 100) if back_hover else (170, 130, 85),
                     back_rect, border_radius=6)
    pygame.draw.rect(self.screen, (90, 65, 40), back_rect, 2, border_radius=6)
    back_text = self.font_medium.render("Назад", True, (60, 40, 20))
    self.screen.blit(back_text, (back_rect.centerx - back_text.get_width() // 2,
                                 back_rect.centery - back_text.get_height() // 2))
    self.quests_back_button = back_rect


def handle_quests_menu_click(self, pos):
    """Обработка кликов в окне квестов."""
    if hasattr(self, "quests_tab_buttons"):
        for key, rect in self.quests_tab_buttons:
            if rect.collidepoint(pos):
                play_ui_sound("click", volume=0.5)
                self.quests_tab = key
                self.quests_scroll = 0
                self.quests_selected = None
                return

    if hasattr(self, "quests_back_button") and self.quests_back_button.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        self.режим = "игра"
        return

    if hasattr(self, "quests_item_buttons"):
        for quest_id, rect in self.quests_item_buttons:
            if rect.collidepoint(pos):
                play_ui_sound("click", volume=0.5)
                self.quests_selected = quest_id
                return

    if hasattr(self, "quests_accept_button") and self.quests_accept_button \
            and self.quests_accept_button.collidepoint(pos):
        play_ui_sound("click", volume=0.5)
        if self.quests_selected:
            успех, сообщение = self.quest_system.добавить_квест(self.игрок, self.quests_selected)
            self.add_to_log(сообщение)
        return