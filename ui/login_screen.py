# login_screen.py
import pygame
import sys
import os
import json
import base64
import webbrowser
from game_api import GameAPI
from config import WIDTH, HEIGHT, GOLD, DARK_RED, WHITE, BLACK, GRAY, HEALTH_GREEN, HEALTH_RED

# ===== ОПРЕДЕЛЯЕМ БАЗОВУЮ ПАПКУ =====
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath(".")

# Путь к файлу запоминания теперь строится рядом с .exe
REMEMBER_FILE = os.path.join(BASE_DIR, "remembered_account.json")
REGISTER_URL = "https://castle-survival.ru/"

# Локальные цвета для полей (чтобы не сливались с общим фоном)
FIELD_BG = (25, 25, 40)
FIELD_ACTIVE = (35, 35, 55)
BORDER_DARK = (60, 60, 80)
ACCENT_BLUE = (100, 160, 255)


class LoginScreen:
    def __init__(self, width=800, height=600, api=None):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Castle Survival — Вход")
        try:
            icon = pygame.image.load("assets/icon.png").convert_alpha()
            pygame.display.set_icon(icon)
        except Exception as e:
            print(f"⚠️ Не удалось загрузить иконку: {e}")
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.tiny_font = pygame.font.Font(None, 20)

        self.api = api if api else GameAPI()

        self.username = ""
        self.password = ""
        self.active_field = "username"
        self.message = ""
        self.message_color = WHITE

        self.remember = False
        self._load_remembered()

        # Панель по центру
        panel_w, panel_h = 520, 440
        self.panel_rect = pygame.Rect(
            (width - panel_w) // 2, (height - panel_h) // 2, panel_w, panel_h
        )
        px, py = self.panel_rect.x, self.panel_rect.y

        self.username_rect = pygame.Rect(px + 70, py + 120, 380, 50)
        self.password_rect = pygame.Rect(px + 70, py + 210, 380, 50)
        self.checkbox_rect = pygame.Rect(px + 70, py + 285, 28, 28)
        self.login_button = pygame.Rect(px + 70, py + 335, 175, 55)
        self.register_button = pygame.Rect(px + 275, py + 335, 175, 55)

        # Кнопка закрытия
        self.close_button = pygame.Rect(
            self.panel_rect.right - 48, self.panel_rect.y + 12, 36, 36
        )

        self.token = None
        self.logged_in = False
        self.closed = False

        self.cursor_visible = True
        self.cursor_timer = 0

    # ---------------------- Сохранение аккаунта ----------------------
    def _load_remembered(self):
        if os.path.exists(REMEMBER_FILE):
            try:
                with open(REMEMBER_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.username = data.get("username", "")
                enc = data.get("password", "")
                if enc:
                    self.password = base64.b64decode(enc.encode()).decode()
                self.remember = True
            except Exception:
                pass

    def _save_remembered(self):
        try:
            enc = base64.b64encode(self.password.encode()).decode()
            with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
                json.dump({"username": self.username, "password": enc}, f)
        except Exception:
            pass

    def _clear_remembered(self):
        try:
            if os.path.exists(REMEMBER_FILE):
                os.remove(REMEMBER_FILE)
        except Exception:
            pass

    # ---------------------- Вспомогательная отрисовка ----------------------
    def draw_text(self, text, x, y, color=WHITE, font=None, center=False):
        if font is None:
            font = self.font
        surface = font.render(text, True, color)
        if center:
            rect = surface.get_rect(center=(x, y))
            self.screen.blit(surface, rect)
        else:
            self.screen.blit(surface, (x, y))

    def _draw_panel_bg(self):
        """Отрисовка темной панели с градиентом и золотой рамкой."""
        panel_surf = pygame.Surface((self.panel_rect.width, self.panel_rect.height), pygame.SRCALPHA)

        # Градиент
        for i in range(self.panel_rect.height):
            ratio = i / max(1, self.panel_rect.height - 1)
            r = int(20 + 15 * ratio)
            g = int(22 + 10 * ratio)
            b = int(40 + 20 * ratio)
            pygame.draw.line(panel_surf, (r, g, b, 240), (0, i), (self.panel_rect.width, i))

        pygame.draw.rect(panel_surf, GOLD, panel_surf.get_rect(), 2, border_radius=12)

        # Уголки
        corner = 12
        for cx, cy in [(0, 0), (self.panel_rect.width - corner, 0),
                       (0, self.panel_rect.height - corner),
                       (self.panel_rect.width - corner, self.panel_rect.height - corner)]:
            pygame.draw.rect(panel_surf, GOLD, (cx, cy, corner, corner), 2, border_radius=3)

        self.screen.blit(panel_surf, self.panel_rect.topleft)

    def draw_input(self, label, value, rect, active, placeholder=""):
        self.draw_text(label, rect.x, rect.y - 28, GOLD, self.small_font)

        bg_color = FIELD_ACTIVE if active else FIELD_BG
        border_color = GOLD if active else BORDER_DARK

        pygame.draw.rect(self.screen, bg_color, rect, border_radius=8)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)

        display = value if value else placeholder
        text_color = WHITE if value else GRAY

        # Центрируем текст по вертикали в поле ввода
        text_y = rect.y + (rect.height - self.font.get_height()) // 2
        self.draw_text(display, rect.x + 15, text_y, text_color, self.font)

        if active and self.cursor_visible:
            cursor_x = rect.x + 15 + (self.small_font.size(display)[0] if value else 0) + 2
            pygame.draw.line(
                self.screen, WHITE,
                (cursor_x, rect.y + 12),
                (cursor_x, rect.y + rect.height - 12),
                2,
            )

    def draw_button(self, rect, text, hovered, is_danger=False):
        shadow = rect.move(0, 2)
        pygame.draw.rect(self.screen, (0, 0, 0, 100), shadow, border_radius=8)

        if hovered:
            bg = GOLD
            border = (255, 230, 140)
            txt_color = BLACK
        elif is_danger:
            bg = DARK_RED
            border = GOLD
            txt_color = WHITE
        else:
            bg = (30, 30, 50)
            border = GOLD
            txt_color = WHITE

        pygame.draw.rect(self.screen, bg, rect, border_radius=8)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=8)

        # Центрируем текст
        self.draw_text(text, rect.centerx, rect.centery, txt_color, self.small_font, center=True)

    def draw_checkbox(self):
        pygame.draw.rect(self.screen, FIELD_BG, self.checkbox_rect, border_radius=6)
        pygame.draw.rect(
            self.screen, GOLD if self.remember else BORDER_DARK,
            self.checkbox_rect, 2, border_radius=6,
        )
        if self.remember:
            cx, cy = self.checkbox_rect.center
            pts = [(cx - 8, cy), (cx - 2, cy + 7), (cx + 9, cy - 7)]
            pygame.draw.lines(self.screen, HEALTH_GREEN, False, pts, 3)

        self.draw_text(
            "Запомнить аккаунт",
            self.checkbox_rect.right + 12,
            self.checkbox_rect.y + 4,
            WHITE, self.small_font,
        )

    def draw_close_button(self, hovered):
        if hovered:
            pygame.draw.rect(self.screen, (120, 40, 40), self.close_button, border_radius=6)
            pygame.draw.rect(self.screen, GOLD, self.close_button, 2, border_radius=6)
        else:
            pygame.draw.rect(self.screen, DARK_RED, self.close_button, border_radius=6)
            pygame.draw.rect(self.screen, GOLD, self.close_button, 2, border_radius=6)

        # Крестик
        x, y, s = self.close_button.x, self.close_button.y, self.close_button.width
        pad = 12
        pygame.draw.line(self.screen, WHITE, (x + pad, y + pad), (x + s - pad, y + s - pad), 3)
        pygame.draw.line(self.screen, WHITE, (x + s - pad, y + pad), (x + pad, y + s - pad), 3)

    def render(self):
        self.screen.fill(BLACK)
        mouse_pos = pygame.mouse.get_pos()

        # Фон (если есть картинка — можно добавить, сейчас просто заливка)
        self._draw_panel_bg()

        self.draw_text(
            "ВХОД В ИГРУ",
            self.panel_rect.centerx,
            self.panel_rect.y + 45,
            GOLD, self.title_font, center=True,
        )

        # Декоративная линия под заголовком
        pygame.draw.line(self.screen, (70, 60, 40),
                         (self.panel_rect.x + 40, self.panel_rect.y + 80),
                         (self.panel_rect.right - 40, self.panel_rect.y + 80), 1)

        self.draw_input(
            "Логин:", self.username, self.username_rect,
            self.active_field == "username", placeholder="Введите логин",
        )
        self.draw_input(
            "Пароль:", "*" * len(self.password), self.password_rect,
                       self.active_field == "password", placeholder="Введите пароль",
        )

        self.draw_checkbox()

        # Кнопки
        self.draw_button(self.login_button, "ВОЙТИ",
                         self.login_button.collidepoint(mouse_pos))
        self.draw_button(self.register_button, "РЕГИСТРАЦИЯ",
                         self.register_button.collidepoint(mouse_pos))

        self.draw_close_button(self.close_button.collidepoint(mouse_pos))

        if self.message:
            self.draw_text(
                self.message,
                self.panel_rect.centerx,
                self.panel_rect.bottom - 30,
                self.message_color, self.small_font, center=True,
            )

        pygame.display.flip()

    # ---------------------- Закрытие ----------------------
    def close(self):
        self.closed = True
        self.logged_in = False

    # ---------------------- События ----------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.close()
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.close()
                return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.close_button.collidepoint(event.pos):
                    self.close()
                    return

                if self.username_rect.collidepoint(event.pos):
                    self.active_field = "username"
                elif self.password_rect.collidepoint(event.pos):
                    self.active_field = "password"
                elif self.checkbox_rect.collidepoint(event.pos):
                    self.remember = not self.remember
                    if not self.remember:
                        self._clear_remembered()

                if self.login_button.collidepoint(event.pos):
                    self.try_login()
                if self.register_button.collidepoint(event.pos):
                    self.try_register()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    self.active_field = (
                        "password" if self.active_field == "username" else "username"
                    )
                elif self.active_field == "username":
                    if event.key == pygame.K_RETURN:
                        self.active_field = "password"
                    elif event.key == pygame.K_BACKSPACE:
                        self.username = self.username[:-1]
                    elif event.unicode.isprintable():
                        self.username += event.unicode
                elif self.active_field == "password":
                    if event.key == pygame.K_RETURN:
                        self.try_login()
                    elif event.key == pygame.K_BACKSPACE:
                        self.password = self.password[:-1]
                    elif event.unicode.isprintable():
                        self.password += event.unicode

    # ---------------------- Логика ----------------------
    def try_login(self):
        if not self.username or not self.password:
            self.message = "Заполните все поля"
            self.message_color = HEALTH_RED
            return

        if self.api.login(self.username, self.password):
            self.token = self.api.token
            self.logged_in = True
            self.message = "Вход выполнен! Запуск игры..."
            self.message_color = HEALTH_GREEN

            if self.remember:
                self._save_remembered()
            else:
                self._clear_remembered()

            self.render()
            pygame.time.wait(500)
        else:
            self.message = "Неверный логин или пароль"
            self.message_color = HEALTH_RED

    def try_register(self):
        try:
            webbrowser.open(REGISTER_URL)
            self.message = "Открыт сайт регистрации"
            self.message_color = HEALTH_GREEN
        except Exception:
            self.message = f"Не удалось открыть {REGISTER_URL}"
            self.message_color = HEALTH_RED

    # ---------------------- Главный цикл ----------------------
    def run(self):
        while not self.logged_in and not self.closed:
            self.handle_events()
            self.cursor_timer += self.clock.tick(60)
            if self.cursor_timer >= 500:
                self.cursor_visible = not self.cursor_visible
                self.cursor_timer = 0
            if not self.closed:
                self.render()

        if self.closed:
            pygame.quit()
            return None

        return self.token


if __name__ == "__main__":
    screen = LoginScreen()
    token = screen.run()
    if token:
        print("Токен:", token)
    else:
        print("Вход отменён пользователем.")