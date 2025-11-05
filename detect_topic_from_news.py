import re
import subprocess
from bs4 import BeautifulSoup

def clean_html(raw_html: str) -> str:
    """Remove HTML tags and unnecessary characters."""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def detect_visual_topic(news_text: str, model: str = "llama3.1", timeout: int = 30) -> str:
    """
    Extracts the visual topic using Ollama by summarizing key entities and suggesting a visual keyword.
    """
    try:
        clean_text = clean_html(news_text)

        # Prepare smarter prompt
        prompt = f"""
        You are an AI that extracts a short, visually relevant topic for video background selection.
        Given this news content, output ONLY one or two words that best represent the visual theme.
        Examples:
        - "Stock market falls" → "Finance"
        - "India beats Pakistan in cricket" → "Cricket"
        - "Floods hit Kerala" → "Floods"
        - "Elon Musk launches new rocket" → "Space"
        - "Election in New York" → "Politics"

        News content:
        {clean_text}

        Respond with ONLY the topic, no sentences or punctuation.
        """

        print("🧠 Sending prompt to Ollama for topic extraction...")
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            capture_output=True,
            text=True,
            timeout=timeout
        )

        if result.returncode != 0:
            print("⚠️ Ollama error:", result.stderr)
            return "news"

        raw_output = result.stdout.strip()
        print(f"🧠 Ollama raw topic output: {raw_output}")

        # Clean up unwanted phrases
        topic = re.sub(r"[^a-zA-Z0-9 ,\-]", "", raw_output)
        topic = topic.split("\n")[0].strip()
        if len(topic.split()) > 5 or len(topic) < 3:
            topic = "news"

        print(f"🎯 Detected visual topic: {topic}")
        return topic

    except subprocess.TimeoutExpired:
        print("⚠️ Topic detection timed out.")
        return "news"

    except Exception as e:
        print(f"❌ Topic detection failed: {e}")
        return "news"
