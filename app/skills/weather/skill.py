class WeatherSkill:

    intent_name = "weather"

    def execute(self, intent: str="Kolomna"):
        return f"Погода в {intent} - теплая"