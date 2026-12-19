import html
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})

print("Searching for recent library news (this may take 30-60 seconds)...")

interaction = client.interactions.create(
    agent="antigravity-preview-09-2026",
    environment="remote",
    input="""
    Search the web for recent news and stories related to public libraries from the past week or so.
    Save a single valid JSON file to workspace/news.json with this exact structure:
    {
      "ohio": [
        {"title": "...", "source": "...", "url": "https://...", "summary": "1-2 sentence summary."}
      ],
      "national": [
        {"title": "...", "source": "...", "url": "https://...", "summary": "1-2 sentence summary."}
      ],
      "international": [
        {"title": "...", "source": "...", "url": "https://...", "summary": "1-2 sentence summary."}
      ]
    }
    Include 3 to 5 real, verified stories in each category. Do not include markdown fences inside the file—just raw valid JSON.
    """,
)

# Download news.json from the sandbox
raw_bytes = client.environments.files.download(
    environment=interaction.environment_id,
    path="workspace/news.json",
)
data = json.loads(raw_bytes.decode("utf-8"))

def render_cards(stories):
    cards = []
    for s in stories:
        title = html.escape(s.get("title", "Untitled"))
        source = html.escape(s.get("source", "News Source"))
        url = html.escape(s.get("url", "#"))
        summary = html.escape(s.get("summary", ""))
        cards.append(f"""
        <article class="card">
          <div class="card-source">{source}</div>
          <h3><a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a></h3>
          <p>{summary}</p>
          <a class="read-link" href="{url}" target="_blank" rel="noopener noreferrer">Read article &rarr;</a>
        </article>""")
    return "\n".join(cards)

# Load locked LPLS template and inject stories
template = Path("template.html").read_text(encoding="utf-8")
now_str = datetime.now(ZoneInfo("America/New_York")).strftime("%b %d, %Y at %I:%M %p EST")

output_html = (
    template
    .replace("{{DATE_TIME}}", now_str)
    .replace("{{OHIO_STORIES}}", render_cards(data.get("ohio", [])))
    .replace("{{NATIONAL_STORIES}}", render_cards(data.get("national", [])))
    .replace("{{INTERNATIONAL_STORIES}}", render_cards(data.get("international", [])))
)

Path("index.html").write_text(output_html, encoding="utf-8")
print("Done! Saved branded dashboard to index.html")
