**Project Title:** LiveVision Aid – Real-Time Navigation Assistance System for Visually Impaired People

**Project Objective**
The aim of this project is to develop an assistive artificial intelligence system that helps visually impaired people understand their surroundings through audio feedback. The system captures real-time video using a mobile or wearable camera and analyzes the environment using computer vision and deep learning techniques. The processed information is then converted into speech so that the user can hear and understand nearby objects, obstacles, and moving vehicles.

**Problem Statement**
Visually impaired individuals face difficulties in navigating both indoor and outdoor environments. Traditional mobility tools such as white canes provide only limited obstacle detection and do not provide contextual information about surrounding objects or approaching vehicles. This project aims to bridge that gap by providing real-time environmental awareness.

**System Concept**
The proposed system detects objects around the user, estimates their direction and approximate distance, and provides spoken instructions or warnings. This allows visually impaired users to move safely and independently, especially while walking in corridors or crossing roads.

**System Workflow**

1. Camera captures live video from the user's surroundings.
2. A computer vision model detects objects such as people, vehicles, doors, chairs, and stairs.
3. The system calculates the position of objects (left, right, or center).
4. Distance estimation algorithms estimate how far the object is from the user.
5. The system generates a meaningful sentence describing the scene.
6. A Text-to-Speech engine converts the sentence into audio feedback for the user.

**Example Audio Output**

* “Car approaching from the right, 10 meters away.”
* “Person in front of you.”
* “Chair on your left.”
* “Stairs ahead.”

**Technologies Used**

Object detection is performed using deep learning models such as YOLOv5 or Single Shot MultiBox Detector.
The system converts visual information into spoken instructions using a speech engine such as Google Text-to-Speech.

**Applications**

* Road crossing assistance
* Indoor navigation
* Obstacle detection
* Environmental awareness for visually impaired individuals

**Expected Outcome**

The system provides real-time auditory descriptions of the surrounding environment, enabling visually impaired users to navigate safely and independently.
