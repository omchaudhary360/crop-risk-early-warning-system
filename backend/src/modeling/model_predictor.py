import pandas as pd
import numpy as np
from typing import Dict
from .model_trainer import model_trainer
from ..utils.logger import logger

class ModelPredictor:
    """Advanced prediction with uncertainty quantification"""
    
    RISK_LEVELS = {0: 'LOW', 1: 'MEDIUM', 2: 'HIGH'}
    RISK_COLORS = {0: 'green', 1: 'yellow', 2: 'red'}
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
    
    def load_model(self):
        success = model_trainer.load_model()
        if success:
            self.model = model_trainer.model
            self.scaler = model_trainer.scaler
            self.feature_names = model_trainer.feature_names
        return success
    
    def predict(self, features_df: pd.DataFrame) -> Dict:
        """Make prediction with advanced metrics"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        latest = features_df.iloc[-1:].copy()
        X_latest = latest[self.feature_names].values
        X_scaled = self.scaler.transform(X_latest)
        
        prediction = self.model.predict(X_scaled)[0]
        probabilities = self.model.predict_proba(X_scaled)[0]
        
        max_prob = float(np.max(probabilities))
        second_max_prob = float(np.partition(probabilities, -2)[-2])
        confidence = max_prob
        uncertainty = 1.0 - (max_prob - second_max_prob)
        
        risk_score = float((prediction + 1) / 3.0)
        
        alert_level = self._get_alert_level(prediction, confidence, probabilities)
        trend = self._analyze_trend(features_df)
        risk_factors = self._identify_risk_factors(features_df, prediction)
        
        result = {
            'risk_level': self.RISK_LEVELS[prediction],
            'risk_score': risk_score,
            'confidence': confidence,
            'uncertainty': uncertainty,
            'probabilities': {
                'LOW': float(probabilities[0]),
                'MEDIUM': float(probabilities[1]),
                'HIGH': float(probabilities[2])
            },
            'risk_color': self.RISK_COLORS[prediction],
            'alert_level': alert_level,
            'trend': trend,
            'risk_factors': risk_factors
        }
        
        logger.info(f"Prediction: {result['risk_level']} ({confidence:.2%})")
        return result
    
    def _get_alert_level(self, prediction: int, confidence: float, probabilities: np.ndarray) -> str:
        """Get granular alert level"""
        if prediction == 2:
            if confidence > 0.85:
                return 'CRITICAL'
            else:
                return 'ALERT'
        elif prediction == 1:
            if probabilities[2] > 0.3:
                return 'CAUTION'
            else:
                return 'MONITOR'
        else:
            if probabilities[1] > 0.2:
                return 'MONITOR'
            else:
                return 'SAFE'
    
    def _analyze_trend(self, features_df: pd.DataFrame) -> Dict:
        """Analyze risk trend"""
        try:
            if len(features_df) < 7:
                return {'direction': 'stable', 'change': 0}
            
            recent_temps = features_df['temperature_2m'].tail(7).values
            recent_humidity = features_df['relative_humidity_2m'].tail(7).values
            recent_rainfall = features_df['precipitation'].tail(3).sum()
            
            temp_trend = recent_temps[-1] - recent_temps[0]
            humidity_trend = recent_humidity[-1] - recent_humidity[0]
            
            if recent_rainfall > 20 or humidity_trend > 10:
                direction = 'increasing'
                change = 1
            elif recent_rainfall < 5 and humidity_trend < -5:
                direction = 'decreasing'
                change = -1
            else:
                direction = 'stable'
                change = 0
            
            return {
                'direction': direction,
                'change': change,
                'temp_change': float(temp_trend),
                'humidity_change': float(humidity_trend)
            }
        except:
            return {'direction': 'unknown', 'change': 0}
    
    def _identify_risk_factors(self, features_df: pd.DataFrame, prediction: int) -> list:
        """Identify key risk factors"""
        latest = features_df.iloc[-1]
        factors = []
        
        if latest['relative_humidity_2m'] > 75:
            factors.append('High Humidity')
        
        if latest['temperature_2m'] > 32:
            factors.append('Heat Stress')
        
        if latest['precipitation'] > 15:
            factors.append('Heavy Rainfall')
        
        rainfall_7day = features_df['precipitation'].tail(7).sum()
        if rainfall_7day > 50:
            factors.append('Excessive Rain (7-day)')
        
        if 'soil_nitrogen' in features_df.columns:
            if features_df['soil_nitrogen'].iloc[-1] < 30:
                factors.append('Low Nitrogen')
        
        return factors if factors else ['Conditions Optimal']

model_predictor = ModelPredictor()