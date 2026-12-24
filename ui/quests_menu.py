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

# ===== ПИКСЕЛЬНАЯ ПАЛИТРА КНИГИ =====
PAGE_LIGHT = (238, 228, 200)
PAGE_MID = (224, 212, 182)
PAGE_DARK = (198, 184, 152)
PAGE_EDGE = (150, 132, 100)
PAGE_LINE = (176, 160, 128)
COVER_DARK = (74, 48, 28)
COVER_MID = (104, 70, 42)
COVER_LIGHT = (140, 98, 60)
SPINE_DARK = (58, 38, 22)
SPINE_LIGHT = (96, 66, 40)
GOLD = (196, 160, 84)
GOLD_DARK = (138, 108, 52)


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


def _px_rect(surf, color, rect, px=3):
    """Пиксельный прямоугольник: скругления имитируются ступенчатыми срезами углов."""
    x, y, w, h = rect
    if w <= 0 or h <= 0:
        return
    pygame.draw.rect(surf, color, (x + px, y, w - px * 2, h))
    pygame.draw.rect(surf, color, (x, y + px, w, h - px * 2))
    pygame.draw.rect(surf, color, (x + px // 2, y + px // 2, w - px, h - px))


def _px_frame(surf, color, rect, px=3, t=2):
    """Пиксельная рамка по контуру (ступенчатые углы)."""
    x, y, w, h = rect
    pygame.draw.rect(surf, color, (x + px, y, w - px * 2, t))
    pygame.draw.rect(surf, color, (x + px, y + h - t, w - px * 2, t))
    pygame.draw.rect(surf, color, (x, y + px, t, h - px * 2))
    pygame.draw.rect(surf, color, (x + w - t, y + px, t, h - px * 2))
    # ступеньки углов
    for cx, cy in ((x + px, y + px), (x + w - px - t, y + px),
                   (x + px, y + h - px - t), (x + w - px - t, y + h - px - t)):
        pygame.draw.rect(surf, color, (cx, cy, t, t))


def _draw_page_lines(surf, rect, line_h=26, margin=18, color=PAGE_LINE):
    """Полосы-«строки текста» на странице (имитация печатного текста)."""
    x, y, w, h = rect
    yy = y + margin
    i = 0
    while yy + 4 < y + h - margin:
        # длина полосы «плавает», как у реального текста
        width = w - margin * 2 - (i * 37 % 90)
        if width < w * 0.35:
            width = w - margin * 2
        pygame.draw.rect(surf, color, (x + margin, yy, width, 4))
        # короткая строка-«абзац»
        if i % 7 == 6:
            pygame.draw.rect(surf, color, (x + margin, yy + 10, int(width * 0.55), 4))
            yy += line_h + 10
        else:
            yy += line_h
        i += 1


def _draw_book(self):
    """Рисует раскрытую книгу в пиксельном 3D-стиле."""
    # ---- тень под книгой (ступенчатая, пиксельная) ----
    for i, alpha in enumerate((90, 70, 50, 30)):
        sh = pygame.Surface((BOOK_W + 60, BOOK_H + 60), pygame.SRCALPHA)
        pygame.draw.rect(sh, (0, 0, 0, alpha),
                         (i * 4, i * 4, BOOK_W + 60 - i * 8, BOOK_H + 60 - i * 8))
        self.screen.blit(sh, (BOOK_X - 30 - i * 4, BOOK_Y - 22 - i * 4))

    # ---- обложка (видна по краям, даёт толщину) ----
    cover = pygame.Rect(BOOK_X - 10, BOOK_Y - 10, BOOK_W + 20, BOOK_H + 20)
    _px_rect(self.screen, COVER_DARK, cover, px=8)
    pygame.draw.rect(self.screen, COVER_MID,
                     (cover.x + 4, cover.y + 4, cover.w - 8, cover.h - 8))
    # блик по верхней кромке обложки
    pygame.draw.rect(self.screen, COVER_LIGHT,
                     (cover.x + 10, cover.y + 6, cover.w - 20, 3))
    # золотые уголки
    for cx, cy in ((cover.x + 6, cover.y + 6),
                   (cover.right - 18, cover.y + 6),
                   (cover.x + 6, cover.bottom - 18),
                   (cover.right - 18, cover.bottom - 18)):
        pygame.draw.rect(self.screen, GOLD, (cx, cy, 12, 12))
        pygame.draw.rect(self.screen, GOLD_DARK, (cx + 3, cy + 3, 6, 6))

    # ---- левая и правая страницы ----
    left_rect = pygame.Rect(BOOK_X, BOOK_Y, BOOK_W // 2, BOOK_H)
    right_rect = pygame.Rect(BOOK_X + BOOK_W // 2, BOOK_Y, BOOK_W // 2, BOOK_H)
    _px_rect(self.screen, PAGE_LIGHT, left_rect, px=6)
    _px_rect(self.screen, PAGE_LIGHT, right_rect, px=6)

    # ---- слои страниц по краям (толщина книги) ----
    for i in range(1, 5):
        c = PAGE_MID if i % 2 else PAGE_DARK
        pygame.draw.rect(self.screen, c,
                         (left_rect.x + 3, left_rect.bottom - 2 + i * 2,
                          left_rect.w - 6, 2))
        pygame.draw.rect(self.screen, c,
                         (right_rect.x + 3, right_rect.bottom - 2 + i * 2,
                          right_rect.w - 6, 2))
        pygame.draw.rect(self.screen, c,
                         (left_rect.right + i * 2, left_rect.y + 6,
                          2, left_rect.h - 12))
        pygame.draw.rect(self.screen, c,
                         (right_rect.x - i * 2, right_rect.y + 6,
                          2, right_rect.h - 12))

    # ---- затемнение у корешка (объём) ----
    for i in range(0, 26, 2):
        a = int(70 * (1 - i / 26))
        shade = pygame.Surface((4, BOOK_H - 24), pygame.SRCALPHA)
        shade.fill((0, 0, 0, a))
        self.screen.blit(shade, (left_rect.right - 4 - i, BOOK_Y + 12))
        self.screen.blit(shade, (right_rect.x + i, BOOK_Y + 12))

    # ---- корешок ----
    spine = pygame.Rect(BOOK_X + BOOK_W // 2 - SPINE_W // 2, BOOK_Y, SPINE_W, BOOK_H)
    pygame.draw.rect(self.screen, SPINE_DARK, spine)
    pygame.draw.rect(self.screen, SPINE_LIGHT,
                     (spine.x + 3, spine.y, SPINE_W - 8, BOOK_H))
    pygame.draw.line(self.screen, SPINE_DARK,
                     (spine.x + 3, BOOK_Y), (spine.x + 3, BOOK_Y + BOOK_H), 2)
    pygame.draw.line(self.screen, (70, 48, 28),
                     (spine.right - 4, BOOK_Y), (spine.right - 4, BOOK_Y + BOOK_H), 2)
    # поперечные «швы» корешка
    for yy in range(BOOK_Y + 30, BOOK_Y + BOOK_H - 20, 64):
        pygame.draw.rect(self.screen, SPINE_DARK, (spine.x + 3, yy, SPINE_W - 8, 2))

    # ---- полосы-«строки» на страницах ----
    left_inner = pygame.Rect(LEFT_X - 10, LEFT_Y - 10,
                             BOOK_W // 2 - SPINE_W // 2 - PAGE_PAD * 2 + 10, LEFT_H + 20)
    right_inner = pygame.Rect(RIGHT_X - 10, RIGHT_Y - 10, RIGHT_W + 20, RIGHT_H + 20)
    _draw_page_lines(self.screen, left_inner, line_h=28, margin=16)
    _draw_page_lines(self.screen, right_inner, line_h=28, margin=16)

    # ---- рамка-контур книги ----
    _px_frame(self.screen, PAGE_EDGE, pygame.Rect(BOOK_X, BOOK_Y, BOOK_W, BOOK_H),
              px=6, t=2)
    # верхняя кромка страниц (светлый блик)
    pygame.draw.rect(self.screen, (250, 244, 222),
                     (BOOK_X + 8, BOOK_Y + 2, BOOK_W - 16, 3))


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

    # ===== ЗАКЛАДКИ (выступают слева, пиксельные с зубцом) =====
    tabs = [
        ("сюжетные", "Сюжетные", (172, 86, 68)),
        ("дополнительные", "Дополнительные", (86, 132, 172)),
        ("ежедневные", "Ежедневные", (156, 134, 68)),
    ]
    self.quests_tab_buttons = []
    tab_y = BOOK_Y + 90
    mouse_pos = pygame.mouse.get_pos()

    for key, label, color in tabs:
        rect = pygame.Rect(TAB_X, tab_y, TAB_W, TAB_H)
        active = (self.quests_tab == key)
        hover = rect.collidepoint(mouse_pos)
        _hover_sound(self, ("quest_tab", key), hover)

        # цвет закладки
        bg = color if active else tuple(max(0, c - 55) for c in color)
        if hover and not active:
            bg = tuple(min(255, c + 20) for c in bg)

        # выступающий «язычок» слева
        tongue = pygame.Rect(rect.x - 14, rect.y + 8, 14, TAB_H - 16)
        _px_rect(self.screen, bg, tongue, px=4)
        _px_rect(self.screen, bg, rect, px=6)

        # тень под закладкой
        pygame.draw.rect(self.screen, (40, 28, 18),
                         (rect.x + 2, rect.bottom - 2, rect.w - 4, 3))
        # пиксельная рамка
        _px_frame(self.screen, (58, 40, 24), rect, px=6, t=2)
        # светлая кромка сверху
        pygame.draw.rect(self.screen, tuple(min(255, c + 45) for c in bg),
                         (rect.x + 8, rect.y + 3, rect.w - 16, 2))
        # золотая полоска у активной закладки
        if active:
            pygame.draw.rect(self.screen, GOLD,
                             (rect.right - 8, rect.y + 8, 4, rect.h - 16))

        text_color = (255, 245, 230) if active else (216, 204, 184)
        text = self.font_small.render(label, True, text_color)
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

        # «пергаментная» строка списка
        if selected:
            bg = (214, 194, 152)
        elif hover:
            bg = (226, 212, 176)
        else:
            bg = (218, 204, 168)
        _px_rect(self.screen, bg, rect, px=5)
        _px_frame(self.screen, цвет if selected else (150, 132, 100), rect, px=5, t=2)
        # тень снизу
        pygame.draw.rect(self.screen, (168, 152, 120),
                         (rect.x + 6, rect.bottom - 2, rect.w - 12, 2))
        # маркер слева
        pygame.draw.rect(self.screen, цвет, (rect.x + 6, rect.y + 10, 4, ITEM_H - 20))

        name = self.font_medium.render(квест["название"], True, цвет)
        self.screen.blit(name, (rect.x + 18, rect.y + 8))

        st = self.font_small.render(f"[{статус}]", True, цвет)
        self.screen.blit(st, (rect.right - st.get_width() - 14, rect.y + 10))

        self.quests_item_buttons.append((квест["id"], rect))

    self.screen.set_clip(prev_clip)

    if max_scroll > 0:
        track = pygame.Rect(LEFT_X + LEFT_W + 6, LEFT_Y, 8, LEFT_H)
        _px_rect(self.screen, (196, 180, 146), track, px=3)
        thumb_h = max(30, int(LEFT_H * VISIBLE_ROWS / len(квесты)))
        thumb_y = LEFT_Y + int((LEFT_H - thumb_h) * (self.quests_scroll / max_scroll))
        thumb = pygame.Rect(track.x, thumb_y, 8, thumb_h)
        _px_rect(self.screen, (124, 98, 62), thumb, px=3)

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
            bg = (158, 126, 62) if hover else (134, 104, 52)
            text_color = (255, 245, 225)
            label = "Принять квест"
        elif статус == "активен":
            bg = (104, 100, 96)
            text_color = (186, 182, 176)
            label = "Уже активен"
        elif статус == "выполнен":
            bg = (62, 112, 62)
            text_color = (204, 232, 204)
            label = "Выполнен"
        else:
            bg = (92, 86, 80)
            text_color = (152, 146, 140)
            label = "Заблокирован"

        _px_rect(self.screen, bg, btn_rect, px=7)
        _px_frame(self.screen, (70, 48, 28), btn_rect, px=7, t=2)
        # светлая кромка + тень
        pygame.draw.rect(self.screen, tuple(min(255, c + 40) for c in bg),
                         (btn_rect.x + 10, btn_rect.y + 4, btn_rect.w - 20, 2))
        pygame.draw.rect(self.screen, (56, 38, 22),
                         (btn_rect.x + 6, btn_rect.bottom - 3, btn_rect.w - 12, 3))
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

    back_bg = (196, 156, 104) if back_hover else (174, 134, 88)
    _px_rect(self.screen, back_bg, back_rect, px=6)
    _px_frame(self.screen, (70, 48, 28), back_rect, px=6, t=2)
    pygame.draw.rect(self.screen, (222, 188, 132),
                     (back_rect.x + 8, back_rect.y + 3, back_rect.w - 16, 2))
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