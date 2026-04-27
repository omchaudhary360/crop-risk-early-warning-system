"""
Crop recommendation engine
"""
import pandas as pd
from typing import List, Dict
from ..config.settings import CROP_TEMP_RANGES
from ..utils.logger import logger

class CropRecommender:
    """Recommend crops based on weather and soil conditions"""
    
    CROP_DATABASE = {
        'rice': {
            'temp_min': 20, 'temp_max': 32,
            'humidity_min': 60, 'humidity_max': 90,
            'rainfall_min': 600, 'rainfall_max': 2500,
            'ph_min': 5.5, 'ph_max': 7.0,
            'nitrogen_min': 30, 'potassium_min': 40,
            'season': ['kharif', 'rabi'],
            'description': 'Rice - staple crop, high water requirement'
        },
        'wheat': {
            'temp_min': 15, 'temp_max': 25,
            'humidity_min': 30, 'humidity_max': 70,
            'rainfall_min': 400, 'rainfall_max': 1000,
            'ph_min': 6.0, 'ph_max': 7.5,
            'nitrogen_min': 50, 'potassium_min': 30,
            'season': ['rabi'],
            'description': 'Wheat - winter crop, moderate water'
        },
        'maize': {
            'temp_min': 16, 'temp_max': 35,
            'humidity_min': 40, 'humidity_max': 80,
            'rainfall_min': 500, 'rainfall_max': 1500,
            'ph_min': 6.0, 'ph_max': 7.5,
            'nitrogen_min': 60, 'potassium_min': 50,
            'season': ['kharif', 'summer'],
            'description': 'Maize - high yielding, hot weather crop'
        },
        'cotton': {
            'temp_min': 18, 'temp_max': 35,
            'humidity_min': 35, 'humidity_max': 70,
            'rainfall_min': 600, 'rainfall_max': 1600,
            'ph_min': 6.0, 'ph_max': 8.0,
            'nitrogen_min': 40, 'potassium_min': 60,
            'season': ['kharif'],
            'description': 'Cotton - fiber crop, drought tolerant'
        },
        'sugarcane': {
            'temp_min': 20, 'temp_max': 30,
            'humidity_min': 50, 'humidity_max': 85,
            'rainfall_min': 1000, 'rainfall_max': 2250,
            'ph_min': 6.0, 'ph_max': 8.0,
            'nitrogen_min': 80, 'potassium_min': 80,
            'season': ['all'],
            'description': 'Sugarcane - long-duration, high input'
        },
        'potato': {
            'temp_min': 15, 'temp_max': 25,
            'humidity_min': 60, 'humidity_max': 80,
            'rainfall_min': 500, 'rainfall_max': 1000,
            'ph_min': 5.5, 'ph_max': 7.0,
            'nitrogen_min': 70, 'potassium_min': 70,
            'season': ['rabi', 'summer'],
            'description': 'Potato - vegetable crop, cool season'
        }
    }
    
    def recommend_crops(
        self,
        temperature: float,
        humidity: float,
        rainfall: float,
        soil_data: Dict
    ) -> List[Dict]:
        """
        Recommend best crops based on conditions
        
        Returns list of crops with suitability scores
        """
        logger.info("Generating crop recommendations")
        
        recommendations = []
        
        for crop_name, crop_info in self.CROP_DATABASE.items():
            score = self._calculate_suitability(
                crop_name, crop_info, temperature, humidity, rainfall, soil_data
            )
            
            recommendations.append({
                'crop': crop_name,
                'suitability_score': score,
                'description': crop_info['description'],
                'optimal_temp': f"{crop_info['temp_min']}-{crop_info['temp_max']}°C",
                'water_requirement': f"{crop_info['rainfall_min']}-{crop_info['rainfall_max']} mm",
                'season': ', '.join(crop_info['season']),
                'reason': self._get_recommendation_reason(
                    crop_name, crop_info, temperature, humidity, rainfall, soil_data
                )
            })
        
        # Sort by suitability
        recommendations = sorted(
            recommendations, 
            key=lambda x: x['suitability_score'], 
            reverse=True
        )
        
        logger.info(f"Top recommendation: {recommendations[0]['crop']}")
        return recommendations
    
    def _calculate_suitability(
        self,
        crop_name: str,
        crop_info: Dict,
        temperature: float,
        humidity: float,
        rainfall: float,
        soil_data: Dict
    ) -> float:
        """Calculate crop suitability score (0-1)"""
        
        score = 1.0
        
        # Temperature suitability
        if not (crop_info['temp_min'] <= temperature <= crop_info['temp_max']):
            dist_to_range = min(
                abs(temperature - crop_info['temp_min']),
                abs(temperature - crop_info['temp_max'])
            )
            score -= min(0.3, dist_to_range / 10)
        
        # Humidity suitability
        if not (crop_info['humidity_min'] <= humidity <= crop_info['humidity_max']):
            dist_to_range = min(
                abs(humidity - crop_info['humidity_min']),
                abs(humidity - crop_info['humidity_max'])
            )
            score -= min(0.2, dist_to_range / 20)
        
        # Soil pH suitability
        soil_ph = soil_data.get('ph', 7)
        if not (crop_info['ph_min'] <= soil_ph <= crop_info['ph_max']):
            score -= 0.15
        
        # Nitrogen suitability
        soil_nitrogen = soil_data.get('nitrogen', 40)
        if soil_nitrogen < crop_info['nitrogen_min']:
            score -= 0.1
        
        # Clamp score
        return max(0, min(1, score))
    
    def _get_recommendation_reason(
        self,
        crop_name: str,
        crop_info: Dict,
        temperature: float,
        humidity: float,
        rainfall: float,
        soil_data: Dict
    ) -> str:
        """Generate human-readable reason for recommendation"""
        
        reasons = []
        
        if crop_info['temp_min'] <= temperature <= crop_info['temp_max']:
            reasons.append("✓ Temperature is optimal")
        
        if crop_info['humidity_min'] <= humidity <= crop_info['humidity_max']:
            reasons.append("✓ Humidity levels are suitable")
        
        soil_ph = soil_data.get('ph', 7)
        if crop_info['ph_min'] <= soil_ph <= crop_info['ph_max']:
            reasons.append("✓ Soil pH is appropriate")
        
        soil_nitrogen = soil_data.get('nitrogen', 40)
        if soil_nitrogen >= crop_info['nitrogen_min']:
            reasons.append("✓ Nitrogen levels are adequate")
        
        if not reasons:
            reasons.append("Moderate suitability with some concerns")
        
        return '; '.join(reasons)

# Singleton instance
crop_recommender = CropRecommender()