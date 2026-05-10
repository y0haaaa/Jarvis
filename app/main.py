import time

from app.utils.config import Config

# AUDIO
from app.wakeword.porcupine import PorcupineWakeWord
from app.audio.recorder import AudioRecorder
from app.audio.vad import SileroVoiceActivityDetector
from app.stt.engine import WhisperSTTEngine

# NLU
from app.intents.matcher import IntentMatcher
from app.intents.processor import IntentProcessor
from app.nlp.normalizer import TextNormalizer
from app.nlp.entity_extractor import EntityExtractor

# ROUTING
from app.router.router import IntentRouter
from app.skills.loader import load_skills

# TTS + CORE
from app.tts.service import TTSService
from app.assistant.orchestrator import AssistantOrchestrator


class JarvisApp:

    def __init__(self):
        config = Config()

        # =========================
        # AUDIO
        # =========================

        self.wakeword = PorcupineWakeWord(
            access_key=config.porcupine_key,
            keywords=["jarvis", "computer"]
        )

        self.vad = SileroVoiceActivityDetector(
            sample_rate=16000,
            threshold=0.5,
            min_silence_duration_ms=700,
            speech_pad_ms=100,
        )

        self.recorder = AudioRecorder(
            sample_rate=16000,
            frame_size=512
        )

        self.stt = WhisperSTTEngine(model="base")

        # =========================
        # NLU PIPELINE (ОБЪЕДИНЁННЫЙ)
        # =========================

        self.intent_processor = IntentProcessor()

        # =========================
        # SKILLS + ROUTER
        # =========================

        skills = load_skills()
        self.router = IntentRouter(skills)

        # =========================
        # TTS
        # =========================

        self.tts = TTSService(
            voice_dir=str(config.tts_voice_dir),
            lang=config.tts_lang
        )

        # =========================
        # ORCHESTRATOR
        # =========================

        self.orchestrator = AssistantOrchestrator(
            wakeword=self.wakeword,
            vad=self.vad,
            stt=self.stt,
            tts=self.tts,
            processor=self.intent_processor,
            router=self.router
        )

        self.running = False

    def start(self):
        print("🚀 Запуск Jarvis...")

        self.wakeword.start()
        self.recorder.start(self.orchestrator.on_audio_frame)

        self.running = True
        self.tts.greet()

        print("✅ Jarvis готов")

    def stop(self):
        print("🛑 Остановка Jarvis...")

        self.tts.goodbye()

        self.wakeword.stop()
        self.tts.stop()
        self.recorder.stop()

        self.running = False

    def run(self):
        self.start()

        try:
            while self.running:
                time.sleep(0.1)

        except KeyboardInterrupt:
            print("\n⛔ Interrupted")
            self.stop()


if __name__ == "__main__":
    JarvisApp().run()