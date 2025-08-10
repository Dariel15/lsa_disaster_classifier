#!/usr/bin/env python3
"""
Simple test script that runs the main disaster classification and volunteer assignment
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from predict import predict_category
from dynamic_volunteer_assignment import assign_volunteers
from multi_incident_handler import MultiIncidentHandler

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

def test_single_incident(incident_text, expected_category):
    """Test a single incident"""
    print(f"\n🚨 Testing incident: '{incident_text}'")
    print("=" * 60)
    
    try:
        # Step 1: Predict category
        print("Step 1: Predicting disaster category...")
        prediction_result = predict_category(incident_text)
        
        if prediction_result[0] is None:
            print(f"❌ Error predicting category: {prediction_result[2]}")
            return False
            
        category = prediction_result[0]
        confidence = prediction_result[1]
        print(f"✅ Predicted category: {category}")
        print(f"📊 Confidence: {confidence:.3f}")
        print(f"📊 Expected category: {expected_category}")
        
        if category == expected_category:
            print("🎯 Category prediction: CORRECT!")
        else:
            print("❌ Category prediction: INCORRECT!")
        
        # Step 2: Assign volunteers
        print("\nStep 2: Assigning volunteers...")
        assigned_volunteers = assign_volunteers(category, incident_text, f"test_{expected_category}")
        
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
            
        return True
        
    except Exception as e:
        print(f"❌ Error testing incident: {e}")
        return False

def test_multiple_incidents(incident_text):
    """Test multiple incidents from a single text"""
    print(f"\n🔍 Testing multiple incidents from text: '{incident_text}'")
    print("=" * 60)
    
    try:
        handler = MultiIncidentHandler()
        results, next_counter, error_message = handler.process_multiple_incidents(incident_text, 1)
        
        if error_message:
            print(f"❌ Error processing multiple incidents: {error_message}")
            return False
            
        if not results:
            print("❌ No incidents detected in the text")
            return False
            
        print(f"\n✅ Successfully processed {len(results)} incidents:")
        
        for i, result in enumerate(results, 1):
            print(f"\n📋 Incident {i}:")
            print(f"   Description: {result['original_text']}")
            print(f"   Category: {result['category']}")
            print(f"   Assigned Volunteers:")
            
            # Group volunteers by type for better display
            volunteer_types = {}
            for volunteer in result['assigned_volunteers']:
                vol_type = volunteer['volunteer_type']
                if vol_type not in volunteer_types:
                    volunteer_types[vol_type] = []
                volunteer_types[vol_type].append(volunteer)
            
            for vol_type, volunteers in volunteer_types.items():
                print(f"     {vol_type}:")
                for volunteer in volunteers:
                    print(f"       - {volunteer['name']} ({volunteer['contact']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing multiple incidents: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 DISASTER CLASSIFICATION & VOLUNTEER ASSIGNMENT TEST")
    print("=" * 60)
    
    # Reset volunteer availability first
    reset_volunteer_availability()
    
    # Test single incidents
    test_cases = [
        ("male victim stabbed near market", "stabbing"),
        ("severe flooding in downtown area", "flood"),
        ("building fire in residential area", "fire"),
    ]
    
    print("\n" + "="*60)
    print("🔍 TESTING SINGLE INCIDENTS")
    print("="*60)
    
    for incident_text, category in test_cases:
        test_single_incident(incident_text, category)
        print("\n" + "-"*60)
    
    # Test multiple incidents
    print("\n" + "="*60)
    print("🔍 TESTING MULTIPLE INCIDENTS")
    print("="*60)
    
    multi_incident_text = "may sunog sa bahay at may baha sa kalsada"
    test_multiple_incidents(multi_incident_text)
    
    print("\n" + "="*60)
    print("✅ ALL TESTS COMPLETED!")
    print("="*60)

if __name__ == "__main__":
    main()
