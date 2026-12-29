import json
import feedparser
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()              # reads your key from .env
client = genai.Client()    # connects to Gemini

feed = feedparser.parse("https://www.bleepingcomputer.com/feed/")
item = feed.entries[0]     # the newest story

prompt = f"""
You write posts for senpulse_tech, a tech news page.
Use only the facts given below. Do not add facts or numbers.
Write in simple English. If it is a rumour, say so.

Title: {item.title}
Summary: {item.get("summary", "")}

Return JSON with these fields:
headline (maximum 10 words),
caption (2 or 3 sentences, including why it matters),
hashtags (a list of 4)
"""

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=prompt,
    config=types.GenerateContentConfig(response_mime_type="application/json"),
)

post = json.loads(response.text)

print(post["headline"])
print()
print(post["caption"])
print("Source: BleepingComputer")
print(" ".join(post["hashtags"]))