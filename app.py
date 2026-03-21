from flask import Flask, render_template, Response
import cv2
import time
import threading

from outdoor.yolo_detection import detect_objects
from utils.direction import get_direction
from utils.speech import speak

app = Flask(__name__)

# Camera
cap = cv2.VideoCapture(0)

# Speech control
last_spoken_time = 0
speech_delay = 3
last_message = ""


# 🔊 Non-blocking speech
def speak_async(msg):
    threading.Thread(target=speak, args=(msg,)).start()


def generate_frames():
    global last_spoken_time, last_message

    while True:
        success, frame = cap.read()
        if not success:
            break

        objects = detect_objects(frame)

        message_parts = []
        path_blocked = False
        message = "Scanning..."

        # 🔥 Limit objects (avoid overload)
        objects = objects[:5]

        for obj in objects:
            label = obj["label"]
            x1, y1, x2, y2 = obj["box"]

            # 🔹 Distance using box area
            area = (x2 - x1) * (y2 - y1)

            if area > 50000:
                distance = "very close"
            elif area > 20000:
                distance = "near"
            else:
                distance = "far"

            direction = get_direction(obj["box"], frame.shape[1])

            # 🔹 Path blocking detection
            if direction == "ahead" and area > 20000:
                path_blocked = True

            # 🔹 Danger detection (vehicles)
            if label in ["car", "bus"] and distance == "very close":
                message = f"Danger! {label} very close {direction}"
                message_parts = []
                break

            # 🔹 Build short phrases
            if distance == "very close":
                phrase = f"{label} very close {direction}"
            elif distance == "near":
                phrase = f"{label} near {direction}"
            else:
                phrase = f"{label} far {direction}"

            message_parts.append(phrase)

        # 🔹 Final message logic
        if message.startswith("Danger"):
            pass
        elif path_blocked:
            message = "Warning! Obstacle ahead. " + ", ".join(message_parts[:2])
        else:
            message = ", ".join(message_parts[:3]) if message_parts else "Path is clear"

        # 🔹 Controlled speech (no repetition)
        current_time = time.time()
        if message != last_message and current_time - last_spoken_time > speech_delay:
            speak_async(message)
            last_spoken_time = current_time
            last_message = message

        # 🔹 Draw bounding boxes
        for obj in objects:
            x1, y1, x2, y2 = obj["box"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # Encode frame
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


if __name__ == "__main__":
    app.run(debug=True)