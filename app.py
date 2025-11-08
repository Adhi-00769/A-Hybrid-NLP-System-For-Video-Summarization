from flask import Flask, render_template, request
from utils.downloader import download_audio
from utils.transcriber import transcribe
from utils.summarizer import summarize
import os
import uuid

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    summary = ""
    if request.method == "POST":
        try:
            if "url" in request.form and request.form["url"]:
                url = request.form["url"]
                audio_path = download_audio(url)
            elif "file" in request.files:
                file = request.files["file"]
                if file.filename:
                    filename = f"{uuid.uuid4().hex}.mp4"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)

                    # Convert to MP3 using ffmpeg
                    audio_path = os.path.splitext(filepath)[0] + ".mp3"
                    os.system(f'ffmpeg -i "{filepath}" -vn -acodec libmp3lame -y "{audio_path}"')
                    os.remove(filepath)
                else:
                    raise Exception("No file selected.")
            else:
                raise Exception("No input provided.")

            transcript = transcribe(audio_path)
            summary = summarize(transcript)
        except Exception as e:
            summary = f"Error: {str(e)}"

    return render_template("index.html", summary=summary)

if __name__ == "__main__":
    os.makedirs("downloads", exist_ok=True)
    app.run(debug=True)