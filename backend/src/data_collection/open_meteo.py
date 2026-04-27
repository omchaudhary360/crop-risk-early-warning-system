import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict
import numpy as np
from ..config.settings import OPEN_METEO_API
from ..utils.logger import logger

class OpenMeteoForecaster:
    """Fetch weather forecasts from Open-Meteo API"""
    
    def __init__(self):
        self.api_url = OPEN_METEO_API
    
    def get_forecast(
        self, 
        latitude: float, 
        longitude: float,
        days: int = 7
    ) -> pd.DataFrame:
        """Fetch weather forecast for next N days"""
        try:
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'hourly': 'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m',
                'timezone': 'auto',
                'forecast_days': min(days, 16)
            }
            
            url = f"{self.api_url}/forecast"
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'hourly' not in data or not data.get('hourly', {}).get('time'):
                logger.warning("Invalid Open-Meteo response, using synthetic forecast")
                return self._generate_synthetic_forecast(days)
            
            df = self._parse_forecast_response(data)
            logger.info(f"✅ Retrieved {len(df)} forecast data points")
            return df
            
        except requests.exceptions.Timeout:
            logger.warning("Open-Meteo API timeout, using synthetic forecast")
            return self._generate_synthetic_forecast(days)
        except requests.exceptions.RequestException as e:
            logger.warning(f"Open-Meteo error ({e}), using synthetic forecast")
            return self._generate_synthetic_forecast(days)
        except Exception as e:
            logger.warning(f"Unexpected error: {e}, using synthetic forecast")
            return self._generate_synthetic_forecast(days)
    
    def _parse_forecast_response(self, data: Dict) -> pd.DataFrame:
        """Parse Open-Meteo forecast response and aggregate to daily"""
        hourly = data.get('hourly', {})
        
        if not hourly or not hourly.get('time'):
            return self._generate_synthetic_forecast()
        
        times = pd.to_datetime(hourly['time'])
        temps = hourly.get('temperature_2m', [])
        humidity = hourly.get('relative_humidity_2m', [])
        precip = hourly.get('precipitation', [])
        wind = hourly.get('wind_speed_10m', [])
        
        df = pd.DataFrame({
            'datetime': times,
            'temperature_2m': temps,
            'relative_humidity_2m': humidity,
            'precipitation': precip,
            'wind_speed_10m': wind
        })
        
        df['date'] = df['datetime'].dt.date
        daily = df.groupby('date').agg({
            'temperature_2m': 'mean',
            'relative_humidity_2m': 'mean',
            'precipitation': 'sum',
            'wind_speed_10m': 'mean'
        }).reset_index()
        
        daily['date'] = pd.to_datetime(daily['date'])
        return daily.sort_values('date').reset_index(drop=True)
    
    def _generate_synthetic_forecast(self, days: int = 7) -> pd.DataFrame:
        """Generate synthetic forecast for testing"""
        logger.warning("Generating synthetic forecast data")
        dates = [datetime.now() + timedelta(days=i) for i in range(days)]
        
        np.random.seed(42)
        df = pd.DataFrame({
            'date': dates,
            'temperature_2m': np.random.normal(25, 3, days),
            'relative_humidity_2m': np.random.normal(65, 10, days),
            'precipitation': np.abs(np.random.normal(5, 3, days)),
            'wind_speed_10m': np.random.normal(8, 2, days)
        })
        
        return df

open_meteo_forecaster = OpenMeteoForecaster()