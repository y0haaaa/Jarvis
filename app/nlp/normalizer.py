import re
import pymorphy3


class TextNormalizer:
    """
    NLP preprocessing layer.

    Responsibilities:
    - lowercase
    - punctuation cleanup
    - stop words removal
    - synonym normalization
    - lemmatization
    """

    def __init__(self):

        self.morph = pymorphy3.MorphAnalyzer()

        # Канонические слова
        self.synonyms = {

            "найти": [
                "найди",
                "покажи",
                "отыщи",
                "выведи"
            ],

            "картинка": [
                "картинки",
                "фото",
                "фотки",
                "изображения",
                "изображение"
            ],

            "включить": [
                "включи",
                "запусти",
                "активируй",
                "вруби"
            ],

            "выключить": [
                "выключи",
                "отключи",
                "выруби"
            ],

            "открыть": [
                "открой",
                "запусти"
            ]
        }

        # reverse index
        self.reverse_synonyms = {}

        for canonical, variants in self.synonyms.items():
            for variant in variants:
                self.reverse_synonyms[variant] = canonical

        self.stop_words = {
            "пожалуйста",
            "скажи",
            "расскажи",
            "мне",
            "ну",
            "а",
            "и"
        }

    def normalize(self, text: str) -> str:

        if not text:
            return ""

        # lowercase
        text = text.lower()

        # remove punctuation
        text = re.sub(r"[^\w\s]", " ", text)

        # remove extra spaces
        text = re.sub(r"\s+", " ", text).strip()

        words = text.split()

        normalized_words = []

        for word in words:

            # skip stop words
            if word in self.stop_words:
                continue

            # synonym replacement
            if word in self.reverse_synonyms:
                word = self.reverse_synonyms[word]

            # lemmatization
            else:
                try:
                    parsed = self.morph.parse(word)[0]
                    word = parsed.normal_form
                except Exception:
                    pass

            normalized_words.append(word)

        return " ".join(normalized_words)