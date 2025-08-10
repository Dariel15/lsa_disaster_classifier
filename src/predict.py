# src/predict.py
import joblib
from src.preprocess import preprocess
from src.typo_handler import TypoHandler

# Load models
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
lsa = joblib.load("models/lsa_model.pkl")
classifier = joblib.load("models/lsa_classifier.pkl")

# Initialize typo handler
typo_handler = TypoHandler()

def format_category(category):
    """Format category name for display by replacing underscores with spaces and capitalizing"""
    return category.replace('_', ' ').title()

def predict_category(report_text):
    # Validate input first
    is_valid, message = typo_handler.validate_input(report_text)
    if not is_valid:
        return None, 0.0, message, report_text
    
    # Correct typos
    corrected_text = typo_handler.correct_typos(report_text)
    
    # Preprocess the corrected text
    clean = preprocess(corrected_text)
    report_vec = vectorizer.transform([clean])
    report_lsa = lsa.transform(report_vec)
    
    # Get prediction and confidence
    pred = classifier.predict(report_lsa)[0]
    confidence_proba = classifier.predict_proba(report_lsa).max()
    
    # Get additional confidence score from typo handler
    typo_confidence = typo_handler.get_confidence_score(report_text, pred)
    
    # Combine confidence scores
    final_confidence = (confidence_proba + typo_confidence) / 2
    
    return pred, final_confidence, "Valid input", corrected_text

if __name__ == "__main__":
    print("\n📝 LSA Disaster Classifier Interactive Mode 📝")
    print("Type your incident report (or 'exit' to quit):")
    while True:
        report = input("\nEnter incident report: ")
        if report.lower() == "exit":
            print("Goodbye!")
            break
        
        category, confidence, message, corrected_text = predict_category(report)
        
        if category is None:
            print(f"❌ {message}")
            continue
        
        formatted_category = format_category(category)
        print("Predicted disaster category:", formatted_category)
        
        # Show confidence level
        if confidence < 0.3:
            print("⚠️  Low confidence - please check spelling")
        elif confidence < 0.6:
            print("⚠️  Medium confidence")
        else:
            print("✅ High confidence")
        
        print(f"Confidence: {confidence:.2%}")
        
        # Show correction if text was modified
        if corrected_text != report.lower():
            print(f"Corrected text: {corrected_text}")
