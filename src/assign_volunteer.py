import pandas as pd
import sys

def find_volunteers_for_disaster(disaster_category):
    # Load the mapping
    mapping_df = pd.read_csv('data/disaster_volunteer_mapping.csv')
    
    # Find the volunteer types needed for this disaster
    disaster_mapping = mapping_df[mapping_df['disaster_category'] == disaster_category]
    
    if disaster_mapping.empty:
        print(f"No mapping found for disaster category: {disaster_category}")
        return pd.DataFrame()
    
    # Get the required volunteer types
    required_volunteer_types = disaster_mapping.iloc[0]['volunteer_types'].split(',')
    
    # Load volunteers
    volunteers_df = pd.read_csv('data/volunteers.csv')
    
    # Find volunteers who can handle any of the required types
    matching_volunteers = []
    for _, volunteer in volunteers_df.iterrows():
        volunteer_categories = volunteer['categories'].split(',')
        for required_type in required_volunteer_types:
            if required_type in volunteer_categories:
                matching_volunteers.append({
                    'name': volunteer['name'],
                    'contact': volunteer['contact'],
                    'volunteer_type': required_type
                })
                break  # Only add once per volunteer
    
    return pd.DataFrame(matching_volunteers)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/assign_volunteer.py <disaster_category>")
        print("Available disaster categories:")
        mapping_df = pd.read_csv('data/disaster_volunteer_mapping.csv')
        for category in mapping_df['disaster_category']:
            print(f"- {category}")
        sys.exit(1)
    
    disaster_category = sys.argv[1]
    volunteers = find_volunteers_for_disaster(disaster_category)
    
    if volunteers.empty:
        print(f"No volunteers found for disaster category: {disaster_category}")
    else:
        print(f"Volunteers for {disaster_category}:")
        for _, volunteer in volunteers.iterrows():
            print(f"- {volunteer['name']} ({volunteer['contact']}) - {volunteer['volunteer_type']}") 