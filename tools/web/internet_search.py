import requests

def internet_search(query: str):
    url = f"https://duckduckgo.com/html/?q={query}"
    r = requests.get(url)
    return r.text[:500]