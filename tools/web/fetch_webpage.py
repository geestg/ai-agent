import requests

def fetch_webpage(url: str):
    if not url.startswith("http"):
        return "❌ URL tidak valid"

    r = requests.get(url)
    return r.text[:500]