import pandas as pd
import numpy as np
from typing import List, Dict
from datetime import timedelta
from ..data_collection.nasa_power import nasa_collector
from ..data_collection.open_meteo import open_meteo_forecaster
from ..data_collection.real_weather import real_weather
from ..preprocessing.data_cleaner import data_cleaner
from ..features.feature_engineering import feature_engineer
from ..modeling.model_predictor import model_predictor
from ..utils.logger import logger

class ForecastPipeline:
    """Generate 7-day risk forecast"""
    
    def __init__(self):
        pass
    
    def generate_forecast(
        self,
        latitude: float,
        longitude: float,
        soil_data: Dict,
        lookback_days: int = 14,
        forecast_days: int = 7
    ) -> List[Dict]:
        """Generate forecast"""
        logger.info(f"Generating {forecast_days}-day forecast")
        
        try:
            # Get realistic historical data
            hist_data = real_weather.get_historical_data_realistic(latitude, longitude, days=lookback_days)
            hist_data = data_cleaner.clean_weather_data(hist_data)
            
            # Get forecast
            forecast_data = open_meteo_forecaster.get_forecast(latitude, longitude, days=forecast_days)
            forecast_data = data_cleaner.clean_weather_data(forecast_data)
            
            # Combine
            combined = pd.concat([hist_data, forecast_data], ignore_index=True)
            combined['date'] = pd.to_datetime(combined['date'])
            combined = combined.drop_duplicates(subset=['date'], keep='first')
            combined = combined.sort_values('date').reset_index(drop=True)
            
            # Create features
            features_df = feature_engineer.create_features(combined, soil_data)
            
            # Generate predictions
            forecast_results = []
            
            try:
                for i in range(len(hist_data), len(features_df)):
                    try:
                        pred_dict = model_predictor.predict(features_df.iloc[:i+1])
                        
                        forecast_date = combined.iloc[i]['date']
                        days_ahead = (forecast_date - pd.Timestamp.now()).days
                        
                        forecast_results.append({
                            'date': forecast_date.strftime('%Y-%m-%d'),
                            'days_ahead': int(days_ahead),
                            'temperature': float(combined.iloc[i]['temperature_2m']),
                            'humidity': float(combined.iloc[i]['relative_humidity_2m']),
                            'rainfall': float(combined.iloc[i]['precipitation']),
                            'wind_speed': float(combined.iloc[i]['wind_speed_10m']),
                            'risk_level': pred_dict['risk_level'],
                            'risk_score': float(pred_dict['risk_score']),
                            'confidence': float(pred_dict['confidence']),
                            'probabilities': pred_dict['probabilities'],
                            'color': pred_dict['risk_color']
                        })
                    except:
                        continue
            except:
                pass
            
            logger.info(f"✅ Generated {len(forecast_results)} forecast records")
            return forecast_results if forecast_results else []
            
        except Exception as e:
            logger.error(f"Error in forecast pipeline: {str(e)}", exc_info=True)
            return []

forecast_pipeline = ForecastPipeline()