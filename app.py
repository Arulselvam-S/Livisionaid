from flask import Flask, render_template, Response, request, send_from_directory
import cv2
import time
import threading
import numpy as np

from outdoor.yolo_detection import detect_objects
from utils.direction import get_direction

app = Flask(__name__, template_folder="templates")

# Laptop camera (optional)
cap = cv2.VideoCapture(0)

# Speech control (for laptop only)
last_spoken_time = 0
speech_delay = 3
last_message = ""


# 🔊 Non-blocking speech (Laptop only)
def speak_async(msg):
    """Server-side laptop TTS"""
    from utils.speech import speak
    threading.Thread(target=speak, args=(msg,)).start()


# 🔥 Shared detection logic
def process_logic(objects, frame):
    message_parts = []
    path_blocked = False

    # limit objects
    objects = objects[:5]

    for obj in objects:
        label = obj["label"]
        x1, y1, x2, y2 = obj["box"]
        area = (x2 - x1) * (y2 - y1)

        if area > 50000:
            distance = "very close"
        elif area > 20000:
            distance = "near"
        else:
            distance = "far"

        direction = get_direction(obj["box"], frame.shape[1])

        # path blocking
        if direction == "ahead" and area > 20000:
            path_blocked = True

        # danger vehicles
        if label in ["car", "bus"] and distance == "very close":
            return f"Danger! {label} very close {direction}"

        phrase = f"{label} {distance} {direction}"
        message_parts.append(phrase)

    if path_blocked:
        return "Warning! Obstacle ahead. " + ", ".join(message_parts[:2])

    return ", ".join(message_parts[:3]) if message_parts else "Path is clear"


# 🔴 Laptop camera stream
def generate_frames():
    global last_spoken_time, last_message

    while True:
        success, frame = cap.read()
        if not success:
            break

        objects = detect_objects(frame)
        message = process_logic(objects, frame)
        current_time = time.time()

        # Only speak on laptop
        if message != last_message and current_time - last_spoken_time > speech_delay:
            speak_async(message)
            last_spoken_time = current_time
            last_message = message

        # draw boxes
        for obj in objects:
            x1, y1, x2, y2 = obj["box"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


# 🔥 Routes

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# 🔥 Mobile camera detection API
@app.route('/detect', methods=['POST'])
def detect():
    """
    Mobile sends a frame. Server returns text only.
    Mobile will speak this text using browser TTS.
    """
    if 'image' not in request.files:
        return "No image received", 400

    file = request.files['image']
    file_bytes = np.frombuffer(file.read(), np.uint8)
    frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if frame is None:
        return "Frame error", 400

    objects = detect_objects(frame)
    message = process_logic(objects, frame)

    # Remove server-side TTS for mobile
    # speak_async(message)

    return message


# 🔥 Serve CSS & JS
@app.route('/style.css')
def style():
    return send_from_directory("templates", "style.css")


@app.route('/script.js')
def script():
    return send_from_directory("templates", "script.js")


# 🔥 Run server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)