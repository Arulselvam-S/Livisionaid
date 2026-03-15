import pyttsx3
import time

last_message = ""
last_time = 0

def speak(message):

    global last_message
    global last_time

    current_time = time.time()

    # avoid repeating same message quickly
    if message == last_message and (current_time - last_time) < 3:
        return

    last_message = message
    last_time = current_time

    engine = pyttsx3.init()
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)

    engine.say(message)
    engine.runAndWait()
    engine.stop()