from app.skills.time.skill import TimeSkill
from app.skills.weather.skill import WeatherSkill
from app.skills.gesture.skill import GestureSkill
from app.skills.timer.skill import TimerSkill

def load_skills():

    return {
        TimeSkill.intent_name: TimeSkill(),
        WeatherSkill.intent_name: WeatherSkill(),
        GestureSkill.intent_name: GestureSkill(),
        TimerSkill.intent_name: TimerSkill(),
    }