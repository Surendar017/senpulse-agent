import base64
import json
from html import escape
from pathlib import Path
from playwright.sync_api import sync_playwright

TEXT_COLOR = "#FFFFFF"
drafts = json.loads(Path("drafts.json").read_text(encoding="utf-8"))
Path("images").mkdir(exist_ok=True)

# Use your Canva design if it exists, else a plain navy background
background = Path("background.png")
if background.exists():
    data = base64.b64encode(background.read_bytes()).decode()
    style = f"background-image:url(data:image/png;base64,{data}); background-size:cover;"
    title = ""
else:
    style = "background:#0B1F3A;"
    title = '<div style="position:absolute; top:120px; left:90px; font-size:56px; color:#39E58C;">SenPulse Tech</div>'

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1350})

    for number, draft in enumerate(drafts, start=1):
        page.set_content(f"""
<body style="margin:0; width:1080px; height:1350px; position:relative;
             font-family:Arial; color:{TEXT_COLOR}; {style}">
  {title}
  <div style="position:absolute; top:350px; left:90px; width:900px; height:650px;
              display:flex; align-items:center;">
    <div style="font-size:88px; font-weight:bold; line-height:1.2;">{escape(draft["headline"])}</div>
  </div>
  <div style="position:absolute; top:1110px; left:90px; font-size:40px;">
    Source: {escape(draft["source"])}
  </div>
</body>
""")
        page.screenshot(path=f"images/post_{number}.jpg", type="jpeg", quality=90)
        print("Created", f"images/post_{number}.jpg")

    browser.close()