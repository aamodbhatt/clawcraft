import re
from collections import Counter

import httpx


def fetch_reddit_signals(subreddit: str, limit: int = 10) -> list[dict]:
    url = f"https://www.reddit.com/r/{subreddit}.json?limit={limit}"
    headers = {"User-Agent": "clawcraft/0.1"}
    try:
        with httpx.Client(timeout=8.0, headers=headers) as client:
            response = client.get(url)
            response.raise_for_status()
            children = response.json().get("data", {}).get("children", [])
        return [
            {
                "title": child["data"].get("title", ""),
                "score": child["data"].get("score", 0),
                "url": child["data"].get("url", ""),
            }
            for child in children
        ]
    except Exception:  # pylint: disable=broad-except
        return [
            {
                "title": f"Reddit connector unavailable for r/{subreddit}; running in fallback mode",
                "score": 0,
                "url": "",
            }
        ]


def fetch_rss_signals(feed_url: str, limit: int = 10) -> list[dict]:
    try:
        with httpx.Client(timeout=8.0) as client:
            response = client.get(feed_url)
            response.raise_for_status()

        titles = re.findall(r"<title>(.*?)</title>", response.text, re.IGNORECASE | re.DOTALL)
        cleaned = [re.sub(r"<.*?>", "", title).strip() for title in titles]
        return [{"title": title, "score": 1} for title in cleaned[:limit] if title]
    except Exception:  # pylint: disable=broad-except
        return [{"title": "RSS connector unavailable; fallback topic sample", "score": 0}]


def detect_trends(headlines: list[str], top_n: int = 8) -> list[tuple[str, int]]:
    stop_words = {
        "the",
        "and",
        "for",
        "with",
        "this",
        "that",
        "from",
        "your",
        "about",
        "into",
        "what",
        "when",
    }
    token_counter: Counter = Counter()
    for headline in headlines:
        for token in re.findall(r"[A-Za-z]{4,}", headline.lower()):
            if token not in stop_words:
                token_counter[token] += 1
    return token_counter.most_common(top_n)
