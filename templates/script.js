// script.js

const video = document.getElementById("video");
const status = document.getElementById("status");

let lastMessage = "";    // last spoken message
let speakTimer = null;   // debounce timer
let sendingFrame = false; // prevent overlapping fetches

// Start camera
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
        console.error(err);
    }
}

// Speak latest detection fully
function speakText(msg) {
    msg = msg.trim();
    if (!msg || msg === lastMessage) return;

    lastMessage = msg;

    // Cancel ongoing speech to speak latest message
    window.speechSynthesis.cancel();

    // Split long sentences to avoid cutting off
    const chunks = msg.match(/.{1,80}(\s|$)/g) || [msg];
    let index = 0;

    function speakChunk() {
        if (index >= chunks.length) return;
        const utterance = new SpeechSynthesisUtterance(chunks[index]);
        utterance.lang = 'en-US';
        utterance.onend = () => {
            index++;
            speakChunk();
        };
        window.speechSynthesis.speak(utterance);
    }

    speakChunk();
}

// Send frames to Flask for detection
async function sendFrames() {
    const canvas = document.createElement("canvas");
    const context = canvas.getContext("2d");

    setInterval(async () => {
        if (video.readyState < 2) return;
        if (sendingFrame) return; // skip if a fetch is ongoing
        sendingFrame = true;

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/jpeg"));
        if (!blob) {
            sendingFrame = false;
            return;
        }

        const formData = new FormData();
        formData.append("image", blob, "frame.jpg");

        try {
            const response = await fetch("/detect", { method: "POST", body: formData });
            if (!response.ok) throw new Error("Server error");

            const text = await response.text();
            status.innerText = text;

            // Debounce speaking slightly
            if (speakTimer) clearTimeout(speakTimer);
            speakTimer = setTimeout(() => speakText(text), 100);

        } catch (err) {
            status.innerText = "Detection error";
            console.error(err);
        }

        sendingFrame = false;
    }, 1000); // interval 1s
}

startCamera();