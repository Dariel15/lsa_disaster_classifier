# src/multi_incident_handler.py
import re
from src.predict import predict_category
from src.dynamic_volunteer_assignment import assign_volunteers

class MultiIncidentHandler:
    def __init__(self):
        # Disaster keywords for detection
        self.disaster_keywords = {
            'fire': ['fire', 'sunog', 'burning', 'flame', 'smoke', 'apoy'],
            'flood': ['flood', 'baha', 'water', 'overflow', 'drowning'],
            'earthquake': ['earthquake', 'lindol', 'quake', 'tremor', 'seismic'],
            'landslide': ['landslide', 'gumuho', 'slide', 'mudslide', 'rockslide'],
            'vehicular_accident': ['accident', 'aksidente', 'crash', 'collision', 'vehicle', 'car', 'banggaan', 'sasakyan', 'kotse', 'truck', 'bus', 'jeep', 'taxi'],
            'stabbing': ['stabbing', 'stabbed', 'knife', 'saksak', 'sinaksak', 'nasaksak', 'nagsaksak'],
            'fall': ['fall', 'fell', 'nahulog', 'pagkahulog'],
            'drowning': ['drowning', 'drowned', 'nalunod', 'pagkalunod'],
            'explosion': ['explosion', 'sabog', 'sumabog', 'pagsabog', 'bomb', 'bomba', 'exploded', 'pumutok'],
            'shooting': ['shooting', 'shot', 'gun', 'baril', 'putukan', 'nabaril', 'binaril'],
            'robbery': ['robbery', 'robbed', 'theft', 'nanakawan', 'ninakawan', 'holdapan', 'nakawan'],
            'typhoon': ['typhoon', 'bagyo', 'storm', 'hurricane'],
            'tornado': ['tornado', 'ipo_ipo', 'twister', 'whirlwind'],
            'power_outage': ['power_outage', 'brownout', 'blackout', 'kuryente'],
            'aftershock': ['aftershock', 'tremor'],
            'collapsed_structure': ['collapsed', 'gumuho', 'fell', 'structure'],
            'medical_emergency': ['medical', 'emergency', 'heart_attack', 'stroke', 'nahimatay', 'inatake'],
            'flash_flood': ['flash_flood', 'sudden_flood'],
            'electricity_accident': ['electricity', 'electrical', 'electrocuted', 'kuryente', 'live wire']
        }
        
        # Connector words that might separate incidents
        self.connectors = ['and', 'at', 'sa', 'ng', 'na', 'also', 'plus', 'as well as', 'together with']
    
    def detect_multiple_incidents(self, text):
        """Detect if the text contains multiple incidents"""
        text_lower = text.lower()
        detected_incidents = []
        
        # Check for each disaster type
        for category, keywords in self.disaster_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_incidents.append(category)
                    break  # Only count each category once
        
        return list(set(detected_incidents))  # Remove duplicates
    
    def split_incidents(self, text):
        """Split text into separate incidents based on connectors and disaster keywords"""
        text_lower = text.lower()
        incidents = []
        
        # Try to split by common connectors
        for connector in self.connectors:
            if connector in text_lower:
                parts = text_lower.split(connector)
                for part in parts:
                    part = part.strip()
                    if part and len(part) > 3:  # Minimum meaningful length
                        detected = self.detect_multiple_incidents(part)
                        if detected:
                            incidents.append((part, detected[0]))  # Take first detected category
                if incidents:
                    return incidents
        
        # If no connectors found, check if multiple disasters are mentioned
        detected = self.detect_multiple_incidents(text)
        if len(detected) > 1:
            # Try to extract context for each incident
            for category in detected:
                # Find the part of text that contains this category's keywords
                for keyword in self.disaster_keywords[category]:
                    if keyword in text_lower:
                        # Extract surrounding context
                        start = max(0, text_lower.find(keyword) - 20)
                        end = min(len(text_lower), text_lower.find(keyword) + len(keyword) + 20)
                        context = text_lower[start:end].strip()
                        incidents.append((context, category))
                        break
        
        # If still no incidents found, treat as single incident
        if not incidents:
            detected = self.detect_multiple_incidents(text)
            if detected:
                incidents.append((text, detected[0]))
        
        return incidents
    
    def process_multiple_incidents(self, text, incident_counter):
        """Process text that may contain multiple incidents"""
        try:
            # First, validate if this is actually a disaster-related input
            from src.typo_handler import TypoHandler
            typo_handler = TypoHandler()
            is_valid, message = typo_handler.validate_input(text)
            
            if not is_valid:
                return None, incident_counter, message
            
            incidents = self.split_incidents(text)
            
            if len(incidents) <= 1:
                # Single incident - use original prediction with keyword fallback
                category, confidence, message, corrected_text = predict_category(text)
                if category is None:
                    return None, incident_counter, message
                
                # Keyword-guided fallback
                detected = self.detect_multiple_incidents(text)
                if detected and category not in detected:
                    # Use keyword category if model disagrees and keyword signal exists
                    keyword_category = detected[0]
                    keyword_conf = typo_handler.get_confidence_score(text, keyword_category)
                    if keyword_conf >= 0.2 or confidence < 0.5:
                        category = keyword_category
                        confidence = max(confidence, keyword_conf)
                
                incident_id = f"INC-{incident_counter:03d}"
                assigned_volunteers = assign_volunteers(category, text, incident_id)
                
                return [{
                    'original_text': text,
                    'category': category,
                    'confidence': confidence,
                    'corrected_text': corrected_text,
                    'incident_id': incident_id,
                    'assigned_volunteers': assigned_volunteers
                }], incident_counter + 1, None
            
            else:
                # Multiple incidents detected
                results = []
                current_counter = incident_counter
                
                for incident_text, detected_category in incidents:
                    # Predict category for this specific incident
                    pred_category, confidence, message, corrected_text = predict_category(incident_text)
                    final_category = pred_category
                    
                    # Keyword-guided override for multi-incident separation
                    if detected_category and pred_category != detected_category:
                        keyword_conf = typo_handler.get_confidence_score(incident_text, detected_category)
                        if keyword_conf >= 0.2 or confidence < 0.5:
                            final_category = detected_category
                            confidence = max(confidence, keyword_conf)
                    
                    incident_id = f"INC-{current_counter:03d}"
                    assigned_volunteers = assign_volunteers(final_category, incident_text, incident_id)
                    
                    results.append({
                        'original_text': incident_text,
                        'category': final_category,
                        'confidence': confidence,
                        'corrected_text': corrected_text,
                        'incident_id': incident_id,
                        'assigned_volunteers': assigned_volunteers
                    })
                    
                    current_counter += 1
                
                if not results:
                    return None, incident_counter, "No valid incidents detected"
                
                return results, current_counter, None
                
        except Exception as e:
            return None, incident_counter, f"Error processing input: {str(e)}"

def format_category(category):
    """Format category name for display"""
    return category.replace('_', ' ').title() 