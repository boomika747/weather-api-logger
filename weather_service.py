import requests
import logging
import os

logger = logging.getLogger(__name__)

OPENWEATHERMAP_URL = "https://api.openweathermap.org/data/2.5/weather"

def fetch_weather_data(location):
    """
    Fetch weather data from OpenWeatherMap API
    Returns: dict with temperature, humidity, description
    """
    api_key = os.getenv('WEATHER_API_KEY')
    
    if not api_key:
        logger.error("WEATHER_API_KEY not configured")
        raise ValueError("WEATHER_API_KEY not found in environment variables")
    
    params = {
        'q': location,
        'appid': api_key,
        'units': 'metric'
    }
    
    try:
        logger.info(f"Fetching weather data for {location}...")
        response = requests.get(OPENWEATHERMAP_URL, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        weather_info = {
            'location': data['name'],
            'temperature': data['main']['temp'],
            'humidity': data['main']['humidity'],
            'description': data['weather'][0]['main']
        }
        
        logger.info(f"✓ Successfully fetched weather data: {weather_info}")
        return weather_info
        
    except requests.exceptions.Timeout:
        logger.error(f"Timeout while fetching weather data for {location}")
        raise
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error occurred: {e}")
        raise
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching weather data: {e}")
        raise
    except KeyError as e:
        logger.error(f"Unexpected API response format: {e}")
        raise
