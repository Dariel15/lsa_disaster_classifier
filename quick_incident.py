#!/usr/bin/env python3
"""Quick incident processing script - process incidents from command line"""

import sys
import argparse
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent / "src"))
sys.path.insert(0, str(Path(__file__).parent / "ai"))

from src.predict import predict_category
from src.dynamic_volunteer_assignment import assign_volunteers
from src.multi_incident_handler import MultiIncidentHandler
from ai.swam_eftt import rank_volunteers, resolve_data_dir, load_volunteers, load_availability, load_disaster_mapping, load_or_init_trust

def process_incident(incident_text, show_rankings=True, assign_volunteers_flag=True):
    """Process a single incident"""
    print(f"\n🚨 PROCESSING INCIDENT: {incident_text}")
    print("=" * 60)
    
    # Step 1: Predict disaster category
    print("\n🔍 Step 1: Predicting disaster category...")
    try:
        prediction_result = predict_category(incident_text)
        
        if prediction_result[0] is None:
            print(f"❌ Error predicting category: {prediction_result[2]}")
            return False
            
        category = prediction_result[0]
        confidence = prediction_result[1]
        print(f"✅ Predicted category: {category}")
        print(f"📊 Confidence: {confidence:.3f}")
    except Exception as e:
        print(f"❌ Error predicting category: {e}")
        return False
    
    # Step 2: Generate volunteer rankings
    if show_rankings:
        print("\n🔍 Step 2: Generating volunteer rankings...")
        try:
            data_dir = resolve_data_dir()
            volunteers_csv = data_dir / "volunteers.csv"
            availability_csv = data_dir / "volunteer_availability.csv"
            mapping_csv = data_dir / "disaster_volunteer_mapping.csv"
            trust_csv = data_dir / "volunteer_trust.csv"
            
            contact_to_volunteer = load_volunteers(volunteers_csv)
            contact_to_availability = load_availability(availability_csv)
            disaster_to_types = load_disaster_mapping(mapping_csv)
            contact_to_trust = load_or_init_trust(trust_csv, contact_to_volunteer)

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
            
            print("✅ Rankings generated successfully!")
            print(f"   Top 5 SWAM scores: {[f'{v.name}: {s:.3f}' for v, s in swam_sorted[:5]]}")
            print(f"   Top 5 EFTT scores: {[f'{v.name}: {s:.3f}' for v, s in eftt_sorted[:5]]}")
            
        except Exception as e:
            print(f"❌ Error generating rankings: {e}")
            if not assign_volunteers_flag:
                return False
    
    # Step 3: Assign volunteers
    if assign_volunteers_flag:
        print("\n🔍 Step 3: Assigning volunteers...")
        try:
            assigned_volunteers = assign_volunteers(category, incident_text, "test_incident")
            
            if assigned_volunteers:
                print("✅ Volunteers assigned successfully!")
                print(f"   Total assigned: {len(assigned_volunteers)} volunteers")
                
                # Group volunteers by type for better display
                volunteer_types = {}
                for volunteer in assigned_volunteers:
                    vol_type = volunteer['volunteer_type']
                    if vol_type not in volunteer_types:
                        volunteer_types[vol_type] = []
                    volunteer_types[vol_type].append(volunteer)
                
                for vol_type, volunteers in volunteer_types.items():
                    print(f"   {vol_type}:")
                    for volunteer in volunteers:
                        print(f"     - {volunteer['name']} ({volunteer['contact']})")
            else:
                print("❌ No volunteers were assigned")
                return False
                
        except Exception as e:
            print(f"❌ Error assigning volunteers: {e}")
            return False
    
    print("\n✅ Incident processing completed successfully!")
    return True

def process_multiple_incidents(incident_text, show_rankings=True, assign_volunteers_flag=True):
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

def main():
    """Main function with command line arguments"""
    parser = argparse.ArgumentParser(
        description="Quick incident processing and volunteer assignment"
    )
    parser.add_argument("incident", nargs="?", help="Incident description to process")
    parser.add_argument("--no-rankings", action="store_true", help="Skip showing volunteer rankings")
    parser.add_argument("--no-assign", action="store_true", help="Skip assigning volunteers")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    parser.add_argument("--multi", "-m", action="store_true", help="Enable multi-incident detection mode")
    
    args = parser.parse_args()
    
    if args.interactive:
        print("🚨 Quick Incident Processing - Interactive Mode")
        print("Enter incident descriptions (or 'quit' to exit):")
        print("💡 Tip: Use '--multi' flag to enable multi-incident detection!")
        print()
        
        while True:
            try:
                incident_text = input("📝 Incident: ").strip()
                
                if incident_text.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if incident_text:
                    if args.multi:
                        process_multiple_incidents(
                            incident_text, 
                            show_rankings=not args.no_rankings,
                            assign_volunteers_flag=not args.no_assign
                        )
                    else:
                        process_incident(
                            incident_text, 
                            show_rankings=not args.no_rankings,
                            assign_volunteers_flag=not args.no_assign
                        )
                    print()
                else:
                    print("❌ Please enter a description")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    elif args.incident:
        # Process incident from command line
        if args.multi:
            success = process_multiple_incidents(
                args.incident,
                show_rankings=not args.no_rankings,
                assign_volunteers_flag=not args.no_assign
            )
        else:
            success = process_incident(
                args.incident,
                show_rankings=not args.no_rankings,
                assign_volunteers_flag=not args.no_assign
            )
        
        if not success:
            sys.exit(1)
    
    else:
        # No incident provided, show help
        parser.print_help()
        print("\nExamples:")
        print("  python quick_incident.py 'fire in building downtown'")
        print("  python quick_incident.py 'fire and flood in area' --multi")
        print("  python quick_incident.py --interactive --multi")
        print("  python quick_incident.py 'flooding in area' --no-assign")

if __name__ == "__main__":
    main()
