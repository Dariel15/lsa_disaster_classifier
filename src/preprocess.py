# src/preprocess.py
import re

def preprocess(text):
    """
    Preprocess text for both Filipino and English disaster reports.
    Preserves alphanumeric characters, spaces, and common punctuation.
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Keep alphanumeric characters, spaces, and common punctuation
    # This preserves important context for both languages
    text = re.sub(r'[^a-z0-9\s\-_.,!?]', '', text)
    
    # Clean up multiple punctuation
    text = re.sub(r'[.,!?]+', '.', text)
    
    # Remove extra spaces
    text = text.strip()
    
    return text
