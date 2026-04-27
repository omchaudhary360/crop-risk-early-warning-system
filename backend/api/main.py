import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict
import pandas as pd
from datetime import datetime, timedelta

print("✅ Starting imports...")

try:
    from src.config.settings import DEFAULT_LOCATION
    from src.utils.logger import logger
    from src.data_collection.nasa_power import nasa_collector
    from src.data_collection.open_meteo import open_meteo_forecaster
    from src.data_collection.real_weather import real_weather
    from src.features.location_features import location_features
    from src.preprocessing.data_cleaner import data_cleaner
    from src.features.feature_engineering import feature_engineer
    from src.modeling.model_trainer import model_trainer
    from src.modeling.model_predictor import model_predictor
    from src.forecasting.forecast_pipeline import forecast_pipeline
    from src.explainability.shap_explainer import shap_explainer
    from src.recommendation.crop_recommender import crop_recommender
    from src.crop_advisory.advisory_engine import advisory_engine
    from src.utils.validators import validate_location, validate_soil_data
    
    print("🎉 All imports successful!\n")
except ImportError as e:
    print(f"❌ Import Error: {e}")
    sys.exit(1)

app = FastAPI(
    title="🌾 Crop Intelligence System",
    description="AI-powered crop risk prediction",
    version="2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    logger.info("="*70)
    logger.info("🌾 STARTING CROP INTELLIGENCE SYSTEM v2.0")
    logger.info("="*70)
    
    try:
        logger.info("Loading pre-trained model...")
        model_loaded = model_predictor.load_model()
        
        if not model_loaded:
            logger.info("Training new model...")
            X, y = model_trainer.generate_synthetic_training_data(n_samples=2000)
            training_result = model_trainer.train(X, y)
            logger.info(f"✅ Model ready - Accuracy: {training_result['test_accuracy']:.2%}")
            model_predictor.load_model()
        else:
            logger.info("✅ Pre-trained model loaded")
        
        logger.info("✅ SHAP explainer loaded")
        logger.info("="*70)
        logger.info("✅ SYSTEM READY!")
        logger.info("="*70 + "\n")
        
    except Exception as e:
        logger.error(f"Startup error: {str(e)}", exc_info=True)
        raise

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0"
    }

