# 🌾 AI-Powered Crop Risk Early Warning System

An intelligent machine learning system that predicts crop risk, provides early warnings, and helps farmers take proactive decisions using weather data.

---

## 🚀 Overview

This project focuses on transforming traditional agriculture from reactive to proactive decision-making.

The system uses weather data and machine learning to:
- Predict crop risk (LOW / MEDIUM / HIGH)
- Forecast risk for the next 7 days
- Provide actionable recommendations
- Explain predictions using Explainable AI

---

## 🎯 Key Features

- Crop Risk Prediction  
- 7-Day Risk Forecast (Early Warning System)  
- Explainable AI (SHAP)  
- Recommendation Engine  
- Farmer-Friendly Output  
- End-to-End ML Pipeline  

---

## 🧠 Technologies Used

- Python  
- Pandas  
- NumPy  
- XGBoost  
- Scikit-learn  
- SHAP  
- FastAPI  
- HTML  
- CSS  
- JavaScript  
- Matplotlib  
- NASA POWER API  
- Open-Meteo API  

---

## 🏗️ Project Structure

crop-risk-early-warning-system/

│  
├── backend/  
│   ├── api/  
│   ├── src/  
│   ├── data/  
│   ├── models/  

├── frontend/  
│   └── index.html  

---

## ⚙️ How It Works

1. Data Collection  
   - Historical weather data from NASA  
   - Forecast data from Open-Meteo  

2. Feature Engineering  
   - Rolling averages (3-day, 7-day)  
   - Lag features  
   - Trend features  

3. Risk Labeling  
   - Rule-based classification (LOW / MEDIUM / HIGH)  

4. Model Training  
   - XGBoost classifier  

5. Forecast Pipeline  
   - Combines past + future data  

6. Explainability  
   - SHAP used to interpret predictions  

7. Recommendations  
   - Actionable steps for farmers  

---

## 📊 Model Performance

- Accuracy: ~99%  
- Precision: ~99%  
- Recall: ~99%  
- F1-score: ~99%  

Note: High accuracy is due to rule-based labeling.

---

## 📈 Outputs

- Risk Prediction (LOW / MEDIUM / HIGH)  
- 7-Day Risk Forecast  
- Risk Trend Graph  
- SHAP Feature Importance  
- Recommendations  

---

## 🌍 Real-World Impact

- Helps farmers take preventive actions  
- Reduces crop loss  
- Supports sustainable farming  
- Enables data-driven agriculture  

---

## 🚀 How to Run

### Backend

cd backend  
pip install -r requirements.txt  
uvicorn api.main:app --reload  

---

### Frontend

Open the file:

frontend/index.html  

---

## 🔗 API Endpoints

- /predict → Predict crop risk  
- /forecast → Get 7-day forecast  

---

## 🔮 Future Improvements

- Real soil data integration  
- Satellite data (NDVI)  
- Mobile app development  
- SMS alert system  

---

## 🏆 Project Highlights

- End-to-End ML System  
- Early Warning Capability  
- Explainable AI  
- Real-World Application  

---

## 👨‍💻 Author

Om Chaudhary  

---

## 📌 Conclusion

This project demonstrates how AI can transform agriculture by enabling early warning systems and proactive decision-making for farmers.