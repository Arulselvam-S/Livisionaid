// script.js

const video = document.getElementById("video");
const status = document.getElementById("status");

let isSpeaking = false;
let nextMessage = null;

// Start mobile camera
async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: { ideal: "environment" } },
            audio: false
        });

        video.srcObject = stream;
        await video.play();
        status.innerText = "Camera started";

        sendFrames();
    } catch (err) {
        status.innerText = "Camera permission denied or not supported";
        console.error("Camera error:", err);
    }
}

// Speak detection message fully
function speakText(msg) {
    if (!('speechSynthesis' in window)) return;
    msg = msg.trim();
    if (!msg) return;

    if (isSpeaking) {
        // store latest message for after current finishes
        nextMessage = msg;
        return;
    }

    isSpeaking = true;
    const utterance = new SpeechSynthesisUtterance(msg);
    utterance.lang = 'en-US';

    utterance.onend = () => {
        isSpeaking = false;
        if (nextMessage) {
            const pending = nextMessage;
            nextMessage = null;
            speakText(pending); // speak latest pending
        }
    };

    window.speechSynthesis.speak(utterance);
}

// Send frames to Flask for detection
async function sendFrames() {
    const canvas = document.createElement("canvas");
    const context = canvas.getContext("2d");

    setInterval(async () => {
        if (video.readyState < 2) return;

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/jpeg"));
        if (!blob) return;

        const formData = new FormData();
        formData.append("image", blob, "frame.jpg");

        try {
            const response = await fetch("/detect", { method: "POST", body: formData });
            if (!response.ok) throw new Error("Server error");

            const text = await response.text();
            status.innerText = text;

            speakText(text); // speak latest detection fully

        } catch (err) {
            status.innerText = "Detection error";
            console.error("Detection error:", err);
        }

    }, 1500); // interval adjustable
}

// Start camera
startCamera();