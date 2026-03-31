import os

import praw


WATCH_SUBREDDITS = [
    "stocks",
    "investing",
    "wallstreetbets",
]


def get_reddit_client():
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT", "portfolio-cli/0.1")

    if not client_id or not client_secret:
        return None

    try:
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
            check_for_async=False,
        )
        return reddit
    except Exception:
        return None


def get_social_mentions(symbol: str, limit: int = 10):
    reddit = get_reddit_client()

    if reddit is None:
        return {
            "mentions": 0,
            "posts": [],
            "source": "reddit",
        }

    query = symbol.upper()
    posts = []
    mentions = 0

    try:
        subreddit = reddit.subreddit("+".join(WATCH_SUBREDDITS))

        for submission in subreddit.search(query, limit=limit, sort="new"):
            title = submission.title or ""
            selftext = submission.selftext or ""

            text = f"{title} {selftext}".upper()

            if query in text:
                mentions += 1

            posts.append({
                "title": title,
                "subreddit": str(submission.subreddit),
                "url": f"https://reddit.com{submission.permalink}",
            })

        return {
            "mentions": mentions,
            "posts": posts,
            "source": "reddit",
        }

    except Exception:
        return {
            "mentions": 0,
            "posts": [],
            "source": "reddit",
        }
