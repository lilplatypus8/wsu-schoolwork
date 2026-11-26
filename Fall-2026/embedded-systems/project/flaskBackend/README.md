# Satellite Project - Flask Backend

### Overview

This directory contains the Flask backend server for our project.

The backend receives weather requests, retrieves weather information
from Open-Meteo, and returns a JSON response containing the current
temperature and weather condition code.

Weather requests can specify a location using:

- Latitude and longitude
- City name (optionally including state)
- Five-digit US Zip code

The backend supports direct HTTP GET requests and HTTP POST requests
formatted for Soracom Beam's UDP-to-HTTP forwarding service.

For complete endpoint details, request formats, error responses, and
weather-code descriptions, see API_SPECIFICATION.md.

## Project Files

- app.py - Flask application, request validation, and API routes
- weather.py - Open-Meteo weather retrieval and location geocoding
- requirements.txt - Python package dependencies
- API_SPECIFICATION.md - Complete API documentation
- .gitignore - Files and directories excluded from Git
- templates/index.html - Main webpage for the GUI

## Requirements

- Python 3.11 (developed and tested with Python 3.11.15)
- Internet connection for Open-Meteo API requests
- Python packages listed in requirements.txt
- ngrok (optional, for public HTTPS testing)

The Flask application is designed to run on Windows or Linux.

## Installation - Windows

Open PowerShell in the backend directory.

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run the following command
in the current PowerShell session, then retry activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Install the required packages:

```powershell
python -m pip install -r requirements.txt
```

## Installation - Linux (Ubuntu)

Open a terminal in the backend directory.

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

If Python virtual environment support is unavailable, install the
appropriate python3-venv package for your distribution.

## Running the Flask Server

With the virtual environment activated, execute:

```bash
python -m flask --app app run --port 5001
```

The server should be accessible locally at:

http://127.0.0.1:5001

Verify the server is running by visiting:

http://127.0.0.1:5001/health

Expected response:

```json
{ "status": "ok" }
```

Keep this terminal open while using the backend.

Press Ctrl+C to stop the server.

## API Endpoints

| Method | Endpoint | Purpose                                             |
| ------ | -------- | --------------------------------------------------- |
| GET    | /health  | Verify the backend is running                       |
| GET    | /weather | Retrieve weather using coordinates, city, or ZIP    |
| POST   | /weather | Process Soracom-compatible encoded weather requests |
| POST   | /uplink  | Diagnostic message test, returning ACK              |

Example GET requests:

```text
GET /weather?lat=-20.40&lon=120.31
GET /weather?city=Dayton
GET /weather?city=Dayton%2C%20Ohio
GET /weather?zip=45401
```

Successful weather responses contain:

```json
{ "temperature_f": 54, "weather_code": 0 }
```

The values depend on current conditions.

For POST /weather, the HTTP request body contains a JSON object
with a Base64-encoded UTF-8 device message:

```json
{ "payload": "R0VUIC93ZWF0aGVyP2NpdHk9RGF5dG9u" }
```

The decoded device message in this example is:

```text
GET /weather?city=Dayton
```

POST /uplink accepts a Base64-encoded UTF-8 message and returns
the plain-text response ACK when decoding succeeds.

## Public HTTPS Testing with ngrok

ngrok was used to test the local Flask server by accessing it via a public HTTPS address

### One-Time ngrok Setup (Windows)

Install ngrok:

```powershell
winget install ngrok -s msstore
```

Create an account at https://ngrok.com/ if needed.

Add your personal authtoken:

```powershell
ngrok config add-authtoken "<YOUR_AUTHTOKEN>"
```

### Starting Flask and ngrok

Terminal 1 - Start Flask from the backend directory:

```powershell
python -m flask --app app run --port 5001
```

Terminal 2 - Start ngrok:

```powershell
ngrok http 5001
```

ngrok will display a forwarding address similar to:

https://YOUR-ASSIGNED-DOMAIN.ngrok-free.dev

Use the HTTPS address displayed by ngrok.

Both Flask and ngrok must remain running for the public URL to work.

### Testing the Public Endpoint (PowerShell)

In a third terminal, configure the public URL and request header:

```powershell
$base = "https://YOUR-ASSIGNED-DOMAIN.ngrok-free.dev"

$headers = @{
    "ngrok-skip-browser-warning" = "true"
}
```

Public health check:

```powershell
Invoke-RestMethod -Uri "$base/health" -Headers $headers |
    ConvertTo-Json -Compress
```

Public GET weather test:

```powershell
Invoke-RestMethod -Uri "$base/weather?city=Dayton" -Headers $headers |
    ConvertTo-Json -Compress
```

Public POST weather test:

```powershell
$message = "GET /weather?city=Dayton"

$encoded = [Convert]::ToBase64String(
    [Text.Encoding]::UTF8.GetBytes($message)
)

$body = @{ payload = $encoded } | ConvertTo-Json -Compress

$response = Invoke-RestMethod `
    -Uri "$base/weather" `
    -Method POST `
    -ContentType "application/json" `
    -Headers $headers `
    -Body $body

$response | ConvertTo-Json -Compress
```

Public POST diagnostic test:

```powershell
Invoke-RestMethod `
    -Uri "$base/uplink" `
    -Method POST `
    -ContentType "application/json" `
    -Headers $headers `
    -Body '{"payload":"SEVMTE8="}'
```

Expected diagnostic response:

```text
ACK
```

### Free-Tier Browser Warning

ngrok's free tier may display an ERR_NGROK_6024 warning page.

The PowerShell examples include the ngrok-skip-browser-warning
header to bypass this warning during API testing.

Soracom Beam forwarding must be tested separately to confirm
that the warning does not interfere with the actual integration.

## Implementation

For actual weather requests, the planned forwarding destination is:

POST https://YOUR-ASSIGNED-DOMAIN.ngrok-free.dev/weather

For diagnostic testing, the alternative destination is:

POST https://YOUR-ASSIGNED-DOMAIN.ngrok-free.dev/uplink

Flask returns its normal HTTP response. Soracom Beam can forward
the response body back to the device over UDP.

Beam may prepend the HTTP status code to the UDP response,
depending on its configuration.

Actual modem-to-Soracom-to-Flask round-trip testing is pending.

## External Services

Open-Meteo:
https://open-meteo.com/

Open-Meteo Geocoding:
https://open-meteo.com/en/docs/geocoding-api

ngrok:
https://ngrok.com/docs/
