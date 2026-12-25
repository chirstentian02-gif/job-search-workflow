"""Step 1. Build search links to open in your own browser. Nothing is scraped."""
from urllib.parse import quote_plus


def links(sources):
    days = int(sources.get("posted_within_days", 7))
    for site in sources["sites"]:
        for query in sources["queries"]:
            for place in sources["locations"]:
                url = site["url"].format(query=quote_plus(query), location=quote_plus(place),
                                         days=days, seconds=days * 86400)
                yield site["name"], query, place, url
