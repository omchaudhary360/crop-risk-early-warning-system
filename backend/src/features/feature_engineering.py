import pandas as pd
import numpy as np
from typing import List, Dict
from ..config.settings import ROLLING_WINDOWS, LAG_DAYS
from ..utils.logger import logger

class FeatureEngineer:
    """Create advanced features for model training"""
    
    def __init__(self):
        self.rolling_windows = ROLLING_WINDOWS
        self.lag_days = LAG_DAYS
    
    def create_features(self, weather_df: pd.DataFrame, soil_data: Dict, lookback_days: int = 14) -> pd.DataFrame:
        """Create comprehensive feature set"""
        logger.info("Starting feature engineering")
        
        try:
            df = weather_df.copy()
            
            for window in self.rolling_windows:
                for col in ['temperature_2m', 'relative_humidity_2m', 'precipitation']:
                    if col in df.columns:
                        df[f'{col}_roll_mean_{window}'] = df[col].rolling(window=window, min_periods=1).mean()
                        df[f'{col}_roll_std_{window}'] = df[col].rolling(window=window, min_periods=1).std().fillna(0)
            
            for lag in self.lag_days:
                for col in ['temperature_2m', 'relative_humidity_2m', 'precipitation']:
                    if col in df.columns:
                        df[f'{col}_lag_{lag}'] = df[col].shift(lag)
            
            df['rainfall_3day_sum'] = df['precipitation'].rolling(window=3, min_periods=1).sum()
            df['rainfall_7day_sum'] = df['precipitation'].rolling(window=7, min_periods=1).sum()
            
            df['temp_trend_3day'] = df['temperature_2m'].diff(3).fillna(0)
            df['temp_trend_7day'] = df['temperature_2m'].diff(7).fillna(0)
            
            df['humidity_x_rainfall'] = df['relative_humidity_2m'] * df['precipitation']
            df['temp_x_humidity'] = df['temperature_2m'] * df['relative_humidity_2m']
            df['wind_x_humidity'] = df['wind_speed_10m'] * df['relative_humidity_2m']
            
            for col in ['temperature_2m', 'relative_humidity_2m', 'precipitation']:
                if col in df.columns:
                    mean = df[col].mean()
                    std = df[col].std() + 1e-8
                    df[f'{col}_zscore'] = (df[col] - mean) / std
                    df[f'{col}_is_anomaly'] = (np.abs(df[f'{col}_zscore']) > 2).astype(int)
            
            for soil_key, soil_val in soil_data.items():
                df[f'soil_{soil_key}'] = float(soil_val)
            
            df['high_humidity_risk'] = (df['relative_humidity_2m'] > 70).astype(int)
            df['high_temp_risk'] = (df['temperature_2m'] > 32).astype(int)
            df['heavy_rainfall'] = (df['precipitation'] > 20).astype(int)
            df['optimal_growth_conditions'] = (
                (df['temperature_2m'] >= 20) & 
                (df['temperature_2m'] <= 30) & 
                (df['relative_humidity_2m'] >= 40) & 
                (df['relative_humidity_2m'] <= 80)
            ).astype(int)
            
            df = df.ffill().bfill().fillna(0)
            
            logger.info(f"✅ Created {len(df.columns)} features")
            return df
            
        except Exception as e:
            logger.error(f"Error in feature engineering: {e}", exc_info=True)
            return weather_df.ffill().bfill().fillna(0)
    
    def get_feature_names(self, df: pd.DataFrame) -> List[str]:
        """Get list of all feature names"""
        exclude_cols = ['date', 'datetime', 'target', 'label']
        return [col for col in df.columns if col not in exclude_cols]

feature_engineer = FeatureEngineer()