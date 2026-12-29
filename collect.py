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

# Load the links used in earlier runs
if HISTORY_FILE.exists():
    used = set(json.loads(HISTORY_FILE.read_text(encoding="utf-8")))
else:
    used = set()

cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS)

for name, url in SOURCES.items():
    feed = feedparser.parse(url)
    print(f"\n=== {name} ({len(feed.entries)} items in feed) ===")
    shown = 0

    for item in feed.entries:
        time_parts = item.get("published_parsed") or item.get("updated_parsed")
        if not time_parts:
            continue

        published = datetime.fromtimestamp(timegm(time_parts), tz=timezone.utc)
        if published > cutoff and item.link not in used:
            print("-", item.title)
            print("  ", item.link)
            used.add(item.link)
            shown += 1

        if shown == 3:
            break

    if shown == 0:
        print(f"Nothing new in the last {HOURS} hours")

# Save the links for next time
HISTORY_FILE.write_text(json.dumps(sorted(used), indent=2), encoding="utf-8")