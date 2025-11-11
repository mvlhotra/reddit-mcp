from fastmcp import FastMCP
import os
from dotenv import load_dotenv
from redditwarp.ASYNC import Client
import asyncio
import logging
from typing import List, Dict, Any

# --------------------------------------------------
# Init + Env
# --------------------------------------------------

load_dotenv()
app = FastMCP("reddit_insight")
logging.basicConfig(level=logging.WARNING)

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")

# Initialize authenticated RedditWarp client (app-only)
client = Client(REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET)

# --------------------------------------------------
# Text filters and classifiers
# --------------------------------------------------

def classify_text(text: str) -> str | None:
    t = text.lower()
    if any(w in t for w in ["tired", "exhausted", "overwhelmed", "frustrated", "bloated", "irritable", "struggling", "no energy"]):
        return "Recurring Frustrations"
    if any(w in t for w in ["i tried", "doesn't work", "didn't help", "stopped working", "no results", "nothing works"]):
        return "Failed Solutions"
    if any(w in t for w in ["i wish", "i want", "i need", "looking for", "hoping for", "would love", "why isn't there"]):
        return "Wish List"
    if any(w in t for w in ["gave up", "can't take it", "breaking point", "finally decided", "had enough", "fed up"]):
        return "Breaking Points"
    if any(w in t for w in ["confusing", "complicated", "takes forever", "hard to", "should be simple"]):
        return "Hidden Friction"
    return None

def is_authentic(text: str) -> bool:
    t = text.lower()
    spam = ["buy", "promo", "discount", "sponsored", "affiliate", "use my code", "product link"]
    return not any(w in t for w in spam)

# --------------------------------------------------
# Reddit fetchers (via RedditWarp)
# --------------------------------------------------

async def fetch_hot_posts(subreddit: str, limit: int = 10):
    posts = []
    async for submission in client.p.subreddit.pull.hot(subreddit, limit):
        posts.append({
            "id": submission.id,
            "title": submission.title,
            "body": getattr(submission, "body", ""),
            "score": submission.score,
            "comment_count": submission.comment_count,
            "author": submission.author_display_name or "[deleted]",
            "link": f"https://reddit.com{submission.permalink}",
            "subreddit": subreddit
        })
    return posts

async def fetch_post_comments(post_id: str, limit: int = 20):
    try:
        comments = []
        comment_tree = await client.p.comment_tree.fetch(post_id, sort="top", limit=limit)
        for c in comment_tree.children:
            if not hasattr(c, "value") or not getattr(c.value, "body", None):
                continue
            comments.append(c.value.body.strip())
        return comments
    except Exception as e:
        logging.warning(f"Error fetching comments for {post_id}: {e}")
        return []

# --------------------------------------------------
# MCP Tool
# --------------------------------------------------

@app.tool(name="reddit_research", description="Analyze Reddit discussions for lifestyle & health pain points.")
async def reddit_research(
    subreddits: List[str],
    keywords: List[str],
    posts_per_subreddit: int = 5,
    comments_per_post: int = 20
) -> Dict[str, Any]:
    """
    Crawl Reddit via RedditWarp, gather user language, and group by pain-point type.
    """
    categories: Dict[str, List[Dict[str, Any]]] = {
        "Recurring Frustrations": [],
        "Failed Solutions": [],
        "Wish List": [],
        "Breaking Points": [],
        "Hidden Friction": [],
    }

    for sub in subreddits:
        posts = await fetch_hot_posts(sub, posts_per_subreddit)
        for post in posts:
            if not any(kw.lower() in (post["title"] + post.get("body", "")).lower() for kw in keywords):
                continue

            comments = await fetch_post_comments(post["id"], comments_per_post)
            text_blobs = [post["title"], post.get("body", "")] + comments

            for t in text_blobs:
                if not t or not is_authentic(t):
                    continue
                cat = classify_text(t)
                if cat:
                    categories[cat].append({
                        "text": t.strip(),
                        "subreddit": post["subreddit"],
                        "url": post["link"],
                    })

    output = {k: v for k, v in categories.items() if v}
    if not output:
        return {"message": "No strong signals found with current parameters."}
    return {"insights": output}

# --------------------------------------------------
# Entrypoint
# --------------------------------------------------

if __name__ == "__main__":
    asyncio.run(app.run_async())