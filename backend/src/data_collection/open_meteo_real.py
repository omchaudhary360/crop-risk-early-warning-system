import requests
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
from typing import Dict
from ..utils.logger import logger

class OpenMeteoRealWeather:
    """Get 100% REAL weather from Open-Meteo (FREE - NO AUTH)"""
    
    def __init__(self):
        self.base_url = 'https://api.open-meteo.com/v1'
        self.timezone_url = 'https://api.open-meteo.com/v1/forecast'
    
    def get_current_and_forecast(self, latitude: float, longitude: float, days: int = 7) -> Dict:
        """Get REAL current weather + forecast"""
        try:
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,is_day',
                'hourly': 'temperature_2m,precipitation_probability,precipitation,relative_humidity_2m,wind_speed_10m',
                'daily': 'weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max',
                'timezone': 'auto',
                'forecast_days': min(days, 16)
            }
            
            response = requests.get(
                f'{self.base_url}/forecast',
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"✅ Got REAL weather for {latitude}, {longitude}")
            
            return {
                'current': self._parse_current(data),
                'forecast': self._parse_daily_forecast(data),
                'hourly': self._parse_hourly(data),
                'timezone': data.get('timezone', 'UTC'),
                'source': 'Open-Meteo API (Real-Time)'
            }
            
        except Exception as e:
            logger.error(f"Error fetching real weather: {e}")
            return None
    
    def _parse_current(self, data: Dict) -> Dict:
        """Parse current weather"""
        current = data.get('current', {})
        
        return {
            'temperature': float(current.get('temperature_2m', 25)),
            'feels_like': float(current.get('apparent_temperature', 25)),
            'humidity': float(current.get('relative_humidity_2m', 65)),
            'precipitation': float(current.get('precipitation', 0)),
            'weather_code': int(current.get('weather_code', 0)),
            'weather_description': self._get_weather_description(current.get('weather_code', 0)),
            'wind_speed': float(current.get('wind_speed_10m', 8)),
            'is_day': bool(current.get('is_day', True)),
            'time': current.get('time', datetime.now().isoformat())
        }
    
    def _parse_daily_forecast(self, data: Dict) -> list:
        """Parse daily forecast"""
        daily = data.get('daily', {})
        times = pd.to_datetime(daily.get('time', []))
        temps_max = daily.get('temperature_2m_max', [])
        temps_min = daily.get('temperature_2m_min', [])
        precip = daily.get('precipitation_sum', [])
        precip_prob = daily.get('precipitation_probability_max', [])
        wind = daily.get('wind_speed_10m_max', [])
        weather_codes = daily.get('weather_code', [])
        
        forecast = []
        for i, date in enumerate(times):
            forecast.append({
                'date': date.strftime('%Y-%m-%d'),
                'temperature_max': float(temps_max[i]) if i < len(temps_max) else 25,
                'temperature_min': float(temps_min[i]) if i < len(temps_min) else 15,
                'temperature_avg': float((temps_max[i] + temps_min[i]) / 2) if i < len(temps_max) else 20,
                'precipitation': float(precip[i]) if i < len(precip) else 0,
                'precipitation_probability': float(precip_prob[i]) if i < len(precip_prob) else 0,
                'wind_speed': float(wind[i]) if i < len(wind) else 8,
                'weather_code': int(weather_codes[i]) if i < len(weather_codes) else 0,
                'weather': self._get_weather_description(weather_codes[i] if i < len(weather_codes) else 0)
            })
        
        return forecast
    
    def _parse_hourly(self, data: Dict) -> list:
        """Parse hourly data (next 24 hours)"""
        hourly = data.get('hourly', {})
        times = pd.to_datetime(hourly.get('time', []))[:24]
        temps = hourly.get('temperature_2m', [])[:24]
        humidity = hourly.get('relative_humidity_2m', [])[:24]
        precip = hourly.get('precipitation', [])[:24]
        precip_prob = hourly.get('precipitation_probability', [])[:24]
        wind = hourly.get('wind_speed_10m', [])[:24]
        
        hourly_data = []
        for i, time in enumerate(times):
            hourly_data.append({
                'time': time.strftime('%H:%M'),
                'temperature': float(temps[i]) if i < len(temps) else 25,
                'humidity': float(humidity[i]) if i < len(humidity) else 65,
                'precipitation': float(precip[i]) if i < len(precip) else 0,
                'precipitation_probability': float(precip_prob[i]) if i < len(precip_prob) else 0,
                'wind_speed': float(wind[i]) if i < len(wind) else 8
            })
        
        return hourly_data
    
    def _get_weather_description(self, code: int) -> str:
        """Convert WMO weather code to description"""
        codes = {
            0: '☀️ Clear',
            1: '🌤️ Mostly Clear',
            2: '⛅ Partly Cloudy',
            3: '☁️ Overcast',
            45: '🌫️ Foggy',
            48: '🌫️ Depositing Rime Fog',
            51: '🌧️ Light Drizzle',
            53: '🌧️ Moderate Drizzle',
            55: '🌧️ Heavy Drizzle',
            61: '🌧️ Slight Rain',
            63: '🌧️ Moderate Rain',
            65: '⛈️ Heavy Rain',
            71: '❄️ Slight Snow',
            73: '❄️ Moderate Snow',
            75: '❄️ Heavy Snow',
            77: '❄️ Snow Grains',
            80: '🌧️ Slight Rain Showers',
            81: '🌧️ Moderate Rain Showers',
            82: '⛈️ Violent Rain Showers',
            85: '❄️ Slight Snow Showers',
            86: '❄️ Heavy Snow Showers',
            95: '⛈️ Thunderstorm',
            96: '⛈️ Thunderstorm with Hail',
            99: '⛈️ Thunderstorm with Large Hail'
        }
        return codes.get(code, '🌐 Unknown')

open_meteo_real = OpenMeteoRealWeather()