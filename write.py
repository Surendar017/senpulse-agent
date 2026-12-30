import json
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from collect import get_new_stories, mark_used

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=60000))
DRAFTS_FILE = Path("drafts.json")

drafts = []
if DRAFTS_FILE.exists():
    drafts = json.loads(DRAFTS_FILE.read_text(encoding="utf-8"))

print("Collecting news...", flush=True)
stories = get_new_stories()[:3]
print(f"Found {len(stories)} stories")

for story in stories:
    print(f"\nWriting: {story['title']}", flush=True)
    prompt = f"""
You write posts for senpulse_tech, a tech news page.
Use only the facts given below. Do not add facts or numbers.
Write in simple English. If it is a rumour, say so.

Title: {story['title']}
Summary: {story['summary']}

Return JSON with these fields:
headline (maximum 10 words),
caption (the most important details in 3 to 5 short sentences, then why it matters; if the summary has few details, keep it short and do not guess, The headline must not claim more than the summary says.
For "why it matters", say who is affected and what they should do, only if the summary supports it. Do not use filler.),
hashtags (a list of 4)
"""
    post = None
    for model in ["gemini-3.8-flash", "gemini-3.5-flash-lite"]:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json"),
                )
                post = json.loads(response.text)
                break
            except Exception as error:
                print(f"{model} failed: {error}")
                time.sleep(10)
        if post:
            break

    if post is None:
        print("Skipped for now")
        continue

    post["source"] = story["source"]
    post["link"] = story["link"]
    drafts.append(post)
    DRAFTS_FILE.write_text(json.dumps(drafts, indent=2), encoding="utf-8")
    mark_used(story["link"])
    print("Saved:", post["headline"])