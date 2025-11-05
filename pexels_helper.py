import requests
import random
import os

def fetch_background_video(query="nature", api_key=None, duration_limit=20, save_path="background.mp4"):
    """
    Fetches a vertical (portrait) background video from Pexels and saves it locally.

    Args:
        query (str): Search keyword for the background video.
        api_key (str): Your Pexels API key.
        duration_limit (int): Max clip duration to fetch (in seconds).
        save_path (str): Output path for the downloaded video.

    Returns:
        str: Path to the saved video file, or None if download fails.
    """
    if not api_key:
        raise ValueError("❌ Pexels API key is required!")

    headers = {"Authorization": api_key}
    params = {
        "query": query,
        "orientation": "portrait",
        "size": "medium",
        "per_page": 10
    }

    print(f"🔍 Searching Pexels for background videos: '{query}'...")
    res = requests.get("https://api.pexels.com/videos/search", headers=headers, params=params)

    if res.status_code != 200:
        print(f"❌ Failed to fetch videos: {res.status_code} - {res.text}")
        return None

    data = res.json()
    if not data.get("videos"):
        print("⚠️ No videos found for the given query.")
        return None

    video = random.choice(data["videos"])
    video_url = None

    # Pick the best quality portrait clip shorter than duration_limit
    for f in video["video_files"]:
        if f["width"] < f["height"] and f["quality"] == "hd" and f["file_type"] == "video/mp4":
            if f["link"]:
                video_url = f["link"]
                break

    if not video_url:
        print("⚠️ Could not find a suitable vertical video.")
        return None

    print(f"⬇️ Downloading background video from {video_url} ...")
    video_data = requests.get(video_url, stream=True)
    with open(save_path, "wb") as f:
        for chunk in video_data.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    print(f"✅ Background video saved at {save_path}")
    return save_path
