from flask import Flask, jsonify, request
from dotenv import load_dotenv
import logging
from datetime import datetime
import os

from database import init_db, get_current_weather, get_weather_history, save_weather
from scheduler import start_scheduler, stop_scheduler
from weather_service import fetch_weather_data

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

def initialize_app():
    init_db()
    start_scheduler()
    logger.info("✓ Application initialized successfully")

@app.route('/weather/current', methods=['GET'])
def get_current():
    """GET /weather/current - Returns the most recently logged weather data"""
    try:
        current_weather = get_current_weather()
        
        if current_weather is None:
            return jsonify({
                'error': 'No weather data available',
                'message': 'No weather snapshots have been recorded yet. Please wait for the scheduler to run.'
            }), 404
        
        return jsonify({
            'success': True,
            'data': current_weather
        }), 200
        
    except Exception as e:
        logger.error(f"Error in /weather/current: {e}")
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@app.route('/weather/history', methods=['GET'])
def get_history():
    """GET /weather/history - Returns historical weather data with optional date filtering"""
    try:
        start_date = request.args.get('start_date', None)
        end_date = request.args.get('end_date', None)
        
        if start_date:
            try:
                datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    'error': 'Invalid start_date format',
                    'message': 'Use ISO format: YYYY-MM-DD or YYYY-MM-DD HH:MM:SS'
                }), 400
        
        if end_date:
            try:
                datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    'error': 'Invalid end_date format',
                    'message': 'Use ISO format: YYYY-MM-DD or YYYY-MM-DD HH:MM:SS'
                }), 400
        
        history = get_weather_history(start_date, end_date)
        
        return jsonify({
            'success': True,
            'count': len(history),
            'data': history
        }), 200
        
    except Exception as e:
        logger.error(f"Error in /weather/history: {e}")
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@app.route('/weather/test', methods=['POST'])
def test_weather_fetch():
    """POST /weather/test - Manually trigger a weather fetch (for testing)"""
    try:
        location = os.getenv('LOCATION', 'London')
        weather_data = fetch_weather_data(location)
        save_weather(
            location=weather_data['location'],
            temperature=weather_data['temperature'],
            humidity=weather_data['humidity'],
            description=weather_data['description']
        )
        
        return jsonify({
            'success': True,
            'message': 'Weather data fetched and stored successfully',
            'data': weather_data
        }), 200
        
    except Exception as e:
        logger.error(f"Error in /weather/test: {e}")
        return jsonify({
            'error': 'Failed to fetch weather data',
            'message': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Weather API service is running'
    }), 200

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested endpoint does not exist'
    }), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An unexpected error occurred'
    }), 500

if __name__ == '__main__':
    initialize_app()
    
    port = int(os.getenv('SERVER_PORT', 5000))
    app.run(
        host='0.0.0.0',
        port=port,
        debug=os.getenv('FLASK_DEBUG', 'True') == 'True'
    )
