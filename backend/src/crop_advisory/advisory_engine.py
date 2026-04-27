from typing import List, Dict
from ..utils.logger import logger

class AdvisoryEngine:
    """Intelligent crop advisory"""
    
    def generate_advisory(
        self,
        weather_data: Dict,
        soil_data: Dict,
        crop: str,
        risk_level: str
    ) -> Dict:
        """Generate comprehensive crop advisory"""
        logger.info(f"Generating advisory for {crop} - Risk: {risk_level}")
        
        advisory = {
            'crop': crop,
            'risk_level': risk_level,
            'current_conditions': weather_data,
            'soil_conditions': soil_data,
            'immediate_actions': [],
            'preventive_measures': [],
            'warnings': [],
            'hindi_summary': ''
        }
        
        humidity = weather_data.get('relative_humidity_2m', 0)
        temp = weather_data.get('temperature_2m', 0)
        rainfall = weather_data.get('precipitation', 0)
        nitrogen = soil_data.get('nitrogen', 0)
        
        # HIGH HUMIDITY + HIGH TEMP = CRITICAL
        if humidity > 75 and temp > 28:
            advisory['immediate_actions'].extend([
                'Apply copper fungicide immediately',
                'Improve drainage',
                'Increase plant spacing'
            ])
            advisory['warnings'].append('Fungal disease risk HIGH')
        
        # HEAT STRESS
        elif temp > 32:
            advisory['immediate_actions'].extend([
                'Increase irrigation frequency',
                'Apply mulch to soil'
            ])
            advisory['warnings'].append('Heat stress possible')
        
        # DROUGHT
        elif rainfall < 5 and humidity < 40:
            advisory['immediate_actions'].extend([
                'Start supplementary irrigation',
                'Apply organic mulch'
            ])
            advisory['warnings'].append('Drought stress risk')
        
        # LOW NITROGEN
        if nitrogen < 30:
            advisory['immediate_actions'].extend([
                'Apply urea (50 kg/ha)',
                'Use liquid nitrogen fertilizer'
            ])
            advisory['warnings'].append('Nitrogen deficiency')
        
        advisory['hindi_summary'] = self._generate_hindi(risk_level, crop, weather_data)
        
        advisory['immediate_actions'] = list(set(advisory['immediate_actions']))
        advisory['preventive_measures'] = list(set(advisory['preventive_measures']))
        advisory['warnings'] = list(set(advisory['warnings']))
        
        return advisory
    
    def _generate_hindi(self, risk_level: str, crop: str, weather_data: Dict) -> str:
        """Generate Hindi summary"""
        hindi_risk = {
            'LOW': '🟢 कम जोखिम - सुरक्षित',
            'MEDIUM': '🟡 मध्यम जोखिम - सावधान रहें',
            'HIGH': '🔴 उच्च जोखिम - तुरंत कार्रवाई करें'
        }
        
        return f"""{hindi_risk.get(risk_level, '⚪ अज्ञात')} - {crop.upper()}

📊 आज की स्थिति:
• तापमान: {weather_data.get('temperature_2m', 25):.1f}°C
• आर्द्रता: {weather_data.get('relative_humidity_2m', 65):.0f}%
• वर्षा: {weather_data.get('precipitation', 0):.1f} मिमी
• हवा: {weather_data.get('wind_speed_10m', 8):.1f} मीटर/सेकंड"""

advisory_engine = AdvisoryEngine()