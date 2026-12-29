import feedparser
from calendar import timegm
from datetime import datetime, timedelta, timezone

SOURCES = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "TechCrunch": "https://techcrunch.com/feed/",
    "IEEE Spectrum": "https://spectrum.ieee.org/feeds/topic/robotics.rss",
    "BleepingComputer": "https://www.bleepingcomputer.com/feed/",
}

cutoff = datetime.now(timezone.utc) - timedelta(hours=48)

for name, url in SOURCES.items():
    feed = feedparser.parse(url)
    print(f"\n=== {name} ({len(feed.entries)} items in feed) ===")
    shown = 0

    for item in feed.entries:
        time_parts = item.get("published_parsed") or item.get("updated_parsed")
        if not time_parts:
            continue

        published = datetime.fromtimestamp(timegm(time_parts), tz=timezone.utc)
        if published > cutoff:
            print("-", item.title)
            print("  ", item.link)
            shown += 1

        if shown == 3:
            break

    if shown == 0:
        print("Nothing new in the last 48 hours")