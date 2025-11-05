from moviepy.video.fx import fadein, fadeout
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
from moviepy.video.fx.all import fadein, fadeout


PEXELS_API_KEY = "mlK4XnacL7Mg2mDAbRqMnXXqwrd5wM7u273K8Srrq3pF91lFfE82QFGX"


import time

# ========== STEP 4: GENERATE VIDEO (OpenCV + FFmpeg merge) ==========
def generate_video_with_audio(script_text, audio_path, output_path="final_youtube_short.mp4"):
    print("🎬 Starting video generation...")

    # --- Audio setup ---
    audio = AudioSegment.from_file(audio_path)
    duration = len(audio) / 1000.0  # seconds
    print(f"🕒 Audio duration: {duration:.2f}s")

    # --- Extract keywords for background ---
    topic = detect_visual_topic(script_text)
    print(f"🎯 Detected topic for background video: {topic}")

    # --- Fetch Pexels video with retry logic ---
    bg_path = None
    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"🔍 Searching Pexels for background videos: '{topic}'... (Attempt {attempt+1}/{max_retries})")
            bg_path = fetch_background_video(
                query=topic,
                api_key=PEXELS_API_KEY,
                duration_limit=10
            )
            if bg_path and os.path.exists(bg_path):
                print(f"✅ Background video saved at {bg_path}")
                break
            else:
                print("⚠️ No valid video returned, retrying...")
        except Exception as e:
            print(f"⚠️ Error fetching video: {e}. Retrying in 2s...")
        time.sleep(2)

    # --- Fallback if retries fail ---
    if not bg_path or not os.path.exists(bg_path):
        print("❌ Failed to fetch background video after 3 retries. Using default background instead.")
        bg_path = "default_bg.mp4"
        if not os.path.exists(bg_path):
            raise FileNotFoundError("No valid background video found (Pexels + default).")

    # --- Prepare background video ---
    bg_clip = (
        VideoFileClip(bg_path)
        .resize((720, 1280))
        .loop(duration=duration)
        .set_duration(duration)
    )

    # --- Split text into readable phrases ---
    phrases = [p.strip() for p in re.split(r'[.!?]', script_text) if p.strip()]
    phrase_duration = duration / max(len(phrases), 1)
    fade_time = 0.4  # fade-in/out duration (in seconds)

    text_clips = []

    # ✅ Phase 1 — Smooth fade transitions without overlap
    for i, phrase in enumerate(phrases):
        start_time = i * (phrase_duration + 0.1)
        visible_duration = phrase_duration - fade_time

        words = phrase.split()

        if len(words) > 3:
            # 🪄 Word-by-word reveal (Phase 3)
            per_word_duration = visible_duration / len(words)
            for j, word in enumerate(words):
                reveal_clip = (
                    TextClip(
                        " ".join(words[: j + 1]),
                        fontsize=42,
                        color='white',
                        font="Arial-Bold",
                        stroke_color='black',
                        stroke_width=2,
                        method="caption",
                        size=(700, None)
                    )
                    .set_position(("center", 1000))
                    .set_start(start_time + j * per_word_duration)
                    .set_duration(per_word_duration + 0.04)
                )
                # Apply fade only to first and last few words for smooth entry/exit
                if j == 0:
                    reveal_clip = fadein(reveal_clip, fade_time / 2)
                if j == len(words) - 1:
                    reveal_clip = fadeout(reveal_clip, fade_time / 2)
                text_clips.append(reveal_clip)
        else:
            # ✨ Simple phrase with fade in/out
            txt_clip = (
                TextClip(
                    phrase,
                    fontsize=42,
                    color='white',
                    font="Arial-Bold",
                    stroke_color='black',
                    stroke_width=2,
                    method="caption",
                    size=(700, None)
                )
                .set_position(("center", 1000))
                .set_start(start_time)
                .set_duration(visible_duration + fade_time)
            )
            txt_clip = fadein(txt_clip, fade_time / 2)
            txt_clip = fadeout(txt_clip, fade_time / 2)
            txt_clip = txt_clip.resize(lambda t: 1 + 0.03 * t)

            text_clips.append(txt_clip)

    # --- Combine text + blurred background ---
    blurred_bg = bg_clip.fl_image(lambda f: cv2.GaussianBlur(f, (35, 35), 0))
    final_video = CompositeVideoClip([blurred_bg, *text_clips]).set_duration(duration)

    # --- Attach audio ---
    audio_clip = AudioFileClip(audio_path)
    final_video = final_video.set_audio(audio_clip)

    # --- Export ---
    print("🎞 Rendering final video...")
    final_video.write_videofile(
        output_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile="temp-audio.m4a",
        remove_temp=True
    )

    print(f"✅ Final video with synced voiceover saved as {output_path}")
    os.startfile(output_path)
