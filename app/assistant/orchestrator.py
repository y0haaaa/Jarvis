# app/assistant/orchestrator.py

from app.assistant.states import AssistantState
from app.pipeline.session import VoiceSession
from app.assistant.context import AssistantContext


class AssistantOrchestrator:

    def __init__(
        self,
        wakeword,
        vad,
        stt,
        tts,
        processor,
        router
    ):

        # audio pipeline
        self.wakeword = wakeword
        self.vad = vad
        self.stt = stt
        self.tts = tts

        # nlu
        self.processor = processor

        # action routing
        self.router = router

        # dialog context
        self.context = AssistantContext()

        # state machine
        self.state = AssistantState.IDLE

        # audio session
        self.session = VoiceSession(
            pre_roll_size=10
        )

    # =========================================================
    # MAIN AUDIO ENTRY
    # =========================================================

    def on_audio_frame(self, audio_frame: bytes):

        if self.state == AssistantState.IDLE:
            self._handle_idle(audio_frame)
            return

        if self.state == AssistantState.ARMED:
            self._handle_armed(audio_frame)
            return

        if self.state == AssistantState.LISTENING:
            self._handle_listening(audio_frame)
            return

    # =========================================================
    # IDLE
    # waiting for wake word
    # =========================================================

    def _handle_idle(self, audio_frame: bytes):

        keyword = self.wakeword.process_frame(
            audio_frame
        )

        if not keyword:
            self.session.pre_roll.append(audio_frame)
            return

        self.tts.on_wake_word()

        print(f"🔊 Wake word detected: {keyword}")

        self.session.prime_from_preroll()

        self.session.speech_started = False

        self.state = AssistantState.ARMED

    # =========================================================
    # ARMED
    # wake word detected, waiting for speech
    # =========================================================

    def _handle_armed(self, audio_frame: bytes):

        self.session.append_command_frame(
            audio_frame
        )

        self.vad.process_frame(audio_frame)

        if self.vad.is_speaking:

            self.session.speech_started = True

            self.state = AssistantState.LISTENING

    # =========================================================
    # LISTENING
    # recording user command
    # =========================================================

    def _handle_listening(self, audio_frame: bytes):

        self.session.append_command_frame(
            audio_frame
        )

        prev_is_speaking = self.vad.is_speaking

        self.vad.process_frame(audio_frame)

        # still speaking
        if self.vad.is_speaking:
            return

        # speech finished
        if (
            self.session.speech_started
            and prev_is_speaking
            and not self.vad.is_speaking
        ):

            audio_bytes = self.session.get_audio()

            self.state = AssistantState.PROCESSING

            self._process_command_audio(
                audio_bytes
            )

            self._reset_state()

    # =========================================================
    # PROCESS COMMAND
    # =========================================================

    def _process_command_audio(self, audio_bytes: bytes):

        transcript = self.stt.transcribe(audio_bytes)

        print(f"📝 Transcript: {transcript}")

        # =====================================================
        # FOLLOW-UP MODE
        # =====================================================

        if self.context.waiting_entity:

            enriched_text = (
                f"{self.context.pending_intent} "
                f"{transcript}"
            )

            intent = self.processor.process(
                enriched_text
            )

        else:

            intent = self.processor.process(
                transcript
            )

        print(f"🧠 Intent: {intent}")

        # =====================================================
        # ROUTE TO SKILL
        # =====================================================

        response = self.router.route(intent)

        print(f"🤖 Response: {response.text}")

        # =====================================================
        # SAVE / CLEAR CONTEXT
        # =====================================================

        if response.waiting_entity:

            self.context.wait_for(
                intent_name=intent.name,
                entity_name=response.waiting_entity
            )

        else:
            self.context.clear_pending()

        # =====================================================
        # SPEAK
        # =====================================================

        self.tts.say(response.text)

    # =========================================================
    # RESET
    # =========================================================

    def _reset_state(self):

        self.session.reset()

        self.vad.reset()

        # =====================================================
        # FOLLOW-UP MODE
        # stay armed if assistant waits answer
        # =====================================================

        if self.context.waiting_entity:

            print("🧠 Waiting follow-up...")

            self.state = AssistantState.ARMED

        else:

            self.state = AssistantState.IDLE