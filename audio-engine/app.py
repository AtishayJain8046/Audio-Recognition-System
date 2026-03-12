from flask import Flask, jsonify, request
import os
import ffmpeg
import uuid
app = Flask(__name__)
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files["audio"]

    # 2️⃣ Save incoming WebM file
    webm_name = f"{uuid.uuid4()}.webm"
    webm_path = os.path.join(UPLOAD_DIR, webm_name)
    file.save(webm_path)

    # 3️⃣ Define WAV output path
    wav_path = webm_path.replace(".webm", ".wav")

    # 4️⃣ Convert WebM → WAV using ffmpeg-python
    (
        ffmpeg
        .input(webm_path)
        .output(
            wav_path,
            format="wav",
            ac=1,          # mono
            ar=16000,      # 16 kHz
            sample_fmt="s16"
        )
        .overwrite_output()
        .run(quiet=True)
    )

    return "WAV saved successfully", 200

if __name__ == "__main__":
    app.run(port=5000)