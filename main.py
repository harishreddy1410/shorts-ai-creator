# main.py  — works fully offline with Python 3.13
import feedparser
import sys
try:
    import audioop
except ImportError:
    import audioop_lts as audioop
    sys.modules['audioop'] = audioop

import subprocess
import shlex
import pyttsx3
import cv2
import numpy as np
from pydub import AudioSegment
import requests
import os
import re
from pydub import AudioSegment
from pydub.utils import which
# --- MoviePy imports ---
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    TextClip,
    CompositeVideoClip
)
from pexels_helper import fetch_background_video
from detect_topic_from_news import detect_visual_topic, clean_html
import moviepy.config as mp_config
from generate_scriptfromnews import generate_script
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="moviepy")
from moviepy.video.fx import fadein, fadeout
from generate_clip import generate_video_with_audio

PEXELS_API_KEY = "mlK4XnacL7Mg2mDAbRqMnXXqwrd5wM7u273K8Srrq3pF91lFfE82QFGX"

# Explicitly set paths for ffmpeg and ffprobe to ensure detection
AudioSegment.ffmpeg = which("ffmpeg") or "C:\\ProgramData\\chocolatey\\bin\\ffmpeg.exe"
AudioSegment.ffprobe = which("ffprobe") or "C:\\ProgramData\\chocolatey\\bin\\ffprobe.exe"

print("✅ ffmpeg path:", AudioSegment.ffmpeg)
print("✅ ffprobe path:", AudioSegment.ffprobe)

# ✅ Explicitly point to ImageMagick executable
mp_config.IMAGEMAGICK_BINARY = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"


def fetch_stock_video(query="nature", duration_limit=20):
    """
    Downloads a short Pexels video clip matching the given query.
    Returns the local file path.
    """
    headers = {"Authorization": PEXELS_API_KEY}
    url = f"https://api.pexels.com/videos/search?query={query}&per_page=1"
    response = requests.get(url, headers=headers)
    data = response.json()

    if not data.get("videos"):
        raise ValueError("No videos found for query:", query)

    video_url = data["videos"][0]["video_files"][0]["link"]
    video_path = "background.mp4"

    print(f"🎥 Downloading background video for '{query}'...")
    r = requests.get(video_url)
    with open(video_path, "wb") as f:
        f.write(r.content)

    print(f"✅ Background video saved at {video_path}")
    return video_path

# ========== STEP 1: FETCH LATEST NEWS ==========
def get_latest_news():
    feed_url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
    feed = feedparser.parse(feed_url)
    if feed.entries:
        latest_title = feed.entries[0].title
        latest_summary = feed.entries[0].summary
        return f"{latest_title}. {latest_summary}"
    else:
        return "No news found."

# ========== STEP 2: GENERATE SCRIPT USING OLLAMA ==========
def ollama_prompt(model, prompt):
    cmd = f'ollama run {model} {shlex.quote(prompt)}'
    result = subprocess.check_output(cmd, shell=True, text=True)
    return result.strip()



# ========== STEP 3: GENERATE VOICEOVER ==========
def text_to_speech(text, output_audio_path="voiceover.mp3"):
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)
    engine.setProperty('volume', 1.0)
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[1].id if len(voices) > 1 else voices[0].id)
    engine.save_to_file(text, output_audio_path)
    engine.runAndWait()
    print(f"✅ Voiceover saved at {output_audio_path}")
    return output_audio_path



# ========== MAIN PIPELINE ==========
if __name__ == "__main__":
    print("🚀 AI Shorts Creator Started...")
    news_text = get_latest_news()
    print(f"\n📰 Latest News:\n{news_text}\n")

    script_text = generate_script(news_text)
    print(f"\n🧠 Generated Script:\n{script_text}\n")

    audio_path = text_to_speech(script_text)
    generate_video_with_audio(script_text, audio_path)

    print("\n✅ Done! Your AI-generated YouTube Short is ready.")
