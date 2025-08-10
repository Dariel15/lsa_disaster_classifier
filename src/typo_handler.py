import re
from difflib import get_close_matches

class TypoHandler:
    def __init__(self):
        # Disaster-related keywords in Filipino and English
        self.disaster_keywords = [
            # Filipino keywords
            'sunog', 'baha', 'lindol', 'aksidente', 'sabog', 'sumabog', 'pagsabog', 'bomba', 'kuryente',
            'landslide', 'stabbing', 'shooting', 'robbery', 'typhoon',
            'tornado', 'power_outage', 'aftershock', 'collapsed_structure',
            'medical_emergency', 'flash_flood', 'electricity_accident',
            'explosion', 'fall', 'drowning', 'vehicular_accident',
            'may', 'na', 'sa', 'ang', 'ng', 'at', 'dahil', 'malakas',
            'maliit', 'malaki', 'marami', 'dami', 'buong', 'lahat',
            'mataas', 'gusali', 'bahay', 'tulay', 'kalsada', 'barangay',
            'palengke', 'tindahan', 'paaralan', 'ospital', 'mall',
            'office', 'factory', 'warehouse', 'hotel', 'restaurant',
            'gas_station', 'parking_lot', 'market', 'bank', 'library',
            'gym', 'cinema', 'gabi', 'umaga', 'hapon', 'madaling_araw',
            'weekend', 'weekday', 'holiday', 'rush_hour', 'midnight',
            'lunch_time', 'nasaktan', 'tao', 'biktima', 'nasunog',
            'nakuryente', 'nalunod', 'nahulog', 'nahimatay', 'na_stroke',
            'inatake', 'pumutok', 'nagbarilan', 'nagsaksakan', 'nanakawan',
            'holdapan', 'snatching', 'hinoldap', 'ninakawan', 'paparatang',
            'bagyo', 'ipo_ipo', 'hangin', 'ulan', 'brownout', 'kuryente',
            'live_wire', 'transformer', 'poste', 'linya', 'nalaglag',
            'electric_meter', 'kable', 'electrical_box', 'saksakan',
            'extension_cord', 'electric_fan', 'appliances', 'fuse_box',
            'circuit_breaker', 'gumuho', 'bumagsak', 'bitak', 'lupa',
            'bundok', 'zone', 'highway', 'lugar', 'motor', 'bisikleta',
            'truck', 'bus', 'jeep', 'taxi', 'banggaan', 'sasakyan',
            'sinaksak', 'nasaksak', 'nagsaksak', 'baril', 'putukan',
            'nabaril', 'binaril', 'nagbarilan', 'putok', 'bomba',
            'fireworks', 'chemical', 'laboratory', 'gasolinahan',
            'tangke', 'gas', 'apartment', 'drum', 'kemikal', 'generator',
            'pressure_cooker', 'boiler', 'pabrika', 'planta', 'plaza',
            'event', 'gas_tank', 'kusina', 'malakas', 'maliit', 'malaki',
            
            # English keywords
            'fire', 'flood', 'earthquake', 'accident', 'explosion', 'electricity',
            'landslide', 'stabbing', 'shooting', 'robbery', 'typhoon',
            'tornado', 'power_outage', 'aftershock', 'collapsed_structure',
            'medical_emergency', 'flash_flood', 'electricity_accident',
            'explosion', 'fall', 'drowning', 'vehicular_accident',
            'there', 'is', 'in', 'the', 'of', 'and', 'because', 'strong',
            'small', 'big', 'many', 'amount', 'whole', 'all',
            'high', 'building', 'house', 'bridge', 'road', 'village',
            'market', 'store', 'school', 'hospital', 'mall',
            'office', 'factory', 'warehouse', 'hotel', 'restaurant',
            'gas_station', 'parking_lot', 'market', 'bank', 'library',
            'gym', 'cinema', 'night', 'morning', 'afternoon', 'early_morning',
            'weekend', 'weekday', 'holiday', 'rush_hour', 'midnight',
            'lunch_time', 'injured', 'person', 'victim', 'burned',
            'electrocuted', 'drowned', 'fell', 'fainted', 'stroke',
            'heart_attack', 'exploded', 'shooting', 'stabbing', 'robbed',
            'hold_up', 'snatching', 'held_up', 'robbed', 'approaching',
            'storm', 'tornado', 'wind', 'rain', 'brownout', 'electricity',
            'live_wire', 'transformer', 'post', 'line', 'fell_down',
            'electric_meter', 'cable', 'electrical_box', 'outlet',
            'extension_cord', 'electric_fan', 'appliances', 'fuse_box',
            'circuit_breaker', 'collapsed', 'fell', 'crack', 'soil',
            'mountain', 'zone', 'highway', 'place', 'motorcycle', 'bicycle',
            'truck', 'bus', 'jeep', 'taxi', 'collision', 'vehicle',
            'stabbed', 'was_stabbed', 'stabbing', 'gun', 'shooting',
            'was_shot', 'shot', 'shooting', 'shot', 'bomb',
            'fireworks', 'chemical', 'laboratory', 'gas_station',
            'tank', 'gas', 'apartment', 'drum', 'chemical', 'generator',
            'pressure_cooker', 'boiler', 'factory', 'plant', 'plaza',
            'event', 'gas_tank', 'kitchen', 'strong', 'small', 'big',
            
            # Additional English disaster terms
            'emergency', 'disaster', 'incident', 'crisis', 'hazard',
            'danger', 'risk', 'threat', 'alarm', 'alert', 'warning',
            'evacuation', 'rescue', 'help', 'assistance', 'aid',
            'damage', 'destruction', 'wreckage', 'debris', 'rubble',
            'smoke', 'flame', 'blaze', 'inferno', 'conflagration',
            'water', 'overflow', 'submerged', 'flooded', 'drowning',
            'tremor', 'seismic', 'quake', 'shock', 'vibration',
            'slide', 'mudslide', 'rockslide', 'avalanche', 'erosion',
            'crash', 'collision', 'wreck', 'accident', 'impact',
            'knife', 'weapon', 'assault', 'attack', 'violence',
            'gunshot', 'bullet', 'firearm', 'weapon', 'armed',
            'theft', 'burglary', 'larceny', 'stealing', 'robbery',
            'hurricane', 'cyclone', 'storm', 'gale', 'tempest',
            'whirlwind', 'twister', 'funnel', 'vortex', 'cyclone',
            'blackout', 'outage', 'power_loss', 'electrical_failure',
            'aftershock', 'tremor', 'seismic_activity', 'quake',
            'collapse', 'structural_failure', 'building_failure',
            'medical', 'health', 'injury', 'wound', 'trauma',
            'flash_flood', 'sudden_flood', 'rapid_rise', 'overflow',
            'electrical', 'electric', 'current', 'voltage', 'shock'
        ]
        
        # Common typo patterns (Filipino and English)
        self.typo_patterns = {
            # Filipino typos
            'mneron': 'mayroon',
            'smabog': 'sabog',
            'kryentew': 'kuryente',
            'sunog': 'sunog',
            'baha': 'baha',
            'lindol': 'lindol',
            'aksidente': 'aksidente',
            'sabog': 'sabog',
            'kuryente': 'kuryente',
            
            # English typos
            'fier': 'fire',
            'flud': 'flood',
            'earthqake': 'earthquake',
            'acident': 'accident',
            'exploshun': 'explosion',
            'electrisity': 'electricity',
            'landslide': 'landslide',
            'stabing': 'stabbing',
            'shoting': 'shooting',
            'robry': 'robbery',
            'tyfoon': 'typhoon',
            'tornado': 'tornado',
            'power_outage': 'power_outage',
            'aftershok': 'aftershock',
            'collapsed_structure': 'collapsed_structure',
            'medical_emergency': 'medical_emergency',
            'flash_flood': 'flash_flood',
            'electricity_accident': 'electricity_accident',
            'explosion': 'explosion',
            'fall': 'fall',
            'drowning': 'drowning',
            'vehicular_accident': 'vehicular_accident'
        }

        # Stopword lists to avoid over-correction of common short words
        self.english_stopwords = set([
            'a','an','the','is','am','are','was','were','be','been','being',
            'i','you','he','she','it','we','they','me','my','mine','your','yours','his','her','its','our','ours','their','theirs',
            'to','of','in','on','at','by','for','from','with','as','and','or','but','if','then','else','there','here','this','that','these','those','not','no'
        ])
        self.filipino_stopwords = set(['sa','ng','na','ang','si','ni','kay','may','ay','mga'])

    def has_valid_words(self, text):
        """Check if input contains recognizable disaster-related words in Filipino or English"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.disaster_keywords)

    def correct_typos(self, text):
        """Correct common typos in the text (Filipino and English) with conservative rules"""
        corrected_text = text.lower()
        
        # Apply known typo corrections
        for typo, correct in self.typo_patterns.items():
            corrected_text = corrected_text.replace(typo, correct)
        
        # Use conservative fuzzy matching for unknown typos
        words = corrected_text.split()
        corrected_words = []
        
        for word in words:
            # Skip very short words and stopwords to avoid wrong corrections (e.g., 'is'->'sa', 'my'->'may')
            if len(word) <= 2 or word in self.english_stopwords or word in self.filipino_stopwords:
                corrected_words.append(word)
                continue
            
            if word in self.disaster_keywords:
                corrected_words.append(word)
                continue
            
            # Find closest match among disaster keywords only, with higher cutoff
            matches = get_close_matches(word, self.disaster_keywords, n=1, cutoff=0.8)
            if matches:
                corrected_words.append(matches[0])
            else:
                corrected_words.append(word)  # Keep original if no match
        
        return ' '.join(corrected_words)

    def get_confidence_score(self, text, predicted_category):
        """Calculate confidence score based on keyword presence (Filipino and English)"""
        text_lower = text.lower()
        
        # Define category-specific keywords in both Filipino and English
        category_keywords = {
            'fire': [
                # Filipino
                'sunog', 'apoy', 'nasunog', 'malakas na sunog', 'malaking sunog',
                # English
                'fire', 'flame', 'blaze', 'burning', 'burned', 'burn', 'smoke', 'inferno'
            ],
            'flood': [
                # Filipino
                'baha', 'umapaw', 'tubig', 'bumaha', 'flash flood',
                # English
                'flood', 'water', 'overflow', 'submerged', 'flooded', 'drowning'
            ],
            'earthquake': [
                # Filipino
                'lindol', 'nagkalindol', 'malakas ang lindol',
                # English
                'earthquake', 'quake', 'tremor', 'seismic', 'shock', 'vibration'
            ],
            'landslide': [
                # Filipino
                'gumuho', 'bitak', 'lupa', 'bundok', 'landslide',
                # English
                'landslide', 'slide', 'mudslide', 'rockslide', 'avalanche', 'erosion'
            ],
            'vehicular_accident': [
                # Filipino
                'aksidente', 'banggaan', 'sasakyan', 'motor', 'bus',
                # English
                'accident', 'crash', 'collision', 'vehicle', 'car', 'truck', 'bus'
            ],
            'stabbing': [
                # Filipino
                'sinaksak', 'nasaksak', 'nagsaksak', 'saksak',
                # English
                'stabbing', 'stabbed', 'knife', 'weapon', 'assault'
            ],
            'fall': [
                # Filipino
                'nahulog', 'pagkahulog', 'hagdan', 'bubong', 'mataas',
                # English
                'fall', 'fell', 'fallen', 'stairs', 'roof', 'high'
            ],
            'drowning': [
                # Filipino
                'nalunod', 'pagkalunod', 'ilog', 'dagat', 'swimming pool',
                # English
                'drowning', 'drowned', 'river', 'sea', 'pool', 'water'
            ],
            'explosion': [
                # Filipino
                'sabog', 'pagsabog', 'sumabog', 'bomba', 'pumutok', 'bomba',
                # English
                'explosion', 'exploded', 'bomb', 'fireworks', 'blast'
            ],
            'shooting': [
                # Filipino
                'baril', 'putukan', 'nabaril', 'binaril', 'nagbarilan',
                # English
                'shooting', 'shot', 'gun', 'bullet', 'firearm', 'weapon'
            ],
            'robbery': [
                # Filipino
                'nanakawan', 'holdapan', 'snatching', 'hinoldap', 'ninakawan',
                # English
                'robbery', 'robbed', 'theft', 'burglary', 'stealing'
            ],
            'typhoon': [
                # Filipino
                'bagyo', 'paparatang na bagyo', 'hangin', 'ulan',
                # English
                'typhoon', 'storm', 'hurricane', 'cyclone', 'wind', 'rain'
            ],
            'tornado': [
                # Filipino
                'ipo_ipo', 'sinira ng ipo_ipo',
                # English
                'tornado', 'twister', 'whirlwind', 'funnel', 'vortex'
            ],
            'power_outage': [
                # Filipino
                'brownout', 'nawalan ng kuryente', 'walang kuryente',
                # English
                'power_outage', 'blackout', 'outage', 'no_electricity', 'power_loss'
            ],
            'aftershock': [
                # Filipino
                'aftershock', 'naramdaman ang aftershock',
                # English
                'aftershock', 'tremor', 'seismic_activity', 'quake'
            ],
            'collapsed_structure': [
                # Filipino
                'gumuho', 'bumagsak', 'gusali', 'tulay',
                # English
                'collapsed', 'fell', 'building', 'bridge', 'structure'
            ],
            'medical_emergency': [
                # Filipino
                'inatake', 'nahimatay', 'na_stroke', 'puso',
                # English
                'medical', 'emergency', 'heart_attack', 'stroke', 'fainted'
            ],
            'flash_flood': [
                # Filipino
                'flash flood', 'biglang bumaha', 'underpass',
                # English
                'flash_flood', 'sudden_flood', 'rapid_rise', 'overflow'
            ],
            'electricity_accident': [
                # Filipino
                'kuryente', 'nakuryente', 'live wire', 'transformer', 'poste',
                # English
                'electricity', 'electrical', 'electrocuted', 'current', 'voltage'
            ]
        }
        
        # Count matching keywords
        keywords = category_keywords.get(predicted_category, [])
        matches = sum(1 for keyword in keywords if keyword in text_lower)
        
        # Calculate confidence (0.0 to 1.0)
        if len(keywords) > 0:
            confidence = min(matches / len(keywords), 1.0)
        else:
            confidence = 0.5  # Default confidence if no keywords defined
        
        return confidence

    def validate_input(self, text):
        """Validate input and provide feedback (supports both Filipino and English)"""
        if not text.strip():
            return False, "Input is empty"
        
        if len(text.strip()) < 3:
            return False, "Input too short"
        
        # Check for common non-disaster phrases
        non_disaster_phrases = [
            'cute', 'beautiful', 'nice', 'good', 'great', 'awesome', 'amazing',
            'wow', 'cool', 'fun', 'happy', 'love', 'like', 'enjoy', 'play',
            'weehh', 'lala', 'boom', 'haha', 'lol', 'omg', 'wow', 'yay',
            'maganda', 'ganda', 'cute', 'gwapo', 'pogi', 'beautiful', 'nice',
            'masaya', 'happy', 'enjoy', 'fun', 'play', 'laro', 'game',
            'hello', 'hi', 'kamusta', 'how are you', 'good morning', 'good afternoon',
            'good evening', 'good night', 'magandang umaga', 'magandang hapon',
            'magandang gabi', 'goodbye', 'bye', 'paalam', 'see you', 'thank you',
            'salamat', 'thanks', 'welcome', 'walang anuman', 'youre welcome'
        ]
        
        text_lower = text.lower()
        for phrase in non_disaster_phrases:
            if phrase in text_lower:
                return False, f"Input appears to be casual conversation, not a disaster report"
        
        # If it contains any disaster keyword, accept
        if self.has_valid_words(text):
            return True, "Valid input"
        
        # Otherwise reject with guidance
        return False, "No recognizable disaster-related words found (try Filipino or English)" 