import requests
import json
import os


# -----------------------------
# Custom Exception Class
# -----------------------------
class WeatherAPIError(Exception):
    """Custom exception for API-related errors."""
    pass


# -----------------------------
# Weather Data Class (OOP)
# -----------------------------
class Weather:
    def __init__(self, city, country, temp, feels_like, humidity, condition, description, wind_speed):
        self.city = city
        self.country = country
        self.temp = temp
        self.feels_like = feels_like
        self.humidity = humidity
        self.condition = condition
        self.description = description
        self.wind_speed = wind_speed

    def display_report(self):
        """Prints the formatted weather report."""
        print("================================")
        print("        Weather Report")
        print("================================")
        print(f"Location     : {self.city}, {self.country}")
        print(f"Temperature  : {self.temp} °C (feels like {self.feels_like} °C)")
        print(f"Condition    : {self.condition} – {self.description}")
        print(f"Humidity     : {self.humidity}%")
        print(f"Wind Speed   : {self.wind_speed} m/s")
        print("================================")

    def to_dict(self):
        """Returns weather data as dictionary (for saving to JSON file)."""
        return {
            "city": self.city,
            "country": self.country,
            "temperature": self.temp,
            "feels_like": self.feels_like,
            "humidity": self.humidity,
            "condition": self.condition,
            "description": self.description,
            "wind_speed": self.wind_speed,
        }


# -----------------------------
# Fetch Weather From API
# -----------------------------
def get_weather_data(city_name):
    """
    Fetch weather data from OpenWeatherMap API.
    Raises WeatherAPIError on invalid responses.
    """
    API_KEY = "57c227ddfdb0b5ca1cc4e16260b37c3d" 
    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    try:
        response = requests.get(BASE_URL, params={
            "q": city_name,
            "appid": API_KEY,
            "units": "metric"
        })

        if response.status_code != 200:
            raise WeatherAPIError(f"API Error: {response.text}")

        data = response.json()

        # Parse JSON
        return Weather(
            city=data["name"],
            country=data["sys"]["country"],
            temp=data["main"]["temp"],
            feels_like=data["main"]["feels_like"],
            humidity=data["main"]["humidity"],
            condition=data["weather"][0]["main"],
            description=data["weather"][0]["description"],
            wind_speed=data["wind"]["speed"]
        )

    except requests.exceptions.RequestException:
        raise WeatherAPIError("Network error. Unable to connect to API.")
    except KeyError:
        raise WeatherAPIError("Unexpected API format.")
    except Exception as e:
        raise WeatherAPIError(str(e))


# -----------------------------
# File Handling (JSON History)
# -----------------------------
HISTORY_FILE = "weather_history.json"


def save_to_history(weather_obj):
    """Save weather data into a JSON file."""
    data = weather_obj.to_dict()

    # Load old history if file exists
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            history = json.load(f)

    # Append new record
    history.append(data)

    # Write back to file
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

    print("✔ Weather saved to history file.")


def show_history():
    """Display previous saved weather reports."""
    if not os.path.exists(HISTORY_FILE):
        print("No history found.")
        return

    with open(HISTORY_FILE, "r") as f:
        history = json.load(f)

    print("\n===== Weather History =====")
    for entry in history:
        print(f"{entry['city']}, {entry['country']} — {entry['temperature']}°C, {entry['condition']}")
    print("============================\n")


# -----------------------------
# Main Program Loop
# -----------------------------
def main():
    while True:
        print("\n====== Weather App Menu ======")
        print("1. Get Weather")
        print("2. View History")
        print("3. Exit")
        print("==============================")

        choice = input("Enter choice: ")

        if choice == "1":
            city_name = input("Enter city name: ")

            try:
                weather = get_weather_data(city_name)
                weather.display_report()
                save_to_history(weather)
            except WeatherAPIError as e:
                print("ERROR:", e)

        elif choice == "2":
            show_history()

        elif choice == "3":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()