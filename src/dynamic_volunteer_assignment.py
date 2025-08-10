import pandas as pd
import re
import warnings
from datetime import datetime

# SWAM/EFTT ranking utilities
from ai.swam_eftt import (
    resolve_data_dir,
    load_volunteers,
    load_availability,
    load_disaster_mapping,
    load_or_init_trust,
    rank_volunteers,
)

# Suppress the UserWarning about regex patterns
warnings.filterwarnings('ignore', category=UserWarning, module='pandas')

def determine_volunteer_needs(incident_description, disaster_category):
    """Determine how many volunteers are needed based on incident description and category"""
    
    # Base requirements for each disaster type
    base_requirements = {
        'fire': {'Medical Volunteers': 2, 'Search and Rescue (SAR) Volunteers': 3, 'Cleanup & Recovery Volunteers': 2},
        'flood': {'Medical Volunteers': 3, 'Search and Rescue (SAR) Volunteers': 5, 'Relief Operations Volunteers': 4, 'Evacuation & Shelter Support': 3, 'Cleanup & Recovery Volunteers': 3},
        'earthquake': {'Medical Volunteers': 4, 'Search and Rescue (SAR) Volunteers': 6, 'Relief Operations Volunteers': 3, 'Evacuation & Shelter Support': 4, 'Cleanup & Recovery Volunteers': 4},
        'landslide': {'Medical Volunteers': 3, 'Search and Rescue (SAR) Volunteers': 5, 'Relief Operations Volunteers': 2, 'Evacuation & Shelter Support': 3, 'Cleanup & Recovery Volunteers': 3},
        'vehicular_accident': {'Medical Volunteers': 2, 'Search and Rescue (SAR) Volunteers': 2, 'Security & Safety Volunteers': 1},
        'stabbing': {'Medical Volunteers': 2, 'Security & Safety Volunteers': 2},
        'fall': {'Medical Volunteers': 2, 'Search and Rescue (SAR) Volunteers': 1},
        'drowning': {'Medical Volunteers': 3, 'Search and Rescue (SAR) Volunteers': 4},
        'explosion': {'Medical Volunteers': 4, 'Search and Rescue (SAR) Volunteers': 5, 'Relief Operations Volunteers': 2, 'Cleanup & Recovery Volunteers': 3},
        'shooting': {'Medical Volunteers': 3, 'Security & Safety Volunteers': 3},
        'robbery': {'Security & Safety Volunteers': 2},
        'typhoon': {'Medical Volunteers': 4, 'Search and Rescue (SAR) Volunteers': 6, 'Relief Operations Volunteers': 5, 'Evacuation & Shelter Support': 4, 'Cleanup & Recovery Volunteers': 4},
        'tornado': {'Medical Volunteers': 3, 'Search and Rescue (SAR) Volunteers': 5, 'Relief Operations Volunteers': 3, 'Evacuation & Shelter Support': 3, 'Cleanup & Recovery Volunteers': 3},
        'power_outage': {'Security & Safety Volunteers': 1},
        'aftershock': {'Medical Volunteers': 3, 'Search and Rescue (SAR) Volunteers': 4, 'Relief Operations Volunteers': 2, 'Evacuation & Shelter Support': 3, 'Cleanup & Recovery Volunteers': 2},
        'collapsed_structure': {'Medical Volunteers': 4, 'Search and Rescue (SAR) Volunteers': 6, 'Relief Operations Volunteers': 2, 'Evacuation & Shelter Support': 3, 'Cleanup & Recovery Volunteers': 4},
        'medical_emergency': {'Medical Volunteers': 2},
        'flash_flood': {'Medical Volunteers': 3, 'Search and Rescue (SAR) Volunteers': 5, 'Relief Operations Volunteers': 3, 'Evacuation & Shelter Support': 3, 'Cleanup & Recovery Volunteers': 3},
        'electricity_accident': {'Medical Volunteers': 2, 'Search and Rescue (SAR) Volunteers': 2, 'Security & Safety Volunteers': 1}
    }
    
    # Get base requirements for this disaster
    requirements = base_requirements.get(disaster_category, {})
    
    # Adjust based on incident description keywords
    description_lower = incident_description.lower()
    
    # Severity assessment - more sophisticated scaling
    severity_multiplier = 1.0
    
    # Scale up for large-scale incidents (Filipino and English keywords)
    large_scale_keywords = ['malakas', 'malaki', 'marami', 'dami', 'buong', 'lahat', 'mataas', 
                           'large', 'big', 'many', 'multiple', 'extensive', 'widespread', 'major']
    if any(word in description_lower for word in large_scale_keywords):
        severity_multiplier = 2.0
    
    # Scale up for multiple casualties (Filipino and English keywords)
    casualty_keywords = ['maraming nasaktan', 'daming tao', 'mga tao', 'mga biktima', 'mga tao',
                        'multiple casualties', 'many people', 'several victims', 'crowd', 'group']
    if any(word in description_lower for word in casualty_keywords):
        severity_multiplier = max(severity_multiplier, 1.8)
        # Prioritize medical and SAR for casualty incidents
        for category in requirements:
            if 'Medical' in category or 'SAR' in category:
                requirements[category] = min(requirements[category] * 2, 8)
    
    # Scale up for structural damage (Filipino and English keywords)
    structural_keywords = ['gusali', 'building', 'bahay', 'tulay', 'kalsada', 'road', 'house', 'bridge',
                          'structure', 'infrastructure', 'damage', 'destroyed', 'collapsed']
    if any(word in description_lower for word in structural_keywords):
        severity_multiplier = max(severity_multiplier, 1.5)
        # Prioritize SAR and Cleanup for structural incidents
        for category in requirements:
            if 'Cleanup' in category or 'SAR' in category:
                requirements[category] = min(requirements[category] * 1.5, 8)
    
    # Scale up for time-sensitive emergencies
    urgent_keywords = ['emergency', 'urgent', 'immediate', 'critical', 'serious', 'grave',
                      'kagyat', 'agad', 'dali', 'seryoso', 'malala']
    if any(word in description_lower for word in urgent_keywords):
        severity_multiplier = max(severity_multiplier, 1.3)
    
    # Scale up for weather-related severity
    weather_keywords = ['malakas na ulan', 'strong rain', 'heavy storm', 'malakas na hangin', 'strong wind',
                       'tropical storm', 'typhoon', 'hurricane', 'severe weather']
    if any(word in description_lower for word in weather_keywords):
        severity_multiplier = max(severity_multiplier, 1.4)
    
    # Apply severity multiplier to all requirements
    for category in requirements:
        requirements[category] = min(int(requirements[category] * severity_multiplier), 10)
    
    # Ensure minimum requirements for critical volunteer types
    if disaster_category in ['fire', 'explosion', 'medical_emergency']:
        if 'Medical Volunteers' in requirements:
            requirements['Medical Volunteers'] = max(requirements['Medical Volunteers'], 2)
    
    if disaster_category in ['flood', 'earthquake', 'landslide', 'typhoon']:
        if 'Search and Rescue (SAR) Volunteers' in requirements:
            requirements['Search and Rescue (SAR) Volunteers'] = max(requirements['Search and Rescue (SAR) Volunteers'], 4)
    
    if disaster_category in ['stabbing', 'shooting', 'robbery']:
        if 'Security & Safety Volunteers' in requirements:
            requirements['Security & Safety Volunteers'] = max(requirements['Security & Safety Volunteers'], 2)
    
    return requirements

