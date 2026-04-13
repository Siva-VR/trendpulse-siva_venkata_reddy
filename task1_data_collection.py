import requests
import json
import os
import time
from datetime import datetime

# API setup
BASE_URL = "https://hacker-news.firebaseio.com/v0"
HEADERS = {"User-Agent": "TrendPulse/1.0"}

# keywords for each category
categories = {
    "technology": ["ai", "software", "tech", "code", "computer", "data", "cloud", "api", "gpu", "llm"],
    "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
    "sports": ["nfl", "nba", "fifa", "sport", "game", "team", "player", "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology", "discovery", "nasa", "genome"],
    "entertainment": ["movie", "film", "music", "netflix", "game", "book", "show", "award", "streaming"]
}

# Step 1: get top story ids
try:
    res = requests.get(f"{BASE_URL}/topstories.json", headers=HEADERS)
    top_ids = res.json()[:500]
except:
    print("Error fetching top stories")
    top_ids = []

all_stories = []

# current time
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# loop through categories
for category, keywords in categories.items():
    count = 0
    print("Category:", category)

    for sid in top_ids:
        if count >= 25:
            break

        try:
            url = f"{BASE_URL}/item/{sid}.json"
            res = requests.get(url, headers=HEADERS)
            story = res.json()
        except:
            print("Error fetching story", sid)
            continue

        if not story or story.get("type") != "story":
            continue

        title = story.get("title", "")
        if title == "":
            continue

        # match keywords
        title_lower = title.lower()
        found = False

        for word in keywords:
            if word in title_lower:
                found = True
                break

        if found:
            data = {
                "post_id": story.get("id"),
                "title": title,
                "category": category,
                "score": story.get("score", 0),
                "num_comments": story.get("descendants", 0),
                "author": story.get("by", ""),
                "collected_at": current_time
            }

            all_stories.append(data)
            count += 1

    # required sleep after each category
    time.sleep(2)

# Step 3: save file
os.makedirs("data", exist_ok=True)

filename = f"data/trends_{datetime.now().strftime('%Y%m%d')}.json"

with open(filename, "w", encoding="utf-8") as f:
    json.dump(all_stories, f, indent=4)

print(f"Collected {len(all_stories)} stories. Saved to {filename}")