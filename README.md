A RESTful Flask API that integrates with OpenWeatherMap to periodically fetch, store, and serve weather data with SQLite persistence. [attached_file:1]

## Features

- **Current Weather**: `GET /weather/current` - Latest weather snapshot
- **Historical Data**: `GET /weather/history?start_date=...&end_date=...` - Date-range filtered history
- **Manual Test**: `POST /weather/test` - Force fetch weather data
- **Health Check**: `GET /health` - Service status
- **Auto-Scheduler**: Hourly background weather fetching
- **SQLite Database**: Persistent storage with indexing

## Quick Start

### 1. Setup Environment
mkdir weather-api-logger && cd weather-api-logger

text

### 2. Get Free OpenWeatherMap API Key (2 minutes) [attached_file:1]
- Visit: https://openweathermap.org/api
- Click "Sign Up" → Free account
- Copy API key from "API keys" section

### 3. Install & Run
Create virtual environment
python -m venv venv
source venv/bin/activate # Linux/Mac

or: venv\Scripts\activate # Windows
Install dependencies
pip install -r requirements.txt

Start server
python app.py

text

**Expected output:**
✓ Database initialized successfully
✓ Scheduler started - will run every hour

Running on all addresses (0.0.0.0)

Running on http://127.0.0.1:5000

text

## API Endpoints

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|------------|
| `/weather/current` | GET | Latest weather data | None |
| `/weather/history` | GET | Historical data | `start_date`, `end_date` (ISO format) |
| `/weather/test` | POST | Manual weather fetch | None |
| `/health` | GET | Service health | None |

### Example Requests

Current weather
curl http://localhost:5000/weather/current

History (last 24 hours)
curl "http://localhost:5000/weather/history?start_date=2025-12-16"

Test fetch
curl -X POST http://localhost:5000/weather/test

text

## Configuration

Copy and edit `.env`:
cp .env.example .env
nano .env

text

**Required variables:**
WEATHER_API_KEY=your_actual_api_key_here
LOCATION=London # Change city as needed
DATABASE_PATH=weather_data.db
SERVER_PORT=5000

text

## Database Schema

CREATE TABLE weather (
id INTEGER PRIMARY KEY AUTOINCREMENT,
location TEXT NOT NULL,
temperature REAL NOT NULL,
humidity INTEGER NOT NULL,
description TEXT NOT NULL,
timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

text

## Project Structure
weather-api-logger/
├── app.py # Flask application
├── database.py # SQLite database operations
├── weather_service.py # OpenWeatherMap API client
├── scheduler.py # Background job scheduler
├── requirements.txt # Python dependencies
├── .env.example # Environment template
├── .env # Your credentials (gitignore)
└── README.md # This file

text

## Troubleshooting

- **API Key Error**: Verify key in `.env` and restart app
- **No Data**: Use `POST /weather/test` or wait for scheduler
- **Port Conflict**: Change `SERVER_PORT` in `.env`
- **Free Tier Limits**: 1,000 calls/day allowed [attached_file:1]

## Production Deployment

- Use Gunicorn/Waitress instead of Flask dev server
- Set `FLASK_ENV=production`
- Use proper SQLite locking or PostgreSQL
- Add Redis for scheduler persistence
- Nginx reverse proxy + HTTPS

**All 8 project files created successfully!** # weather-api-logger
