# ui/tk_login.py
import customtkinter as ctk
import webbrowser
import json
import base64
import os
import sys
import threading
from game_api import GameAPI

REGISTER_URL = "https://castle-survival.ru/"

# ===== ЦВЕТА В СТИЛЕ ИГРЫ =====
COLOR_BG = "#0a0a12"
COLOR_PANEL = "#14142a"
COLOR_PANEL_BORDER = "#FFD700"
COLOR_GOLD = "#FFD700"
COLOR_GOLD_HOVER = "#DAA520"
COLOR_RED = "#8B0000"
COLOR_RED_HOVER = "#B22222"
COLOR_FIELD = "#1e1e30"
COLOR_FIELD_BORDER = "#4a4030"
COLOR_TEXT = "#FFFFFF"
COLOR_TEXT_DIM = "#A0A0B0"
COLOR_ERROR = "#FF4C4C"
COLOR_SUCCESS = "#4CAF50"
COLOR_WARNING = "#FFA500"

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath(".")

REMEMBER_FILE = os.path.join(BASE_DIR, "remembered_account.json")

# ===== ТАЙМАУТ ДЛЯ СЕТИ (секунды) =====
NETWORK_TIMEOUT = 5


class TkLoginScreen:
    def __init__(self, api: GameAPI):
        self.api = api
        self.token = None
        self.closed = False
        self._login_in_progress = False
        self._network_error = False

        self.saved_username = ""
        self.saved_password = ""
        self._load_remembered()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.root = ctk.CTk()
        self.root.title("Castle Survival — Вход")
        self.root.geometry("520x720")
        self.root.resizable(False, False)
        self.root.configure(fg_color=COLOR_BG)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw - 520) // 2}+{(sh - 720) // 2}")

        self.remember_var = ctk.BooleanVar(value=False)

        # ===== ГЛАВНАЯ ПАНЕЛЬ =====
        self.frame = ctk.CTkFrame(
            self.root,
            corner_radius=16,
            fg_color=COLOR_PANEL,
            border_width=2,
            border_color=COLOR_PANEL_BORDER
        )
        self.frame.pack(pady=30, padx=30, fill="both", expand=True)

        # ===== ЗАГОЛОВОК =====
        ctk.CTkLabel(
            self.frame, text="ВХОД В ИГРУ",
            font=("Arial", 30, "bold"), text_color=COLOR_GOLD
        ).pack(pady=(35, 5))

        line = ctk.CTkFrame(self.frame, height=2, fg_color=COLOR_GOLD)
        line.pack(fill="x", padx=40, pady=(0, 5))

        ctk.CTkLabel(
            self.frame, text="Castle Survival",
            font=("Arial", 14), text_color=COLOR_TEXT_DIM
        ).pack(pady=(0, 25))

        # ===== ПОЛЕ ЛОГИНА =====
        ctk.CTkLabel(
            self.frame, text="Логин",
            font=("Arial", 13), text_color=COLOR_GOLD
        ).pack(anchor="w", padx=60, pady=(0, 4))

        self.username_entry = ctk.CTkEntry(
            self.frame,
            placeholder_text="Введите логин",
            width=360, height=48,
            font=("Arial", 14),
            fg_color=COLOR_FIELD,
            border_color=COLOR_FIELD_BORDER,
            border_width=2,
            text_color=COLOR_TEXT,
            placeholder_text_color=COLOR_TEXT_DIM
        )
        self.username_entry.pack(pady=(0, 15))

        if self.saved_username:
            self.username_entry.insert(0, self.saved_username)

        # ===== ПОЛЕ ПАРОЛЯ =====
        ctk.CTkLabel(
            self.frame, text="Пароль",
            font=("Arial", 13), text_color=COLOR_GOLD
        ).pack(anchor="w", padx=60, pady=(0, 4))

        self.password_entry = ctk.CTkEntry(
            self.frame,
            placeholder_text="Введите пароль",
            show="*",
            width=360, height=48,
            font=("Arial", 14),
            fg_color=COLOR_FIELD,
            border_color=COLOR_FIELD_BORDER,
            border_width=2,
            text_color=COLOR_TEXT,
            placeholder_text_color=COLOR_TEXT_DIM
        )
        self.password_entry.pack(pady=(0, 15))

        if self.saved_password:
            self.password_entry.insert(0, self.saved_password)

        # ===== ЧЕКБОКС =====
        self.remember_checkbox = ctk.CTkCheckBox(
            self.frame,
            text="Запомнить меня",
            variable=self.remember_var,
            font=("Arial", 13),
            fg_color=COLOR_GOLD,
            hover_color=COLOR_GOLD_HOVER,
            text_color=COLOR_TEXT,
            border_color=COLOR_FIELD_BORDER,
            checkmark_color=COLOR_BG
        )
        self.remember_checkbox.pack(pady=(5, 20))

        # ===== КНОПКА ВОЙТИ =====
        self.login_btn = ctk.CTkButton(
            self.frame,
            text="ВОЙТИ",
            width=360, height=52,
            font=("Arial", 17, "bold"),
            fg_color=COLOR_RED,
            hover_color=COLOR_RED_HOVER,
            border_width=2,
            border_color=COLOR_GOLD,
            text_color=COLOR_TEXT,
            command=self.try_login
        )
        self.login_btn.pack(pady=(0, 12))

        # ===== КНОПКА РЕГИСТРАЦИЯ =====
        self.register_btn = ctk.CTkButton(
            self.frame,
            text="РЕГИСТРАЦИЯ",
            width=360, height=44,
            font=("Arial", 14),
            fg_color="transparent",
            border_width=2,
            border_color=COLOR_GOLD,
            text_color=COLOR_GOLD,
            hover_color="#2a2a40",
            command=self.try_register
        )
        self.register_btn.pack(pady=(0, 10))

        # ===== КНОПКА ПОВТОРИТЬ (скрыта) =====
        self.retry_btn = ctk.CTkButton(
            self.frame,
            text="ПОВТОРИТЬ",
            width=360, height=40,
            font=("Arial", 13, "bold"),
            fg_color=COLOR_WARNING,
            hover_color="#CC8400",
            text_color=COLOR_BG,
            command=self.try_login
        )

        # ===== ТЕКСТ ОШИБОК =====
        self.message_label = ctk.CTkLabel(
            self.frame, text="",
            font=("Arial", 12), text_color=COLOR_ERROR,
            wraplength=360
        )
        self.message_label.pack(pady=(5, 15))

        # ===== ГОРЯЧИЕ КЛАВИШИ =====
        self.root.bind('<Return>', lambda event: self.try_login())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------------------- Сохранение аккаунта ----------------------
    def _load_remembered(self):
        if os.path.exists(REMEMBER_FILE):
            try:
                with open(REMEMBER_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.saved_username = data.get("username", "")
                enc_pass = data.get("password", "")
                if enc_pass:
                    self.saved_password = base64.b64decode(enc_pass.encode()).decode()
            except Exception as e:
                print(f"Ошибка загрузки аккаунта: {e}")

    def _save_remembered(self):
        try:
            enc_pass = base64.b64encode(self.password_entry.get().encode()).decode()
            with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "username": self.username_entry.get(),
                    "password": enc_pass
                }, f)
        except Exception as e:
            print(f"Ошибка сохранения аккаунта: {e}")

    def _clear_remembered(self):
        try:
            if os.path.exists(REMEMBER_FILE):
                os.remove(REMEMBER_FILE)
        except Exception:
            pass

    # ---------------------- Логика входа ----------------------
    def try_login(self):
        if self._login_in_progress or self.closed:
            return

        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.message_label.configure(text="Заполните все поля", text_color=COLOR_ERROR)
            return

        self._login_in_progress = True
        self._network_error = False

        self.login_btn.configure(text="ВХОД...", state="disabled")
        self.register_btn.configure(state="disabled")
        self.retry_btn.pack_forget()
        self.message_label.configure(text="Подключение к серверу...", text_color=COLOR_TEXT_DIM)
        self.root.update()

        thread = threading.Thread(
            target=self._login_worker,
            args=(username, password),
            daemon=True
        )
        thread.start()

    def _login_worker(self, username, password):
        """Выполняется в фоновом потоке."""
        success = False
        error_message = None

        try:
            success = self.api.login(username, password)
        except Exception as e:
            error_message = str(e)
            print(f"Ошибка входа: {e}")

        if not self.closed:
            self.root.after(0, lambda: self._login_done(success, error_message))

    def _login_done(self, success, error_message=None):
        """Вызывается в главном потоке после завершения login."""
        if self.closed:
            return

        self._login_in_progress = False

        if success:
            self.token = self.api.token
            self.message_label.configure(
                text="Вход выполнен! Запуск игры...",
                text_color=COLOR_SUCCESS
            )

            if self.remember_var.get():
                self._save_remembered()
            else:
                self._clear_remembered()

            self.root.update()
            self.root.after(500, self.root.destroy)
        else:
            if error_message and ("timeout" in error_message.lower() or
                                   "connection" in error_message.lower() or
                                   "unreachable" in error_message.lower()):
                self._network_error = True
                self.message_label.configure(
                    text="Сервер недоступен. Проверьте интернет и попробуйте снова.",
                    text_color=COLOR_WARNING
                )
                self.retry_btn.pack(pady=(0, 10))
            else:
                self.message_label.configure(
                    text="Неверный логин или пароль",
                    text_color=COLOR_ERROR
                )
            self.login_btn.configure(text="ВОЙТИ", state="normal")
            self.register_btn.configure(state="normal")

    # ---------------------- Регистрация ----------------------
    def try_register(self):
        try:
            webbrowser.open(REGISTER_URL)
            self.message_label.configure(
                text="Открыт сайт регистрации",
                text_color=COLOR_SUCCESS
            )
        except Exception:
            self.message_label.configure(
                text="Не удалось открыть сайт",
                text_color=COLOR_ERROR
            )

    # ---------------------- Закрытие ----------------------
    def on_close(self):
        self.closed = True
        self.root.destroy()

    def run(self):
        self.root.mainloop()
        return self.token if not self.closed else None