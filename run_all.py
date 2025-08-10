# run_all.py
import os
import sys
from src.train_model import train_lsa_model
from src.dynamic_volunteer_assignment import reset_volunteer_availability, assign_volunteers
from src.predict import predict_category
from src.multi_incident_handler import MultiIncidentHandler

def format_category(category):
    return category.replace('_', ' ').title()

def run_complete_disaster_classifier():
    print("LSA Disaster Classifier (Filipino & English)")
    print("Running: Train -> Reset Volunteers -> Predict")

    # Step 1: Train the model (quiet)
    try:
        train_lsa_model(verbose=False)
    except Exception as e:
        print(f"Training failed: {e}")
        return
    
    # Step 2: Reset volunteer availability
    try:
        reset_volunteer_availability()
    except Exception as e:
        print(f"Volunteer reset failed: {e}")
        return
    
    # Step 3: Interactive prediction mode
    print("Type an incident report (or 'exit' to quit).")

    incident_counter = 1
    multi_handler = MultiIncidentHandler()
    
    while True:
        try:
            report = input("\nReport: ")
            if report.lower() == "exit":
                print("Bye.")
                break
            
            results, new_counter, error_message = multi_handler.process_multiple_incidents(report, incident_counter)
            if results is None:
                print(f"Note: {error_message}")
                continue
            incident_counter = new_counter
            
            if len(results) == 1:
                r = results[0]
                print(f"Category: {format_category(r['category'])}  |  Confidence: {r['confidence']:.2%}")
                if r['corrected_text'] != report.lower():
                    print(f"Corrected: {r['corrected_text']}")
                print(f"Incident ID: {r['incident_id']}")
                if r['assigned_volunteers']:
                    print("Volunteers:")
                    for v in r['assigned_volunteers']:
                        print(f"  - {v['name']} ({v['volunteer_type']})")
                else:
                    print("Volunteers: None available")
            else:
                print(f"Detected {len(results)} incidents:")
                for i, r in enumerate(results, 1):
                    print(f" {i}. {format_category(r['category'])}  |  Conf: {r['confidence']:.2%}  |  ID: {r['incident_id']}")
                    if r['corrected_text'] != r['original_text'].lower():
                        print(f"    Corrected: {r['corrected_text']}")
                    if r['assigned_volunteers']:
                        print("    Volunteers:")
                        for v in r['assigned_volunteers']:
                            print(f"      - {v['name']} ({v['volunteer_type']})")
                    else:
                        print("    Volunteers: None available")
        except KeyboardInterrupt:
            print("\nBye.")
            break
        except Exception as e:
            print(f"Error: {e}")
            continue

if __name__ == "__main__":
    run_complete_disaster_classifier() 