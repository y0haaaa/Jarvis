from app.assistant.states import AssistantState
from app.pipeline.session import VoiceSession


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

        self.wakeword = wakeword
        self.vad = vad
        self.stt = stt
        self.tts = tts

        self.processor = processor
        self.router = router

        self.state = AssistantState.IDLE

        self.session = VoiceSession(
            pre_roll_size=10
        )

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

    # ==========================================
    # IDLE
    # ==========================================

    def _handle_idle(self, audio_frame: bytes):

        keyword = self.wakeword.process_frame(
            audio_frame
        )

        if keyword:

            self.tts.on_wake_word()

            print(f"🔊 Wake word detected: {keyword}")

            self.session.prime_from_preroll()

            self.state = AssistantState.ARMED

        else:
            self.session.pre_roll.append(audio_frame)

    # ==========================================
    # ARMED
    # ==========================================

    def _handle_armed(self, audio_frame: bytes):

        self.session.append_command_frame(
            audio_frame
        )

        self.vad.process_frame(audio_frame)

        if self.vad.is_speaking:

            self.session.speech_started = True

            self.state = AssistantState.LISTENING

    # ==========================================
    # LISTENING
    # ==========================================

    def _handle_listening(self, audio_frame: bytes):

        self.session.append_command_frame(
            audio_frame
        )

        prev_is_speaking = self.vad.is_speaking

        self.vad.process_frame(audio_frame)

        if self.vad.is_speaking:
            return

        # speech end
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

            self._reset_to_idle()

    # ==========================================
    # PROCESS
    # ==========================================

    def _process_command_audio(
        self,
        audio_bytes: bytes
    ):

        transcript = self.stt.transcribe(
            audio_bytes
        )

        print(f"📝 Transcript: {transcript}")

        if not transcript:
            self.tts.on_error()
            return

        # NLP + NLU
        intent_result = self.processor.process(
            transcript
        )

        print(f"🧠 Intent: {intent_result}")

        # ROUTER
        response = self.router.route(
            intent_result
        )

        print(f"🤖 Response: {response}")

        if response:
            self.tts.say(response)
        else:
            self.tts.on_error()

    # ==========================================
    # RESET
    # ==========================================

    def _reset_to_idle(self):

        self.session.reset()

        self.vad.reset()

        self.state = AssistantState.IDLE