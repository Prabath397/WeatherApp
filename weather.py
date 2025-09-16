# weather.py
import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")  # must be set (see README)
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

def get_weather(city, api_key=API_KEY, units="metric"):
    if not api_key:
        raise ValueError("API key not found. Set OPENWEATHER_API_KEY in env or .env file.")
    params = {
        "q": city,
        "appid": api_key,
        "units": units  # "metric" for °C, "imperial" for °F
    }
    try:
        resp = requests.get(BASE_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return data
    except requests.exceptions.HTTPError as e:
        # API returns non-200 (like 404 city not found) -> include message
        try:
            err = resp.json()
            msg = err.get("message", "")
        except Exception:
            msg = ""
        raise RuntimeError(f"HTTP Error: {e}. {msg}")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Network error: {e}")

def pretty_print_weather(data):
    name = data.get("name")
    sys = data.get("sys", {})
    country = sys.get("country", "")
    main = data.get("main", {})
    weather_list = data.get("weather", [])
    weather_desc = weather_list[0]["description"].title() if weather_list else "N/A"
    temp = main.get("temp")
    feels_like = main.get("feels_like")
    humidity = main.get("humidity")
    wind = data.get("wind", {}).get("speed")
    dt = data.get("dt")
    time_str = datetime.utcfromtimestamp(dt).strftime("%Y-%m-%d %H:%M UTC") if dt else ""

    print(f"\nWeather for: {name}, {country} — {time_str}")
    print(f"Condition: {weather_desc}")
    print(f"Temperature: {temp} °C (feels like {feels_like} °C)")
    print(f"Humidity: {humidity}%")
    print(f"Wind speed: {wind} m/s\n")

def main():
    print("Simple Weather App (type city name, 'q' to quit)")
    while True:
        city = input("Enter city (e.g. Colombo, Sri Lanka): ").strip()
        if city.lower() in ("q", "quit", "exit"):
            print("Goodbye!")
            break
        if not city:
            print("Please enter a city name.")
            continue
        try:
            data = get_weather(city)
            pretty_print_weather(data)
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    main()