def assign_volunteers(disaster_category, incident_description, incident_id):
    """Assign available volunteers based on needs using SWAM + EFTT, then mark them as unavailable"""
    
    # Determine volunteer needs
    volunteer_needs = determine_volunteer_needs(incident_description, disaster_category)
    
    print(f"📋 Incident {incident_id} - {disaster_category}")
    print(f"   Description: {incident_description}")
    print(f"   Required volunteers: {sum(volunteer_needs.values())} total")
    for vol_type, count in volunteer_needs.items():
        print(f"     - {vol_type}: {count}")
    
    # Load available volunteers
    volunteers_df = pd.read_csv('data/volunteer_availability.csv')
    # Ensure current_assignment is string type to avoid FutureWarning
    if 'current_assignment' in volunteers_df.columns:
        volunteers_df['current_assignment'] = volunteers_df['current_assignment'].astype(str)
    available_volunteers = volunteers_df[volunteers_df['is_available'] == True].copy()
    
    print(f"   Available volunteers: {len(available_volunteers)} total")
    
    assigned_volunteers = []

    # Prepare SWAM/EFTT combined ranking for this incident category
    data_dir = resolve_data_dir()
    contact_to_volunteer = load_volunteers(data_dir / 'volunteers.csv')
    contact_to_availability = load_availability(data_dir / 'volunteer_availability.csv')
    disaster_to_types = load_disaster_mapping(data_dir / 'disaster_volunteer_mapping.csv')
    contact_to_trust = load_or_init_trust(data_dir / 'volunteer_trust.csv', contact_to_volunteer)

    swam_sorted, eftt_sorted, combined_sorted = rank_volunteers(
        incident_category=disaster_category,
        base_duration_minutes=60.0,
        contact_to_volunteer=contact_to_volunteer,
        contact_to_availability=contact_to_availability,
        disaster_to_types=disaster_to_types,
        contact_to_trust=contact_to_trust,
        weight_skill=0.7,
        weight_willingness=0.3,
    )

    # Build a preference order map from combined ranking
    combined_order = {v.contact: i for i, (v, _) in enumerate(combined_sorted)}

    # Assign volunteers for each required type, prioritizing by combined ranking
    for volunteer_type, needed_count in volunteer_needs.items():
        if needed_count <= 0:
            continue
            
        eligible_df = available_volunteers[
            available_volunteers['categories'].str.contains(volunteer_type, na=False, regex=False)
        ].copy()
        
        if eligible_df.empty:
            print(f"   ⚠️  No available volunteers for {volunteer_type}")
            continue

        print(f"   📍 Assigning {volunteer_type}: {len(eligible_df)} eligible, {needed_count} needed")

        # Order by combined SWAM/EFTT preference
        big = 10**9
        eligible_df['_pref_order'] = eligible_df['contact'].apply(lambda c: combined_order.get(c, big))
        eligible_df = eligible_df.sort_values(by=['_pref_order'])

        # Pick top N, but don't exceed available volunteers
        actual_assigned = min(needed_count, len(eligible_df))
        for i, (_, volunteer) in enumerate(eligible_df.iterrows()):
            if i >= actual_assigned:
                break
            assigned_volunteers.append({
                'name': volunteer['name'],
                'contact': volunteer['contact'],
                'volunteer_type': volunteer_type,
                'volunteer_index': volunteer.name  # To update availability later
            })
        
        # Remove assigned volunteers from available pool for next iteration
        assigned_contacts = [v['contact'] for v in assigned_volunteers if v['volunteer_type'] == volunteer_type]
        available_volunteers = available_volunteers[~available_volunteers['contact'].isin(assigned_contacts)]
    
    # Update volunteer availability
    if assigned_volunteers:
        for assignment in assigned_volunteers:
            idx = assignment['volunteer_index']
            volunteers_df.loc[idx, 'is_available'] = False
            volunteers_df.loc[idx, 'current_assignment'] = f"Incident {incident_id} - {disaster_category}"
        
        # Save updated availability
        volunteers_df.to_csv('data/volunteer_availability.csv', index=False)
        
        print(f"   ✅ Successfully assigned {len(assigned_volunteers)} volunteers")
    else:
        print(f"   ❌ No volunteers could be assigned")
    
    return assigned_volunteers

def reset_volunteer_availability():
    """Reset all volunteers to available status (for testing)"""
    volunteers_df = pd.read_csv('data/volunteer_availability.csv')
    volunteers_df['is_available'] = True
    volunteers_df['current_assignment'] = ''
    volunteers_df.to_csv('data/volunteer_availability.csv', index=False)
    print("All volunteers reset to available status.")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Usage: python src/dynamic_volunteer_assignment.py <disaster_category> <incident_description> <incident_id>")
        sys.exit(1)
    
    disaster_category = sys.argv[1]
    incident_description = sys.argv[2]
    incident_id = sys.argv[3]
    
    assigned = assign_volunteers(disaster_category, incident_description, incident_id)
    
    if assigned:
        print(f"Assigned {len(assigned)} volunteers for incident {incident_id}:")
        for volunteer in assigned:
            print(f"- {volunteer['name']} ({volunteer['contact']}) - {volunteer['volunteer_type']}")
    else:
        print("No volunteers available for assignment.") 