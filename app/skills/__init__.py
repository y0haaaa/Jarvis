from app.skills.time.skill import TimeSkill
from app.skills.weather.skill import WeatherSkill

def load_skills():

    return {
        TimeSkill.intent_name: TimeSkill(),
        WeatherSkill.intent_name: WeatherSkill(),
    }