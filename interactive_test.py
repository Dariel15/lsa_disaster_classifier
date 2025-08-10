#!/usr/bin/env python3
"""
Interactive testing script for the disaster classification and volunteer assignment system.
Now supports both single and multiple incident detection from user input.
"""

import sys
from pathlib import Path
from src.predict import predict_category
from src.dynamic_volunteer_assignment import assign_volunteers
from src.multi_incident_handler import MultiIncidentHandler
from ai.swam_eftt import rank_volunteers, resolve_data_dir, load_volunteers, load_availability, load_disaster_mapping, load_or_init_trust

def reset_volunteer_availability():
    """Reset all volunteers to available status"""
    try:
        import pandas as pd
        data_dir = resolve_data_dir()
        availability_file = data_dir / "volunteer_availability.csv"
        
        if availability_file.exists():
            df = pd.read_csv(availability_file)
            df['is_available'] = True
            df['current_incident_id'] = ''
            df['assigned_time'] = ''
            df.to_csv(availability_file, index=False)
            print("✅ All volunteers reset to available status")
        else:
            print("❌ Volunteer availability file not found")
    except Exception as e:
        print(f"❌ Error resetting volunteers: {e}")

def show_volunteer_status():
    """Show current volunteer availability status"""
    try:
        import pandas as pd
        data_dir = resolve_data_dir()
        availability_file = data_dir / "volunteer_availability.csv"
        
        if availability_file.exists():
            df = pd.read_csv(availability_file)
            available_count = df['is_available'].sum()
            total_count = len(df)
            assigned_count = total_count - available_count
            
            print(f"\n📊 Volunteer Status:")
            print(f"   Available: {available_count}")
            print(f"   Assigned: {assigned_count}")
            print(f"   Total: {total_count}")
            
            if assigned_count > 0:
                print(f"\n🔍 Currently Assigned Volunteers:")
                assigned = df[~df['is_available']]
                for _, row in assigned.iterrows():
                    print(f"   {row['contact']} → {row['current_incident_id']}")
        else:
            print("❌ Volunteer availability file not found")
    except Exception as e:
        print(f"❌ Error showing status: {e}")

def process_single_incident(incident_text):
    """Process a single incident"""
    print(f"\n🔍 Processing incident: '{incident_text}'")
    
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
        
        # Step 2: Assign volunteers
        print("Step 2: Assigning volunteers...")
        assigned_volunteers = assign_volunteers(category, incident_text, "interactive_test")
        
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
        print(f"❌ Error processing incident: {e}")
        return False

def process_multiple_incidents(incident_text):
    """Process multiple incidents from a single text input"""
    print(f"\n🔍 Processing multiple incidents from text: '{incident_text}'")
    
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
        print(f"❌ Error processing multiple incidents: {e}")
        return False

def display_menu():
    """Display the main menu"""
    print("\n" + "="*60)
    print("🚨 DISASTER CLASSIFICATION & VOLUNTEER ASSIGNMENT SYSTEM")
    print("="*60)
    print("1. 📝 Enter incident description (single)")
    print("2. 🔍 Enter incident description (multi-incident detection)")
    print("3. 🔄 Reset all volunteers to available")
    print("4. 📊 Show volunteer status")
    print("5. 🏆 Generate volunteer rankings for incident")
    print("6. ❌ Exit")
    print("="*60)

def main():
    """Main interactive loop"""
    print("🚨 Welcome to the Disaster Classification & Volunteer Assignment System!")
    print("This system can now detect and process multiple incidents from a single input!")
    
    while True:
        display_menu()
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            incident_text = input("\n📝 Describe the incident: ").strip()
            if incident_text:
                process_single_incident(incident_text)
            else:
                print("❌ Please enter a valid incident description")
                
        elif choice == "2":
            incident_text = input("\n🔍 Describe the incident(s) (can contain multiple): ").strip()
            if incident_text:
                process_multiple_incidents(incident_text)
            else:
                print("❌ Please enter a valid incident description")
                
        elif choice == "3":
            confirm = input("⚠️  Are you sure you want to reset all volunteers? (y/N): ").strip().lower()
            if confirm in ['y', 'yes']:
                reset_volunteer_availability()
            else:
                print("❌ Reset cancelled")
                
        elif choice == "4":
            show_volunteer_status()
            
        elif choice == "5":
            incident_text = input("\n🏆 Enter incident description for ranking: ").strip()
            if incident_text:
                # Just show rankings without assigning
                category, confidence, message, corrected_text = predict_category(incident_text)
                if category is None:
                    print(f"❌ {message}")
                else:
                    print(f"📋 Category: {category} (Confidence: {confidence:.2f})")
                    try:
                        data_dir = resolve_data_dir()
                        contact_to_volunteer = load_volunteers(data_dir)
                        contact_to_availability = load_availability(data_dir)
                        disaster_to_types = load_disaster_mapping(data_dir)
                        contact_to_trust = load_or_init_trust(data_dir)
                        
                        swam_sorted, eftt_sorted, combined_sorted = rank_volunteers(
                            incident_category=category,
                            base_duration_minutes=60.0,
                            contact_to_volunteer=contact_to_volunteer,
                            contact_to_availability=contact_to_availability,
                            disaster_to_types=disaster_to_types,
                            contact_to_trust=contact_to_trust,
                            weight_skill=0.7,
                            weight_willingness=0.3,
                        )
                        
                        print(f"\n🏆 Top 10 Volunteers (Combined SWAM + EFTT):")
                        for i, (volunteer, (swam_score, eftt_score)) in enumerate(combined_sorted[:10], 1):
                            print(f"   {i:2d}. {volunteer.name} ({volunteer.contact})")
                            print(f"       SWAM: {swam_score:.3f}, EFTT: {eftt_score:.3f}")
                            
                    except Exception as e:
                        print(f"❌ Error generating rankings: {e}")
            else:
                print("❌ Please enter a valid incident description")
                
        elif choice == "6":
            print("\n👋 Thank you for using the Disaster Classification System!")
            print("Stay safe! 🚨")
            break
            
        else:
            print("❌ Invalid choice. Please enter a number between 1-6.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
