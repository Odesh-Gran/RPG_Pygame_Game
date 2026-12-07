import customtkinter as ctk
import webbrowser
import json
import base64
import os
import sys
from game_api import GameAPI

REGISTER_URL = "https://castle-survival.ru/"

# Определяем базовую папку (рядом с .exe или в корне проекта)
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath(".")

REMEMBER_FILE = os.path.join(BASE_DIR, "remembered_account.json")


class TkLoginScreen:
    def __init__(self, api: GameAPI):
        self.api = api
        self.token = None
        self.closed = False

        # Загружаем сохраненные данные
        self.saved_username = ""
        self.saved_password = ""
        self._load_remembered()

        # Настройка темы
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.root = ctk.CTk()  # <--- СОЗДАЕМ ОКНО ЗДЕСЬ
        self.root.title("Castle Survival — Вход")
        self.root.geometry("500x650")
        self.root.resizable(False, False)

        # Центрирование
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw - 500) // 2}+{(sh - 650) // 2}")

        # <--- ТЕПЕРЬ МОЖНО СОЗДАВАТЬ ПЕРЕМЕННЫЕ ---
        self.remember_var = ctk.BooleanVar(value=False)

        self.frame = ctk.CTkFrame(self.root, corner_radius=15)
        self.frame.pack(pady=40, padx=40, fill="both", expand=True)

        # Заголовок
        ctk.CTkLabel(
            self.frame, text="ВХОД В ИГРУ",
            font=("Arial", 28, "bold"), text_color="#FFD700"
        ).pack(pady=(30, 20))

        # Поле логина
        self.username_entry = ctk.CTkEntry(
            self.frame, placeholder_text="Логин",
            width=300, height=45, font=("Arial", 14)
        )
        self.username_entry.pack(pady=10)

        if self.saved_username:
            self.username_entry.insert(0, self.saved_username)

        # Поле пароля
        self.password_entry = ctk.CTkEntry(
            self.frame, placeholder_text="Пароль",
            show="*", width=300, height=45, font=("Arial", 14)
        )
        self.password_entry.pack(pady=10)

        if self.saved_password:
            self.password_entry.insert(0, self.saved_password)

        # Чекбокс "Запомнить меня" (ТЕПЕРЬ ОН РАБОТАЕТ)
        self.remember_checkbox = ctk.CTkCheckBox(
            self.frame, text="Запомнить меня",
            variable=self.remember_var,
            font=("Arial", 13),
            fg_color="#FFD700", hover_color="#DAA520",
            text_color="#FFFFFF"
        )
        self.remember_checkbox.pack(pady=(5, 15))

        # Кнопка Войти
        self.login_btn = ctk.CTkButton(
            self.frame, text="ВОЙТИ",
            width=300, height=45, font=("Arial", 16, "bold"),
            fg_color="#8B0000", hover_color="#B22222",
            command=self.try_login
        )
        self.login_btn.pack(pady=(5, 10))

        # Кнопка Регистрация
        self.register_btn = ctk.CTkButton(
            self.frame, text="РЕГИСТРАЦИЯ",
            width=300, height=40, font=("Arial", 14),
            fg_color="transparent", border_width=2,
            border_color="#FFD700", text_color="#FFD700",
            hover_color="#333333",
            command=self.try_register
        )
        self.register_btn.pack(pady=10)

        # Текст ошибок
        self.message_label = ctk.CTkLabel(
            self.frame, text="",
            font=("Arial", 12), text_color="#FF4C4C"
        )
        self.message_label.pack(pady=10)

        self.root.bind('<Return>', lambda event: self.try_login())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _load_remembered(self):
        """Загружает логин и пароль из файла."""
        if os.path.exists(REMEMBER_FILE):
            try:
                with open(REMEMBER_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.saved_username = data.get("username", "")
                enc_pass = data.get("password", "")
                if enc_pass:
                    self.saved_password = base64.b64decode(enc_pass.encode()).decode()
            except Exception as e:
                print(f"⚠️ Ошибка загрузки аккаунта: {e}")

    def _save_remembered(self):
        """Сохраняет логин и пароль в файл."""
        try:
            enc_pass = base64.b64encode(self.password_entry.get().encode()).decode()
            with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "username": self.username_entry.get(),
                    "password": enc_pass
                }, f)
        except Exception as e:
            print(f"⚠️ Ошибка сохранения аккаунта: {e}")

    def _clear_remembered(self):
        """Удаляет файл сохранения."""
        try:
            if os.path.exists(REMEMBER_FILE):
                os.remove(REMEMBER_FILE)
        except Exception:
            pass

    def try_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.message_label.configure(text="Заполните все поля", text_color="#FF4C4C")
            return

        self.login_btn.configure(text="ВХОД...", state="disabled")
        self.root.update()

        if self.api.login(username, password):
            self.token = self.api.token
            self.message_label.configure(text="Вход выполнен! Запуск игры...", text_color="#4CAF50")

            if self.remember_var.get():
                self._save_remembered()
            else:
                self._clear_remembered()

            self.root.update()
            self.root.after(500, self.root.destroy)
        else:
            self.message_label.configure(text="Неверный логин или пароль", text_color="#FF4C4C")
            self.login_btn.configure(text="ВОЙТИ", state="normal")

    def try_register(self):
        try:
            webbrowser.open(REGISTER_URL)
            self.message_label.configure(text="Открыт сайт регистрации", text_color="#4CAF50")
        except Exception:
            self.message_label.configure(text="Не удалось открыть сайт", text_color="#FF4C4C")

    def on_close(self):
        self.closed = True
        self.root.destroy()

    def run(self):
        self.root.mainloop()
        return self.token if not self.closed else None