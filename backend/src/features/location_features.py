import numpy as np
from typing import Dict
from ..utils.logger import logger

class LocationFeatures:
    """Extract location-based features"""
    
    @staticmethod
    def get_location_info(latitude: float, longitude: float) -> Dict:
        """Get location-specific agricultural info"""
        
        info = {
            'latitude': latitude,
            'longitude': longitude,
            'zone': LocationFeatures._get_agro_zone(latitude, longitude),
            'altitude': LocationFeatures._get_altitude(latitude),
            'soil_type': LocationFeatures._get_soil_type(latitude, longitude),
            'region': LocationFeatures._get_region(latitude, longitude),
            'climate': LocationFeatures._get_climate_type(latitude, longitude)
        }
        
        logger.info(f"Location info: {info['region']}, {info['zone']}, {info['climate']}")
        return info
    
    @staticmethod
    def _get_agro_zone(lat: float, lon: float) -> str:
        """Get agricultural zone"""
        if abs(lat) < 23.5:
            return 'Tropical'
        elif abs(lat) < 35:
            return 'Subtropical'
        elif abs(lat) < 50:
            return 'Temperate'
        else:
            return 'Cold'
    
    @staticmethod
    def _get_altitude(lat: float) -> float:
        """Estimate altitude from latitude"""
        base_altitude = 100
        latitude_factor = abs(lat) / 90
        altitude = base_altitude + latitude_factor * 2000
        return float(altitude)
    
    @staticmethod
    def _get_soil_type(lat: float, lon: float) -> str:
        """Estimate soil type"""
        if abs(lat) < 10:
            return 'Laterite/Red Soil'
        elif abs(lat) < 25:
            return 'Black/Alluvial Soil'
        elif abs(lat) < 40:
            return 'Loamy Soil'
        else:
            return 'Podzol/Clay Soil'
    
    @staticmethod
    def _get_climate_type(lat: float, lon: float) -> str:
        """Get climate type"""
        if abs(lat) < 23.5:
            return 'Tropical Monsoon'
        elif abs(lat) < 35:
            return 'Subtropical'
        elif abs(lat) < 45:
            return 'Temperate'
        else:
            return 'Cold Temperate'
    
    @staticmethod
    def _get_region(lat: float, lon: float) -> str:
        """Get region name"""
        regions = {
            (28.7, 77.1): 'Delhi/North India',
            (19.1, 72.8): 'Mumbai/West India',
            (13.3, 80.2): 'Chennai/South India',
            (31.7, 74.9): 'Punjab/North-West',
            (23.1, 79.9): 'Madhya Pradesh/Central India',
            (34.0, 74.8): 'Kashmir/Jammu',
            (28.0, 84.2): 'Nepal Region',
            (15.3, 75.1): 'Karnataka/Deccan',
        }
        
        min_dist = float('inf')
        closest_region = 'India'
        
        for (r_lat, r_lon), name in regions.items():
            dist = abs(lat - r_lat) + abs(lon - r_lon)
            if dist < min_dist:
                min_dist = dist
                closest_region = name
        
        return closest_region

location_features = LocationFeatures()