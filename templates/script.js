const video = document.getElementById("video");
const status = document.getElementById("status");

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: "environment"
            },
        });

        video.srcObject = stream;
        status.innerText = "Camera started";

        sendFrames();

    } catch (err) {
        status.innerText = "Camera permission denied or not supported";
        console.log(err);
    }
}

async function sendFrames() {

    const canvas = document.createElement("canvas");
    const context = canvas.getContext("2d");

    setInterval(async () => {

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        context.drawImage(video, 0, 0);

        const blob = await new Promise(resolve =>
            canvas.toBlob(resolve, "image/jpeg")
        );

        const formData = new FormData();
        formData.append("image", blob);

        try {
            const response = await fetch("/detect", {
                method: "POST",
                body: formData
            });

            const text = await response.text();
            status.innerText = text;

        } catch (err) {
            status.innerText = "Detection error";
        }

    }, 2000);
}

startCamera();