from flask import Flask, render_template, Response
import cv2
import time

from outdoor.yolo_detection import detect_objects
from utils.direction import get_direction
from utils.speech import speak

app = Flask(__name__)

cap = cv2.VideoCapture(0)
last_spoken_time = 0
speech_delay = 3

def generate_frames():
    global last_spoken_time

    while True:
        success, frame = cap.read()
        if not success:
            break

        objects = detect_objects(frame)
        message = "Scanning..."

        for obj in objects:
            label = obj["label"]
            box = obj["box"]

            direction = get_direction(box, frame.shape[1])

            if direction == "ahead":
                message = f"Obstacle ahead: {label}"
                break
            else:
                message = f"{label} on {direction}"

        # speak
        current_time = time.time()
        if current_time - last_spoken_time > speech_delay:
            speak(message)
            last_spoken_time = current_time

        # draw box
        for obj in objects:
            x1, y1, x2, y2 = obj["box"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

        # encode frame
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

app.run(debug=True)