"""
Configuration settings for the Crop Intelligence System
"""
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = DATA_DIR / "models"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Create directories if they don't exist
for directory in [DATA_DIR, MODELS_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# API Keys
NASA_POWER_API = "https://power.larc.nasa.gov/api/v1"
OPEN_METEO_API = "https://api.open-meteo.com/v1"

# Model settings
MODEL_PATH = MODELS_DIR / "crop_risk_model.pkl"
SCALER_PATH = MODELS_DIR / "feature_scaler.pkl"
FEATURE_NAMES_PATH = MODELS_DIR / "feature_names.pkl"

# Feature engineering
ROLLING_WINDOWS = [3, 7]
LAG_DAYS = [1, 3, 7]
FEATURE_COLS = [
    'temperature_2m', 'relative_humidity_2m', 'precipitation',
    'wind_speed_10m', 'soil_moisture_0_1cm'
]

# Crop thresholds
CROP_TEMP_RANGES = {
    'rice': (20, 32),
    'wheat': (15, 25),
    'maize': (16, 35),
    'cotton': (18, 35),
    'sugarcane': (20, 30),
    'potato': (15, 25)
}

# Disease risk thresholds
FUNGAL_RISK_THRESHOLD = {
    'humidity': 70,
    'temperature': 25,
    'rainfall': 20
}

# Classification thresholds
RISK_THRESHOLDS = {
    'low': 0.4,
    'medium': 0.7,
    'high': 1.0
}

# Logging
LOG_LEVEL = "INFO"

# Default location (farmer testing)
DEFAULT_LOCATION = {
    'latitude': 28.7041,
    'longitude': 77.1025,
    'location_name': 'New Delhi, India'
}