@app.get("/predict")
async def predict(
    latitude: float = Query(DEFAULT_LOCATION['latitude']),
    longitude: float = Query(DEFAULT_LOCATION['longitude']),
    nitrogen: float = Query(40),
    phosphorus: float = Query(35),
    potassium: float = Query(45),
    ph: float = Query(7.0),
    crop: str = Query('rice')
):
    """Advanced prediction with REAL weather"""
    try:
        valid, msg = validate_location(latitude, longitude)
        if not valid:
            raise HTTPException(status_code=400, detail=msg)
        
        soil_data = {
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'ph': ph,
            'soil_moisture': 40
        }
        
        valid, msg = validate_soil_data(soil_data)
        if not valid:
            raise HTTPException(status_code=400, detail=msg)
        
        logger.info(f"📍 Prediction: {latitude}, {longitude}, crop: {crop}")
        
        # Get REAL current weather
        current_weather_real = real_weather.get_real_weather(latitude, longitude)
        
        # Get historical data with patterns
        hist_data = real_weather.get_historical_data_realistic(latitude, longitude, days=30)
        hist_data = data_cleaner.clean_weather_data(hist_data)
        
        # Get location info
        loc_info = location_features.get_location_info(latitude, longitude)
        
        soil_data_clean = data_cleaner.clean_soil_data(soil_data)
        features_df = feature_engineer.create_features(hist_data, soil_data_clean)
        
        prediction = model_predictor.predict(features_df)
        
        return {
            "status": "success",
            "location": {
                "latitude": latitude,
                "longitude": longitude,
                "crop": crop,
                "region": loc_info['region'],
                "zone": loc_info['zone']
            },
            "current_conditions": {
                "temperature": float(current_weather_real['temperature']),
                "humidity": float(current_weather_real['humidity']),
                "rainfall": float(current_weather_real['precipitation']),
                "wind_speed": float(current_weather_real['wind_speed']),
                "source": current_weather_real['source']
            },
            "soil_conditions": soil_data_clean,
            "location_info": {
                "altitude": float(loc_info['altitude']),
                "soil_type": loc_info['soil_type'],
                "agro_zone": loc_info['zone']
            },
            "prediction": prediction,
            "metadata": {
                "model_version": "2.0-real-weather",
                "timestamp": datetime.now().isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/forecast")
async def forecast(
    latitude: float = Query(DEFAULT_LOCATION['latitude']),
    longitude: float = Query(DEFAULT_LOCATION['longitude']),
    nitrogen: float = Query(40),
    phosphorus: float = Query(35),
    potassium: float = Query(45),
    ph: float = Query(7.0),
    days: int = Query(7, ge=1, le=14)
):
    """Generate REAL forecast"""
    try:
        valid, msg = validate_location(latitude, longitude)
        if not valid:
            raise HTTPException(status_code=400, detail=msg)
        
        soil_data = {
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'ph': ph,
            'soil_moisture': 40
        }
        
        logger.info(f"📈 Forecast: {latitude}, {longitude}")
        
        soil_data_clean = data_cleaner.clean_soil_data(soil_data)
        forecast_data = forecast_pipeline.generate_forecast(
            latitude, longitude, soil_data_clean, forecast_days=days
        )
        
        return {
            "status": "success",
            "location": {"latitude": latitude, "longitude": longitude},
            "forecast_days": days,
            "forecast": forecast_data,
            "data_source": "Real Weather APIs",
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Forecast error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/recommend-crop")
async def recommend_crop(
    latitude: float = Query(DEFAULT_LOCATION['latitude']),
    longitude: float = Query(DEFAULT_LOCATION['longitude']),
    nitrogen: float = Query(40),
    phosphorus: float = Query(35),
    potassium: float = Query(45),
    ph: float = Query(7.0)
):
    """Recommend best crops"""
    try:
        valid, msg = validate_location(latitude, longitude)
        if not valid:
            raise HTTPException(status_code=400, detail=msg)
        
        logger.info(f"🌱 Recommendations: {latitude}, {longitude}")
        
        current_weather = real_weather.get_real_weather(latitude, longitude)
        
        soil_data = {
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'ph': ph,
            'soil_moisture': 40
        }
        soil_data_clean = data_cleaner.clean_soil_data(soil_data)
        
        recommendations = crop_recommender.recommend_crops(
            temperature=float(current_weather['temperature']),
            humidity=float(current_weather['humidity']),
            rainfall=float(current_weather['precipitation']),
            soil_data=soil_data_clean
        )
        
        return {
            "status": "success",
            "location": {"latitude": latitude, "longitude": longitude},
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Recommendation error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/advisory")
async def get_advisory(
    latitude: float = Query(DEFAULT_LOCATION['latitude']),
    longitude: float = Query(DEFAULT_LOCATION['longitude']),
    nitrogen: float = Query(40),
    phosphorus: float = Query(35),
    potassium: float = Query(45),
    ph: float = Query(7.0),
    crop: str = Query('rice')
):
    """Get crop advisory"""
    try:
        logger.info(f"💡 Advisory: {crop}")
        
        current_weather = real_weather.get_real_weather(latitude, longitude)
        
        soil_data = {
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'ph': ph,
            'soil_moisture': 40
        }
        soil_data_clean = data_cleaner.clean_soil_data(soil_data)
        
        hist_data = real_weather.get_historical_data_realistic(latitude, longitude, days=14)
        hist_data = data_cleaner.clean_weather_data(hist_data)
        
        features_df = feature_engineer.create_features(hist_data, soil_data_clean)
        prediction = model_predictor.predict(features_df)
        
        weather_dict = {
            'temperature_2m': current_weather['temperature'],
            'relative_humidity_2m': current_weather['humidity'],
            'precipitation': current_weather['precipitation'],
            'wind_speed_10m': current_weather['wind_speed']
        }
        
        advisory = advisory_engine.generate_advisory(
            weather_data=weather_dict,
            soil_data=soil_data_clean,
            crop=crop,
            risk_level=prediction['risk_level']
        )
        
        return {
            "status": "success",
            "crop": crop,
            "advisory": advisory,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Advisory error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/explain")
async def explain(
    latitude: float = Query(DEFAULT_LOCATION['latitude']),
    longitude: float = Query(DEFAULT_LOCATION['longitude']),
    nitrogen: float = Query(40),
    phosphorus: float = Query(35),
    potassium: float = Query(45),
    ph: float = Query(7.0)
):
    """Explain prediction"""
    try:
        logger.info(f"🔍 Explanation: {latitude}, {longitude}")
        
        hist_data = real_weather.get_historical_data_realistic(latitude, longitude, days=30)
        hist_data = data_cleaner.clean_weather_data(hist_data)
        
        soil_data = {
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'ph': ph,
            'soil_moisture': 40
        }
        soil_data_clean = data_cleaner.clean_soil_data(soil_data)
        features_df = feature_engineer.create_features(hist_data, soil_data_clean)
        
        explanation = shap_explainer.explain_prediction(features_df)
        
        return {
            "status": "success",
            "explanation": explanation,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Explanation error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """API info"""
    return {
        "system": "🌾 Crop Intelligence System v2.0",
        "status": "running",
        "endpoints": ["/predict", "/forecast", "/recommend-crop", "/advisory", "/explain"],
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)