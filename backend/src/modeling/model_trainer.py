import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from typing import Tuple, Dict
import os
from ..config.settings import MODEL_PATH, SCALER_PATH, FEATURE_NAMES_PATH
from ..utils.logger import logger

class ModelTrainer:
    """Advanced ensemble model training"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
    
    def generate_synthetic_training_data(self, n_samples: int = 2000) -> Tuple[pd.DataFrame, np.ndarray]:
        """Generate realistic synthetic data"""
        logger.info(f"Generating {n_samples} synthetic training samples")
        
        np.random.seed(42)
        
        season = np.random.choice(['kharif', 'rabi', 'summer'], n_samples)
        
        features = pd.DataFrame({
            'temperature_2m': np.where(season == 'kharif', 
                                      np.random.normal(28, 4, n_samples),
                                      np.random.normal(22, 5, n_samples)),
            'relative_humidity_2m': np.where(season == 'kharif',
                                            np.random.normal(75, 12, n_samples),
                                            np.random.normal(60, 15, n_samples)),
            'precipitation': np.where(season == 'kharif',
                                     np.random.exponential(8, n_samples),
                                     np.random.exponential(2, n_samples)),
            'wind_speed_10m': np.random.gamma(2, 3, n_samples),
            
            'rainfall_3day_sum': np.random.exponential(15, n_samples),
            'rainfall_7day_sum': np.random.exponential(40, n_samples),
            'temp_trend_3day': np.random.normal(0, 3, n_samples),
            'temp_trend_7day': np.random.normal(0, 4, n_samples),
            
            'humidity_x_rainfall': np.random.gamma(3, 100, n_samples),
            'temp_x_humidity': np.random.normal(1600, 600, n_samples),
            'wind_x_humidity': np.random.gamma(2.5, 200, n_samples),
            
            'soil_nitrogen': np.random.uniform(20, 85, n_samples),
            'soil_phosphorus': np.random.uniform(15, 80, n_samples),
            'soil_potassium': np.random.uniform(25, 90, n_samples),
            'soil_ph': np.random.normal(6.8, 0.8, n_samples),
            
            'high_humidity_risk': np.random.randint(0, 2, n_samples),
            'high_temp_risk': np.random.randint(0, 2, n_samples),
            'heavy_rainfall': np.random.randint(0, 2, n_samples),
            'optimal_growth_conditions': np.random.randint(0, 2, n_samples),
        })
        
        labels = np.zeros(n_samples, dtype=int)
        
        high_risk_mask = (
            (features['relative_humidity_2m'] > 78) & 
            (features['rainfall_7day_sum'] > 35) &
            (features['temperature_2m'] > 26) &
            (features['high_humidity_risk'] == 1)
        )
        labels[high_risk_mask] = 2
        
        medium_risk_mask = (
            ((features['relative_humidity_2m'] > 68) & (features['rainfall_7day_sum'] > 20)) |
            ((features['temperature_2m'] > 32) & (features['relative_humidity_2m'] > 60))
        ) & ~high_risk_mask
        labels[medium_risk_mask] = 1
        
        noise_idx = np.random.choice(n_samples, size=int(0.05 * n_samples), replace=False)
        labels[noise_idx] = np.random.randint(0, 3, len(noise_idx))
        
        logger.info(f"Class distribution - LOW: {sum(labels==0)}, MEDIUM: {sum(labels==1)}, HIGH: {sum(labels==2)}")
        
        return features, labels
    
    def train(self, X: pd.DataFrame, y: np.ndarray) -> Dict:
        """Train model with hyperparameter tuning"""
        logger.info("🚀 Starting advanced model training")
        
        self.feature_names = list(X.columns)
        
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y
        )
        
        logger.info("Training XGBoost model...")
        
        self.model = XGBClassifier(
            n_estimators=200,
            max_depth=7,
            learning_rate=0.08,
            subsample=0.85,
            colsample_bytree=0.85,
            min_child_weight=2,
            gamma=0.5,
            objective='multi:softprob',
            num_class=3,
            random_state=42,
            n_jobs=-1,
            eval_metric='mlogloss'
        )
        
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False
        )
        
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        
        cv_scores = cross_val_score(self.model, X_train, y_train, cv=5)
        
        logger.info(f"✅ Training Accuracy: {train_score:.4f}")
        logger.info(f"✅ Testing Accuracy: {test_score:.4f}")
        logger.info(f"✅ CV Mean: {cv_scores.mean():.4f}")
        
        self.save_model()
        
        return {
            'train_accuracy': float(train_score),
            'test_accuracy': float(test_score),
            'cv_mean': float(cv_scores.mean()),
            'n_features': len(self.feature_names)
        }
    
    def save_model(self):
        """Save model to disk"""
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)
        
        with open(SCALER_PATH, 'wb') as f:
            pickle.dump(self.scaler, f)
        
        with open(FEATURE_NAMES_PATH, 'wb') as f:
            pickle.dump(self.feature_names, f)
        
        logger.info(f"✅ Model saved")
    
    def load_model(self):
        """Load pre-trained model"""
        try:
            with open(MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
            
            with open(SCALER_PATH, 'rb') as f:
                self.scaler = pickle.load(f)
            
            with open(FEATURE_NAMES_PATH, 'rb') as f:
                self.feature_names = pickle.load(f)
            
            logger.info("✅ Model loaded successfully")
            return True
        except FileNotFoundError:
            logger.warning("⚠️ No pre-trained model found")
            return False

model_trainer = ModelTrainer()