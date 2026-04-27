import pandas as pd
import numpy as np
from typing import Dict
from ..utils.logger import logger

class DataCleaner:
    @staticmethod
    def clean_weather_data(df: pd.DataFrame) -> pd.DataFrame:
        """Clean weather data"""
        logger.info(f"Cleaning {len(df)} weather records")
        
        try:
            df = df.drop_duplicates(subset=['date'], keep='first')
            df = df.ffill().bfill()
            
            if 'temperature_2m' in df.columns:
                df['temperature_2m'] = df['temperature_2m'].clip(-50, 60)
            
            if 'relative_humidity_2m' in df.columns:
                df['relative_humidity_2m'] = df['relative_humidity_2m'].clip(0, 100)
            
            if 'precipitation' in df.columns:
                df['precipitation'] = df['precipitation'].clip(0, None)
            
            if 'wind_speed_10m' in df.columns:
                df['wind_speed_10m'] = df['wind_speed_10m'].clip(0, None)
            
            df = df.fillna(0)
            
            logger.info("✅ Weather data cleaning completed")
            return df
            
        except Exception as e:
            logger.error(f"Error cleaning weather data: {e}")
            return df
    
    @staticmethod
    def clean_soil_data(soil_data: dict) -> dict:
        """Clean soil parameter data"""
        try:
            cleaned = {}
            
            cleaned['nitrogen'] = float(np.clip(soil_data.get('nitrogen', 40), 0, 100))
            cleaned['phosphorus'] = float(np.clip(soil_data.get('phosphorus', 35), 0, 100))
            cleaned['potassium'] = float(np.clip(soil_data.get('potassium', 45), 0, 100))
            cleaned['ph'] = float(np.clip(soil_data.get('ph', 7), 4, 9))
            cleaned['soil_moisture'] = float(np.clip(soil_data.get('soil_moisture', 40), 0, 100))
            
            logger.info("✅ Soil data cleaning completed")
            return cleaned
            
        except Exception as e:
            logger.error(f"Error cleaning soil data: {e}")
            return {
                'nitrogen': 40,
                'phosphorus': 35,
                'potassium': 45,
                'ph': 7.0,
                'soil_moisture': 40
            }

data_cleaner = DataCleaner()