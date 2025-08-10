#!/usr/bin/env python3
"""
Quick test script for rapid, single-incident testing
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from predict import predict_category
from dynamic_volunteer_assignment import assign_volunteers

def reset_volunteer_availability():
    """Reset all volunteers to available status"""
    print("🔄 Resetting volunteer availability...")
    
    try:
        import pandas as pd
        from pathlib import Path
        
        data_dir = Path("data")
        availability_file = data_dir / "volunteer_availability.csv"
        
        if availability_file.exists():
            df = pd.read_csv(availability_file)
            df['is_available'] = True
            df['current_assignment'] = ''
            df['assigned_at'] = ''
            df.to_csv(availability_file, index=False)
            print("✅ Volunteer availability reset successfully")
        else:
            print("❌ Availability file not found")
            
    except Exception as e:
        print(f"❌ Error resetting availability: {e}")

def main():
    """Quick test function"""
    print("🚨 QUICK INCIDENT TEST")
    print("=" * 60)
    
    # Reset volunteer availability first
    reset_volunteer_availability()
    
    # Test a single incident
    incident_text = "male victim stabbed near market"
    category = "stabbing"
    
    print(f"\n🔍 Testing incident: '{incident_text}'")
    print("=" * 60)
    
    try:
        # Step 1: Predict category
        print("Step 1: Predicting disaster category...")
        prediction_result = predict_category(incident_text)
        
        if prediction_result[0] is None:
            print(f"❌ Error predicting category: {prediction_result[2]}")
            return
            
        predicted_category = prediction_result[0]
        confidence = prediction_result[1]
        print(f"✅ Predicted category: {predicted_category}")
        print(f"📊 Confidence: {confidence:.3f}")
        print(f"📊 Expected category: {category}")
        
        if predicted_category == category:
            print("🎯 Category prediction: CORRECT!")
        else:
            print("❌ Category prediction: INCORRECT!")
        
        # Step 2: Assign volunteers
        print("\nStep 2: Assigning volunteers...")
        assigned_volunteers = assign_volunteers(category, incident_text, "quick_test")
        
        if assigned_volunteers:
            print("✅ Volunteers assigned successfully!")
            print(f"Total assigned: {len(assigned_volunteers)} volunteers")
            
            # Group volunteers by type for better display
            volunteer_types = {}
            for volunteer in assigned_volunteers:
                vol_type = volunteer['volunteer_type']
                if vol_type not in volunteer_types:
                    volunteer_types[vol_type] = []
                volunteer_types[vol_type].append(volunteer)
            
            for vol_type, volunteers in volunteer_types.items():
                print(f"\n{vol_type}:")
                for volunteer in volunteers:
                    print(f"  - {volunteer['name']} ({volunteer['contact']})")
        else:
            print("❌ No volunteers were assigned")
            
        print("\n✅ Quick test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during quick test: {e}")

if __name__ == "__main__":
    main()
