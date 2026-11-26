import math
import requests
import re
import base64
import binascii
from queue import Queue, Full
from urllib.parse import urlencode
from flask import Flask, jsonify, request, Response, render_template
from weather import fetch_current_weather, resolve_location_coordinates
from urllib.parse import parse_qs


# This function instantiates the flask application
# and it defines the different HTTP endpoints 
# Currently is able to provide the health of the server and weather

# Creating the Flask application
app = Flask(__name__)

pending_requests = Queue(maxsize=10)

# Renders the main html page for the application
@app.get("/")
def index():
    return render_template('index.html')


# Defining the health-check GET endpoint
@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.get("/queue")
def queue_weather():
    # This first version accepts exactly one city parameter.
    if (
        set(request.args.keys()) != {"city"}
        or len(request.args.getlist("city")) != 1
    ):
        return jsonify({"error": "Provide one city parameter"}), 400

    city = request.args["city"].strip()

    if not 2 <= len(city) <= 100:
        return jsonify({"error": "City must contain 2–100 characters"}), 400

    message = "GET /weather?" + urlencode({"city": city})

    try:
        pending_requests.put_nowait(message)
    except Full:
        response = jsonify({"error": "Queue is full"})
        response.status_code = 503
    else:
        response = jsonify({
            "status": "queued_on_computer",
            "message": message
        })
        response.status_code = 202

    response.headers["Cache-Control"] = "no-store"
    return response

# Helper function used to obtain
# the weather for both GET and POST requests
def weather_response_from_params(params):
    # Retrive query parameters from URL
    latitude = params.get("lat")
    longitude = params.get("lon")
    city = params.get("city")
    zip_code = params.get("zip")

    # Determine which method we are using to obtain weather
    using_coordinates = latitude is not None or longitude is not None
    using_city = city is not None
    using_zip = zip_code is not None

    # Make sure we are only using one method
    method_count = sum((using_city,using_coordinates,using_zip))
    if method_count != 1:
        return jsonify({"error": "Provide exactly one location method: coordinates, city, or zip"}), 400

    if using_coordinates:
        # Check that both params were provided
        if latitude is None or longitude is None:
            return jsonify({"error": "Missing latitude or longitude"}), 400

        # Converting to floating-point
        try:
            latitude = float(latitude)
            longitude = float(longitude)

        except ValueError:
            return jsonify({"error": "Latitude and longitude must be numbers"}), 400

        # Validate the coordinate ranges
        if (not math.isfinite(latitude)
            or not math.isfinite(longitude)
            or not -90 <= latitude <= 90
            or not -180 <= longitude <= 180):
            return jsonify({"error": "Invalid coordinates"}), 400

    elif using_city:
        # We are obtaining weather via city
        city = city.strip()

        if not 2 <= len(city) <= 100:
            return jsonify({"error": "Invalid city name"}), 400
    else:
        # Using zip code
        if not re.fullmatch(r"[0-9]{5}", zip_code):
            return jsonify({"error": "Zip code must contain exactly 5 digits"}), 400

    
    try:
        # If using city or zip code we must obtain coordinates
        if using_city or using_zip:
            location = city if using_city else zip_code

            country_code = "US" if using_zip else None # Only use country code with zip code

            # Now we obtain coordinates
            coordinates = resolve_location_coordinates(
                location,
                country_code
            )

            if coordinates is None:
                return jsonify({"error": "City not found" if using_city else "Zip code not found"}), 404
            latitude, longitude = coordinates # Set lat, lon from obtained values

        # Retrieve weather information from Open-Meteo
        weather_data = fetch_current_weather(latitude, longitude)

    except requests.exceptions.Timeout:
        return jsonify({"error": "Weather provider timed out"}), 504

    except requests.exceptions.RequestException:
        return jsonify({"error": "Weather provider unavailable"}), 502

    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid weather provider response"}), 502

    return jsonify(weather_data)

# Defining the weather request endpoint
# Will contain one to two parameters
# lat=##.##
# lon=##.##
# Example: http://127.0.0.1:5000/weather?lat=40.00&lon=-80.21
@app.get("/weather")
def get_weather():
    return weather_response_from_params(request.args)

# Endpoint for testing messages forwarded by Soracom Beam
# Returns an ACK on success
@app.post("/uplink")
def uplink():

    # Retrieve the JSON body of the POST request
    data = request.get_json(silent=True)

    # Verify the payload field exists and is a string
    if not isinstance(data, dict) or not isinstance(data.get("payload"), str):
        return jsonify({"error": "Missing or invalid payload"}), 400

    # Decode the Base64-encoded payload
    try:
        payload_bytes = base64.b64decode(
            data["payload"],
            validate=True
        )

        message = payload_bytes.decode("utf-8")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return jsonify({
            "error": "Invalid encoded payload"
        }), 400

    # Display the decoded message for local testing
    print(f"Received uplink message: {message}")

    # Send a simple ACK
    return Response("ACK", mimetype="text/plain")

# Process weather requests forwarded by Soracom Beam
@app.post("/weather")
def beam_weather():

    # Retrieve the JSON request sent by Beam
    data = request.get_json(silent=True)

    # Verify the payload field exists and is a string
    if not isinstance(data, dict) or not isinstance(data.get("payload"), str):
        return jsonify({"error": "Missing or invalid payload"}), 400

    # Decode the Base64-encoded payload
    try:
        payload_bytes = base64.b64decode(
            data["payload"],
            validate=True
        )

        message = payload_bytes.decode("utf-8")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return jsonify({
            "error": "Invalid encoded payload"
        }), 400

    # Expected application message:
    # Get /weather?...
    prefix = "GET /weather?"

    if not message.startswith(prefix):
        return jsonify({
            "error": "Unsupported weather request format"
        }), 400

    # Extract params after GET /weather?
    query_string = message[len(prefix):]

    # Convert query string into parameters
    try:
        parsed_params = parse_qs(
            query_string,
            keep_blank_values=True,
            strict_parsing=True,
            max_num_fields=4
        )
    except ValueError:
        return jsonify({
            "error": "Invalid weather query parameters"
        }), 400

    # Reject empty or repeated parameters
    if not parsed_params or any(len(values) !=1 for values in parsed_params.values()):
        return jsonify({"error": "Invalid or repeated query parameters"}), 400

    # Convert parameter list to a single value
    params = {
        name: values[0]
        for name, values in parsed_params.items()
    }

    # Call weather processing function
    return weather_response_from_params(params)