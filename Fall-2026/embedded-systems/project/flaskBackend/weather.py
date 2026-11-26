import requests
import math

# Open-Meteo weather API endpoint and geocoding 
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

def fetch_current_weather(latitude, longitude):

    # Define the params for weather API request
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,weather_code",
        "temperature_unit": "fahrenheit"
    }

    # Send GET request to Open-Meteo
    response = requests.get(
        OPEN_METEO_URL,
        params=params,
        timeout=10
    )

    # Check whether HTPP request succeeded or not
    response.raise_for_status()

    # Convert JSON response into Python data
    data = response.json()

    # Extract current weather information
    current = data["current"]

    temperature = current["temperature_2m"]
    weather_code = current["weather_code"]

    # Make sure the required information exists
    if temperature is None or weather_code is None:
        raise ValueError("Missing weather data")

    # Return temp and weather code
    return {
        "temperature_f": round(float(temperature)),
        "weather_code": int(weather_code)
    }

# This function obtains the coordinates for a given
# City or Zip code if the user does not know their
# exact coordinates
def resolve_location_coordinates(location, country_code=None):
    # Prepare geocoding API params
    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    # Restrict results to a country when requested
    if country_code is not None:
        params["countryCode"] = country_code

    # Request coordinates from Open-Meteo
    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout = 10
    )

    response.raise_for_status()

    # Convert JSON to Python data
    data = response.json()

    # Verify response has expected structure
    if not isinstance(data, dict):
        raise ValueError("Invalid geocoding response")

    # Extract the list of matching locations
    results = data.get("results", [])

    if not isinstance(results, list):
        raise ValueError("Invalid geocoding results")

    # No matching location was found
    if not results:
        return None
    
    # Extract coordinates from first match
    location_data = results[0]

    latitude = float(location_data["latitude"])
    longitude = float(location_data["longitude"])

    # Check both coordinates are valid
    if (not math.isfinite(latitude)  
        or not math.isfinite(longitude)
        or not -90<=latitude<=90
        or not -180<=longitude<=180):
        raise ValueError("Invalid geocoding coordinates")

    return latitude, longitude