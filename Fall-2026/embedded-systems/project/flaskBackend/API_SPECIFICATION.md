# Flask Backend API Specification

## API Version
1.0 (Initial Development)


## GET /health

Purpose:
Verify that the Flask backend is running.

Method: GET

Parameters: None

Successful Response (HTTP 200):
{
    "status": "ok"
}

## GET /weather

Purpose:
Retrieve current weather information for a location.

Method: GET

Query Parameters:
- lat: Latitude [-90, 90]; Type: Number
- lon: Longitude [-180, 180]; Type: Number
- city: City name, optionally followed by state or country; Type: String 
- zip: Five-digit US Zip code; Type: String
Note: Coordinates must be expressed in decimal degrees.
Note: Exactly one location method must be provided: lat and lon together, city, or zip.     Requests containing multiple location methods are rejected
Note: When multiple locations match a city name, current implementation uses the first result. Providing a state is recommended to reduce ambiguity.


Example Request:
GET /weather?lat=-20.40&lon=120.31
GET /weather?city=Dayton
GET /weather?city=Dayton%2C%20Ohio
GET /weather?zip=45401


Successful Response (HTTP 200):
{
    "temperature_f": 70,
    "weather_code": 2
}

Response Fields:
- temperature_f: Integer temperature in Fahrenheit
- weather_code: Integer Open-Meteo weather condition code.

Weather Code Descriptions:
- Clear and Cloudy
0: Clear sky
1: Mainly clear
2: Partly cloudy
3: Overcast

- Fog
45: Fog
48: Depositing rime fog

- Drizzle
51: Light drizzle
53: Moderate drizzle
55: Dense drizzle

56: Light, freezing drizzle
57: Dense, freezing drizzle

- Rain
61: Slight rain
63: Moderate rain
65: Heavy rain

66: Light, freezing rain
67: Heavy, freezing rain

- Snow
71: Slight snow
73: Moderate snow
75: Heavy snow

77: Snow grains

- Rain & Snow Showers
80: Slight rain showers
81: Moderate rain showers
82: Violent rain showers

85: Slight snow showers
86: Heavy snow showers

- Thunderstorms
95: Slight or moderate thunderstorm
96: Thunderstorm with slight hail
97: Heavy thunderstorm
99: Thunderstorm with heavy hail

## POST /weather
Purpose:
Receive and process weather requests forwarded by Soracom Beam
through its UDP-to-HTTP forwarding service

Method: POST

Content-Type: application/json

Request Body:
{
    "payload": "Base64-encoded weather request"
}

Request Fields:
- payload: String containing the Base64-encoded UTF-8 representation of the original device message

Expected Decoded Message Format:
GET /weather?<query_parameters>

Supported Decoded Requests
GET /weather?lat=-20.40&lon=120.31
GET /weather?city=Dayton
GET /weather?city=Dayton%2C%20Ohio
GET /weather?zip=45401

Note: The decoded GET text is an application-level message carried inside the UDP payload. It is not a separate HTTP GET request sent by Soracom.

Successful Response (HTTP 200):
{
    "temperature_f": 70,
    "weather_code": 2
}

Response Fields:
- temperature_f: Integer temperature in Fahrenheit
- weather_code: Integer Open-Meteo weather condition code.

Note: The POST endpoint returns the same weather json structure as GET /weather.

Note: The HTTP response body contains json. When Soracom Beam forwards the response to the device over UDP, it may prepend the HTTP status code depending on the beam configuration.

## POST /uplink

Purpose:
Diagnostic endpoint for testing messages forwarded through Soracom Beam.

Method: POST

Content-Type: application/json

Request Body:
{
    "payload": "SEVMTE8="
}

Request Fields:
- payload: Base64-encoded UTF-8 message

Example:
The Base64 string "SEVMTE8=" decodes to "HELLO"

Successful Response (HTTP 200):

ACK

Response Content-Type: Text/plain

Note: This endpoint is intended only for easy diagnostic testing

Note: The response body contains the plain-text string "ACK" and not a json object.

## Error Responses
HTTP 400:

GET /weather:
- Missing, conflicting, or invalid location parameters.
Includes invalid coordinates, city names, and zip codes.

POST /weather:
- Missing or invalid json payload
- Invalid Base64 encoding
- Invalid UTF-8 encoding
- Unsupported decoded request format
- Invalid or repeated query parameters
- Invalid location parameters

POST /uplink:
- Missing or invalid JSON payload
- Invalid Base64 encoding
- Invalid UTF-8 encoding

HTTP 404:
City or Zip code could not be found.

HTTP 502:
External weather API failure or geocoding API failure, or invalid response from either service

HTTP 504:
External weather API or geocoding API timeout

Error Response Format:
{
    "error": "Description of error"
}

## Notes

- Temperature is rounded to the nearest integer
- Weather codes correspond to Open-Meteo/WMO codes
- Responses currently use JSON
- Compact binary encoding may be added for device communication
- Network forwarding and modem communication are handled separately