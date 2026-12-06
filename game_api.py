# game_api.py
import requests
import json
import os
import sys


class GameAPI:
    def __init__(self, base_url="https://api.castle-survival.ru/api/v1"):
        self.base_url = base_url
        self.token = None

        # ===== ОПРЕДЕЛЯЕМ ПУТЬ К ТОКЕНУ (для .exe и для разработки) =====
        if getattr(sys, 'frozen', False):
            # Если запущено из .exe — берем папку, где лежит .exe
            base_dir = os.path.dirname(sys.executable)
        else:
            # Если запущено из PyCharm — берем корень проекта
            base_dir = os.path.abspath(".")

        self.token_file = os.path.join(base_dir, "token.json")

    def set_token(self, token):
        self.token = token
        with open(self.token_file, "w", encoding="utf-8") as f:
            json.dump({"token": token}, f)

    def load_token(self):
        if os.path.exists(self.token_file):
            with open(self.token_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.token = data.get("token")
                return self.token
        return None

    def verify_token(self, token=None):
        """Проверяет, действителен ли токен на сервере.
        Возвращает True, если сервер принял токен (200), иначе False."""
        token = token or self.token
        if not token:
            return False
        try:
            response = requests.get(
                f"{self.base_url}/achievements",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5
            )
            if response.status_code == 200:
                self.token = token
                return True
            elif response.status_code == 401:
                print("⚠️ Токен недействителен (401)")
                return False
            else:
                print(f"⚠️ Сервер вернул {response.status_code} при проверке токена")
                return False
        except requests.exceptions.ConnectionError:
            print("⚠️ Не удалось подключиться к серверу для проверки токена")
            return False
        except requests.exceptions.Timeout:
            print("⚠️ Таймаут при проверке токена")
            return False

    def login(self, username, password):
        try:
            response = requests.post(
                f"{self.base_url}/login",
                json={"username": username, "password": password}
            )
            if response.status_code == 200:
                data = response.json()
                self.set_token(data["access_token"])
                return True
            else:
                print("❌ Ошибка входа:", response.json().get("detail", "Неизвестная ошибка"))
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Не удалось подключиться к серверу. Запущен ли бэкенд?")
            return False

    def register(self, username, email, password):
        try:
            response = requests.post(
                f"{self.base_url}/register",
                json={"username": username, "email": email, "password": password}
            )
            if response.status_code == 201:
                print("✅ Аккаунт создан! Теперь войдите.")
                return True
            else:
                print("❌ Ошибка регистрации:", response.json().get("detail", "Неизвестная ошибка"))
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Не удалось подключиться к серверу.")
            return False

    def save_achievement(self, name, description=""):
        if not self.token:
            print("❌ Нет токена. Войдите в систему.")
            return False

        try:
            response = requests.post(
                f"{self.base_url}/achievements",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"name": name, "description": description}
            )
            if response.status_code == 201:
                print(f"🏆 Достижение '{name}' сохранено!")
                return True
            else:
                print("❌ Ошибка сохранения:", response.json().get("detail", "Неизвестная ошибка"))
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Не удалось подключиться к серверу.")
            return False

    def get_achievements(self):
        if not self.token:
            print("❌ Нет токена. Войдите в систему.")
            return []

        try:
            response = requests.get(
                f"{self.base_url}/achievements",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            if response.status_code == 200:
                return response.json()
            else:
                print("❌ Ошибка получения достижений:", response.json().get("detail", "Неизвестная ошибка"))
                return []
        except requests.exceptions.ConnectionError:
            print("❌ Не удалось подключиться к серверу.")
            return []