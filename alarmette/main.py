from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.audio import SoundLoader
from datetime import datetime
from kivy.clock import Clock
import random
import os 
os.environ["KIVY_HOME"] = "D:/kivy_data"

def generate_question():
    operators = ["+", "-", "*", "/"]
    op = random.choice(operators)

    if op in ["+", "-"]:
        a = random.randint(100, 9999)   
        b = random.randint(100, 9999)
    else:
        a = random.randint(10, 99)      
        b = random.randint(10, 99)

    if op == "/":
        a = a * b  # ensures clean division

    question = f"{a} {op} {b}"
    answer = eval(question)
    return question, answer

class MathAlarm(BoxLayout):
    def __init__(self, **kwargs):
        super(MathAlarm, self).__init__(**kwargs)
        self.orientation = "vertical"

        # Alarm time input
        self.add_widget(Label(text="Enter alarm time (HH:MM, 24hr):"))
        self.time_input = TextInput(hint_text="07:30", multiline=False)
        self.add_widget(self.time_input)

        self.set_button = Button(text="Set Alarm")
        self.set_button.bind(on_press=self.set_alarm)
        self.add_widget(self.set_button)

        self.status_label = Label(text="No alarm set")
        self.add_widget(self.status_label)

        self.alarm_time = None
        Clock.schedule_interval(self.check_alarm, 1)

        # Quiz elements (initially disabled)
        self.total_questions = 10
        self.answered = 0

        self.progress_label = Label(text="")
        self.add_widget(self.progress_label)
        
        self.question_label = Label(text="")
        self.add_widget(self.question_label)

        self.answer_input = TextInput(hint_text="Enter your answer", multiline=False, disabled=True)
        self.add_widget(self.answer_input)

        self.submit_button = Button(text="Submit", on_press=self.check_answer, disabled=True)
        self.add_widget(self.submit_button)

        self.result_label = Label(text="")
        self.add_widget(self.result_label)

        # Load alarm sound (but don’t play yet)
        self.sound = SoundLoader.load("alarm.wav") 
        if self.sound:
            self.sound.loop = True  

    def set_alarm(self, instance):
        time_str = self.time_input.text.strip()
        try:
            self.alarm_time = datetime.strptime(time_str, "%H:%M").time()
            self.status_label.text = f"⏰ Alarm set for {self.alarm_time.strftime('%H:%M')}"
        except ValueError:
            self.status_label.text = "❌ Invalid format! Use HH:MM (24hr)."

    def check_alarm(self, dt):
        if self.alarm_time:
            now = datetime.now().time().replace(second=0, microsecond=0)
            if now == self.alarm_time:
                self.trigger_alarm()
            # Prevent retriggering every second
                self.alarm_time = None  
                Clock.unschedule(self.check_alarm)

    def trigger_alarm(self):
        self.status_label.text = "🚨 ALARM!!! Solve the quiz to stop it."
        
        # Enable quiz
        self.answer_input.disabled = False
        self.submit_button.disabled = False

        # Start sound
        if self.sound:
            self.sound.play()

        # Generate first question
        self._new_question()

    def _new_question(self):
        current_index = self.answered + 1
        self.progress_label.text = f"Question {current_index}/{self.total_questions}"

        self.question, self.answer = generate_question()
        self.question_label.text = f"Solve: {self.question}"

        self.result_label.text = ""
        self.answer_input.text = ""
        self.answer_input.focus = True

    def check_answer(self, instance):
        user_answer = self.answer_input.text.strip()
        try:
            if int(user_answer) == self.answer:
                self.answered += 1

                if self.answered >= self.total_questions:
                    self.progress_label.text = f"Question {self.total_questions}/{self.total_questions}"
                    self.question_label.text = "✅ Correct! Alarm dismissed"
                    self.result_label.text = ""

                    if self.sound:
                        self.sound.stop()

                    self.submit_button.disabled = True
                    self.answer_input.disabled = True
                else:
                    self.result_label.text = f"✅ Correct ({self.answered}/{self.total_questions})"
                    self._new_question()
            else:
                self.result_label.text = "❌ Wrong! Try again."
        except ValueError:
            self.result_label.text = "Please enter a number."

class MathAlarmApp(App):
    def build(self):
        return MathAlarm()  

if __name__ == "__main__":
    MathAlarmApp().run()
