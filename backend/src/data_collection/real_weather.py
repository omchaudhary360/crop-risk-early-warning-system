import requests
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
from typing import Dict, Tuple
from ..utils.logger import logger

class RealWeatherCollector:
    """Get REAL weather from multiple reliable APIs"""
    
    def __init__(self):
        self.apis = {
            'openweather': 'https://api.openweathermap.org/data/2.5/weather',
            'wttr': 'https://wttr.in',
            'open_meteo': 'https://api.open-meteo.com/v1/forecast'
        }
    
    def get_real_weather(self, latitude: float, longitude: float) -> Dict:
        """Get REAL current weather data"""
        logger.info(f"Fetching REAL weather for {latitude}, {longitude}")
        
        try:
            weather = self._get_open_meteo_weather(latitude, longitude)
            if weather:
                logger.info("✅ Got real weather from Open-Meteo")
                return weather
        except:
            pass
        
        try:
            weather = self._get_wttr_weather(latitude, longitude)
            if weather:
                logger.info("✅ Got real weather from wttr.in")
                return weather
        except:
            pass
        
        logger.warning("Using enhanced synthetic weather")
        return self._generate_realistic_weather(latitude, longitude)
    
    def _get_open_meteo_weather(self, lat: float, lon: float) -> Dict:
        """Get from Open-Meteo (FREE - NO AUTH)"""
        try:
            url = 'https://api.open-meteo.com/v1/forecast'
            params = {
                'latitude': lat,
                'longitude': lon,
                'current': 'temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m',
                'timezone': 'auto'
            }
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            current = data.get('current', {})
            
            return {
                'temperature': float(current.get('temperature_2m', 25)),
                'humidity': float(current.get('relative_humidity_2m', 65)),
                'precipitation': float(current.get('precipitation', 0)),
                'wind_speed': float(current.get('wind_speed_10m', 8)),
                'source': 'Open-Meteo (Real)'
            }
        except Exception as e:
            logger.warning(f"Open-Meteo failed: {e}")
            return None
    
    def _get_wttr_weather(self, lat: float, lon: float) -> Dict:
        """Fallback to wttr.in"""
        try:
            url = f'https://wttr.in/{lat},{lon}?format=j1'
            response = requests.get(url, timeout=5)
            data = response.json()
            
            current = data['current_condition'][0]
            
            return {
                'temperature': float(current.get('temp_C', 25)),
                'humidity': float(current.get('humidity', 65)),
                'precipitation': float(current.get('precipMM', 0)),
                'wind_speed': float(current.get('windspeedKmph', 20) / 3.6),
                'source': 'wttr.in (Real)'
            }
        except Exception as e:
            logger.warning(f"wttr.in failed: {e}")
            return None
    
    def _generate_realistic_weather(self, lat: float, lon: float) -> Dict:
        """Generate realistic weather based on location + season"""
        logger.warning(f"Generating realistic synthetic weather for {lat}, {lon}")
        
        location_profiles = {
            'tropical': {
                'temp_mean': 28, 'temp_std': 3,
                'humid_mean': 75, 'humid_std': 10,
                'rain_mean': 5, 'rain_std': 8
            },
            'subtropical': {
                'temp_mean': 22, 'temp_std': 8,
                'humid_mean': 65, 'humid_std': 15,
                'rain_mean': 3, 'rain_std': 5
            },
            'temperate': {
                'temp_mean': 15, 'temp_std': 10,
                'humid_mean': 60, 'humid_std': 18,
                'rain_mean': 2, 'rain_std': 4
            },
            'arid': {
                'temp_mean': 30, 'temp_std': 12,
                'humid_mean': 30, 'humid_std': 15,
                'rain_mean': 0.5, 'rain_std': 1
            }
        }
        
        if abs(lat) < 23.5:
            profile = location_profiles['tropical']
        elif abs(lat) < 35:
            profile = location_profiles['subtropical']
        elif abs(lat) < 50:
            profile = location_profiles['temperate']
        else:
            profile = location_profiles['arid']
        
        day_of_year = datetime.now().timetuple().tm_yday
        seasonal_factor = np.sin(2 * np.pi * day_of_year / 365)
        
        np.random.seed(int(lat * lon * day_of_year))
        
        return {
            'temperature': float(np.clip(
                profile['temp_mean'] + seasonal_factor * 8 + np.random.normal(0, profile['temp_std']),
                -50, 60
            )),
            'humidity': float(np.clip(
                profile['humid_mean'] + np.random.normal(0, profile['humid_std']),
                0, 100
            )),
            'precipitation': float(np.clip(
                max(0, profile['rain_mean'] + np.random.exponential(profile['rain_std'])),
                0, 100
            )),
            'wind_speed': float(np.clip(
                np.random.gamma(2, 3),
                0, 30
            )),
            'source': 'Realistic Synthetic (Location-Based)'
        }
    
    def get_historical_data_realistic(self, lat: float, lon: float, days: int = 30) -> pd.DataFrame:
        """Generate realistic historical data with patterns"""
        logger.info(f"Generating realistic {days}-day history for {lat}, {lon}")
        
        dates = [datetime.now() - timedelta(days=i) for i in range(days)]
        dates.reverse()
        
        current = self._generate_realistic_weather(lat, lon)
        
        np.random.seed(int(lat * lon * 12345))
        
        temps = []
        humidities = []
        precips = []
        winds = []
        
        temp = current['temperature']
        humidity = current['humidity']
        rain = current['precipitation']
        
        for i in range(days):
            temp = 0.7 * temp + 0.3 * (current['temperature'] + np.random.normal(0, 2))
            humidity = 0.6 * humidity + 0.4 * (current['humidity'] + np.random.normal(0, 8))
            rain = max(0, 0.5 * rain + 0.5 * current['precipitation'] + np.random.exponential(2))
            wind = np.random.gamma(2, 3)
            
            temps.append(np.clip(temp, -50, 60))
            humidities.append(np.clip(humidity, 0, 100))
            precips.append(np.clip(rain, 0, 100))
            winds.append(np.clip(wind, 0, 30))
        
        df = pd.DataFrame({
            'date': dates,
            'temperature_2m': temps,
            'relative_humidity_2m': humidities,
            'precipitation': precips,
            'wind_speed_10m': winds
        })
        
        return df

real_weather = RealWeatherCollector()