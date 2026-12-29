import json
import feedparser
from calendar import timegm
from datetime import datetime, timedelta, timezone
from pathlib import Path

SOURCES = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "TechCrunch": "https://techcrunch.com/feed/",
    "IEEE Spectrum": "https://spectrum.ieee.org/feeds/topic/robotics.rss",
    "BleepingComputer": "https://www.bleepingcomputer.com/feed/",
}
HOURS = 48
HISTORY_FILE = Path("history.json")

def load_used():
    if HISTORY_FILE.exists():
        return set(json.loads(HISTORY_FILE.read_text(encoding="utf-8")))
    return set()

def mark_used(link):
    used = load_used()
    used.add(link)
    HISTORY_FILE.write_text(json.dumps(sorted(used), indent=2), encoding="utf-8")

def get_new_stories():
    used = load_used()
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS)
    stories = []
    for name, url in SOURCES.items():
        for item in feedparser.parse(url).entries:
            time_parts = item.get("published_parsed") or item.get("updated_parsed")
            if not time_parts:
                continue
            published = datetime.fromtimestamp(timegm(time_parts), tz=timezone.utc)
            if published > cutoff and item.link not in used:
                stories.append({"source": name, "title": item.title,
                                "summary": item.get("summary", ""), "link": item.link})
                break   # one story from each source
    return stories