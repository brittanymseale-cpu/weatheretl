import requests

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"


def get_coordinates(city_name):
    """Look up latitude/longitude for a city name using Open-Meteo's geocoding API."""
    response = requests.get(GEOCODE_URL, params={"name": city_name, "count": 1})
    if response.status_code != 200:
        return None

    results = response.json().get("results")
    if not results:
        return None

    place = results[0]
    return {
        "name": place["name"],
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def fetch_weather(city_name, days=7):
    """Fetch daily weather data for a city over the past
`days` days."""
    location = get_coordinates(city_name)
    if not location:
        return None

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "past_days": days,
        "forecast_days": 1,
        "timezone": "auto",
    }

    response = requests.get(OPEN_METEO_URL, params=params)
    if response.status_code != 200:
        return None

    data = response.json()
    daily = data.get("daily", {})

    records = []
    dates = daily.get("time", [])
    highs = daily.get("temperature_2m_max", [])
    lows = daily.get("temperature_2m_min", [])
    precip = daily.get("precipitation_sum", [])

    for i in range(len(dates)):
        records.append({
            "city": location["name"],
            "date": dates[i],
            "temp_max": highs[i] if i < len(highs) else None,
            "temp_min": lows[i] if i < len(lows) else None,
            "precipitation": precip[i] if i < len(precip) else None,
        })

    return records
