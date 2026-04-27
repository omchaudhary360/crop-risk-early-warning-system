"""
Input validation utilities
"""
from typing import Dict, Tuple
import numpy as np

def validate_location(latitude: float, longitude: float) -> Tuple[bool, str]:
    """Validate geographic coordinates"""
    if not (-90 <= latitude <= 90):
        return False, "Latitude must be between -90 and 90"
    if not (-180 <= longitude <= 180):
        return False, "Longitude must be between -180 and 180"
    return True, "Valid coordinates"

def validate_soil_data(soil_data: Dict) -> Tuple[bool, str]:
    """Validate soil parameters"""
    required_keys = ['nitrogen', 'phosphorus', 'potassium', 'ph']
    for key in required_keys:
        if key not in soil_data:
            return False, f"Missing soil parameter: {key}"
        if not (0 <= soil_data[key] <= 100):
            return False, f"Invalid value for {key}: must be 0-100"
    return True, "Valid soil data"

def validate_weather_data(weather_data: Dict) -> Tuple[bool, str]:
    """Validate weather parameters"""
    if 'temperature' in weather_data:
        if not (-50 <= weather_data['temperature'] <= 60):
            return False, "Temperature out of reasonable range"
    if 'humidity' in weather_data:
        if not (0 <= weather_data['humidity'] <= 100):
            return False, "Humidity must be 0-100"
    if 'rainfall' in weather_data:
        if weather_data['rainfall'] < 0:
            return False, "Rainfall cannot be negative"
    return True, "Valid weather data"