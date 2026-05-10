import os
import pathlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]  # корень проекта Jarvis/

class Config:
    def __init__(self):
        self._load_env()
        self._validate()

        self.skills_path = BASE_DIR / "app" / "skills"

        # === Параметры TTS ===
        self.tts_backend = "edge"
        self.tts_lang = "ru"
        # Путь к папке с голосом (где лежит voice.toml)
        self.tts_voice_dir = BASE_DIR / "sound" / "jarvis-og"
        # Папка со звуками для выбранного языка: voice_dir/ru/
        self.tts_sounds_dir = self.tts_voice_dir / self.tts_lang

        self._check_tts_paths()

    def _load_env(self):
        env_path = Path('.env')
        if env_path.exists():
            from dotenv import load_dotenv
            load_dotenv()
        else:
            print(f"⚠️  Файл .env не найден в {Path.cwd()}")

    def _validate(self):
        self.porcupine_key = os.getenv("PORCUPINE_KEY")
        if not self.porcupine_key:
            raise ValueError("❌ PORCUPINE_KEY не настроен!")

    def _check_tts_paths(self):
        """Проверяем, что папка голоса существует и voice.toml есть"""
        toml_path = self.tts_voice_dir / "voice.toml"
        if not toml_path.exists():
            print(f"⚠️  voice.toml не найден в {self.tts_voice_dir}")
        if not self.tts_sounds_dir.exists():
            print(f"⚠️  Папка со звуками {self.tts_sounds_dir} не существует")

    @property
    def is_configured(self) -> bool:
        return bool(self.porcupine_key)