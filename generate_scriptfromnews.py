import subprocess
import re
from bs4 import BeautifulSoup

def clean_html(raw_html: str) -> str:
    """Remove HTML tags and unnecessary whitespace."""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator=" ")
    return re.sub(r"\s+", " ", text).strip()


def generate_script(news_text: str, model: str = "llama3.1", timeout: int = 100) -> str:
    """
    Generate a concise video narration script based on latest news using Ollama.
    ✅ Compatible with Windows (no write() argument type errors)
    """
    try:
        clean_text = clean_html(news_text)
        if not clean_text or len(clean_text.split()) < 5:
            print("⚠️ Not enough valid news text, skipping script generation.")
            return "Unable to generate script due to missing news content."

        prompt = f"""
        You are a skilled news narrator for YouTube Shorts.
        Write a 100–120 word engaging narration script for a video
        based on this news:

        {clean_text}

        Keep it:
        - Conversational and natural
        - Neutral tone
        - No meta text (like “Here’s a script”)
        Return only the final narration.
        """

        print("🧠 Generating script using Ollama...")

        # ✅ Use bytes input, no text mode
        process = subprocess.Popen(
            ["ollama", "run", model],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        stdout, stderr = process.communicate(input=prompt.encode("utf-8"), timeout=timeout)

        if process.returncode != 0:
            print(f"⚠️ Ollama error: {stderr.decode('utf-8', errors='ignore')}")
            return "Script generation failed."

        script = stdout.decode("utf-8", errors="ignore").strip()
        script = re.sub(r"[\r\n]+", " ", script).strip()

        print(f"✅ Generated Script:\n{script}\n")
        return script or "Script generation failed."

    except subprocess.TimeoutExpired:
        print("⚠️ Script generation timed out.")
        return "Script generation timed out."

    except Exception as e:
        print(f"❌ Script generation failed: {e}")
        return "Script generation failed."
