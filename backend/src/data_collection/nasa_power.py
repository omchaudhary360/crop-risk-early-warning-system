import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict
import numpy as np
from ..config.settings import NASA_POWER_API
from ..utils.logger import logger

class NASAPowerCollector:
    """Collect historical weather data from NASA POWER"""
    
    def __init__(self):
        self.api_url = NASA_POWER_API
        self.parameters = ['T2M', 'RH2M', 'PRECTOTCORR', 'WS10M', 'PS']
    
    def get_historical_data(
        self, 
        latitude: float, 
        longitude: float, 
        start_date: str,
        end_date: str
    ) -> pd.DataFrame:
        """Fetch historical weather data from NASA POWER"""
        try:
            params = {
                'parameters': ','.join(self.parameters),
                'start': start_date.replace('-', ''),
                'end': end_date.replace('-', ''),
                'latitude': latitude,
                'longitude': longitude,
                'community': 'AG',
                'format': 'JSON'
            }
            
            url = f"{self.api_url}/daily"
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'properties' not in data or 'daily' not in data.get('properties', {}):
                logger.warning("Invalid NASA POWER response, using synthetic data")
                return self._generate_synthetic_historical_data()
            
            df = self._parse_nasa_response(data)
            logger.info(f"✅ Retrieved {len(df)} days of NASA POWER data")
            return df
            
        except requests.exceptions.Timeout:
            logger.warning("NASA POWER API timeout, using synthetic data")
            return self._generate_synthetic_historical_data()
        except requests.exceptions.RequestException as e:
            logger.warning(f"NASA POWER error ({e}), using synthetic data")
            return self._generate_synthetic_historical_data()
        except Exception as e:
            logger.warning(f"Unexpected error: {e}, using synthetic data")
            return self._generate_synthetic_historical_data()
    
    def _parse_nasa_response(self, data: Dict) -> pd.DataFrame:
        """Parse NASA POWER JSON response"""
        properties = data.get('properties', {}).get('daily', {})
        
        dates = []
        temps = []
        humidity = []
        precip = []
        wind = []
        
        T2M = properties.get('T2M', {})
        RH2M = properties.get('RH2M', {})
        PRECIP = properties.get('PRECTOTCORR', {})
        WS = properties.get('WS10M', {})
        
        for date_str in sorted(T2M.keys()):
            try:
                year = int(date_str[:4])
                month = int(date_str[4:6])
                day = int(date_str[6:8])
                dates.append(datetime(year, month, day))
                temps.append(float(T2M.get(date_str, 25)))
                humidity.append(float(RH2M.get(date_str, 60)))
                precip.append(float(PRECIP.get(date_str, 0)))
                wind.append(float(WS.get(date_str, 5)))
            except:
                continue
        
        df = pd.DataFrame({
            'date': dates,
            'temperature_2m': temps,
            'relative_humidity_2m': humidity,
            'precipitation': precip,
            'wind_speed_10m': wind
        })
        
        return df.sort_values('date').reset_index(drop=True)
    
    def _generate_synthetic_historical_data(self, days: int = 90) -> pd.DataFrame:
        """Generate synthetic historical data for testing"""
        logger.warning("Generating synthetic historical data")
        dates = [datetime.now() - timedelta(days=i) for i in range(days)]
        dates.reverse()
        
        np.random.seed(42)
        df = pd.DataFrame({
            'date': dates,
            'temperature_2m': np.random.normal(25, 5, days),
            'relative_humidity_2m': np.random.normal(65, 15, days),
            'precipitation': np.abs(np.random.normal(2, 2, days)),
            'wind_speed_10m': np.random.normal(8, 2, days)
        })
        
        return df

nasa_collector = NASAPowerCollector()