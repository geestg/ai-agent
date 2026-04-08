import requests

def weather_today(city: str):
    if not city:
        city = "Laguboti"

    # 🔥 normalize (ambil keyword penting aja)
    city = city.lower()

    if "toba" in city or "laguboti" in city or "sitoluama" in city:
        city = "Laguboti"

    url = f"https://wttr.in/{city}?format=3"

    r = requests.get(url)
    r.encoding = "utf-8"

    return r.text