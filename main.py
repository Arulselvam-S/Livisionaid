import cv2
import time

from outdoor.yolo_detection import detect_objects
from utils.direction import get_direction
from utils.distance import estimate_distance
from utils.speech import speak

speak("Blind assistant started. Scanning surroundings.")

cap = cv2.VideoCapture(0)

last_spoken_time = 0
speech_delay = 3

# objects important for blind navigation
important_objects = [
    "person",
    "car",
    "bus",
    "truck",
    "motorcycle",
    "bicycle",
    "chair",
    "bench",
    "traffic light"
]

# dangerous moving objects
danger_objects = ["car", "bus", "truck", "motorcycle", "bicycle"]

while True:

    ret, frame = cap.read()

    if not ret:
        break

    objects = detect_objects(frame)

    for obj in objects:

        label = obj["label"]
        box = obj["box"]

        # ignore useless detections
        if label not in important_objects:
            continue

        direction = get_direction(box, frame.shape[1])
        distance = estimate_distance(box)

        # vehicle warning
        if label in danger_objects:
            message = f"Warning. {label} approaching from {direction}"

        # obstacle ahead
        elif direction == "ahead":
            message = f"Obstacle ahead. {label}"

        else:
            message = f"{label} on your {direction}"

        print(message)

        current_time = time.time()

        if current_time - last_spoken_time > speech_delay:
            speak(message)
            last_spoken_time = current_time

        x1, y1, x2, y2 = box

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

        cv2.putText(frame,
                    label,
                    (x1, y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0,255,0),
                    2)

    cv2.imshow("Blind Assistant Camera", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == 27 or key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()