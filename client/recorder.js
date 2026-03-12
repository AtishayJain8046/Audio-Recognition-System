const recorder = document.getElementById('record');
const audioPlayer = document.getElementById('audio');
const stop = document.getElementById('stop');
const status = document.getElementById('status');
const send = document.getElementById('send');
let mediaRecorder;
let audioChunks = [];
let audioBlob;
let formData;

recorder.addEventListener("click", async () => {
    status.textContent = "Recording...";
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];

    mediaRecorder.ondataavailable = event => {
        audioChunks.push(event.data);
    };
    mediaRecorder.onstop = async () => {
        audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
        const audioUrl = URL.createObjectURL(audioBlob);
        audioPlayer.src = audioUrl;

        formData = new FormData();
        formData.append("audio", audioBlob, "recording.webm");
        
        console.log("audioBlob", audioBlob);
    };


    mediaRecorder.start();
    console.log("recording started");


    
});
stop.addEventListener("click", () => {
        mediaRecorder.stop();
        console.log("recording stopped");
        status.textContent = "Recording stopped.";
        audioPlayer.load();
        audioPlayer.controls = true;
    });
send.addEventListener("click", async () => {
    if (audioChunks.length === 0) {
        alert("No audio recorded to send.");
        return;
    }
    
    if (!formData || !audioBlob) {
        alert("Please record and stop audio first.");
        return;
    }

    try {
        const response = await fetch('http://localhost:3000/upload', {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            console.log("Audio sent successfully.");
        } else {
            console.error("Failed to send audio.");
        }
    } catch (error) {
        console.error("Error sending audio:", error);
    }
});