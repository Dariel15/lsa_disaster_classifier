# 🚨 Disaster Classification & Volunteer Assignment System

## 📋 Overview
This system automatically classifies disaster incidents and assigns the best volunteers using advanced algorithms:
- **SWAM**: Skill & Willingness Algorithm Matching
- **EFTT**: Earliest Finish Task based on Trust score

## 🚀 Quick Start

### 1. Train the Model (First Time Only)
```bash
python -c "from src.train_model import train_lsa_model; train_lsa_model(verbose=True)"
```

### 2. Run Tests

#### 🧪 Automated Testing
```bash
# Quick single incident test
python quick_test.py

# Comprehensive multiple incident test
python simple_test.py
```

#### 👤 Interactive User Input
```bash
# Full interactive menu system
python interactive_test.py

# Quick command-line incident processing
python quick_incident.py "your incident description here"

# Interactive mode for multiple incidents
python quick_incident.py --interactive
```

## 📁 Script Descriptions

### `quick_test.py`
- **Purpose**: Quick single incident test
- **What it does**: Resets volunteers, tests one incident, shows results
- **Use case**: Fast verification of system functionality

### `simple_test.py`
- **Purpose**: Comprehensive testing of multiple incidents
- **What it does**: Tests 3 different disaster types, shows full pipeline
- **Use case**: Complete system validation

### `interactive_test.py`
- **Purpose**: User-friendly interactive system
- **Features**:
  - Menu-driven interface
  - Enter custom incident descriptions
  - View volunteer rankings
  - Check volunteer status
  - Reset volunteers
- **Use case**: Daily operations and testing

### `quick_incident.py`
- **Purpose**: Command-line incident processing
- **Features**:
  - Process single incidents from command line
  - Interactive mode for multiple incidents
  - **Multi-incident detection mode** (`--multi` flag)
  - Optional ranking display
  - Optional volunteer assignment
- **Use case**: Scripting and automation

## 🎯 Usage Examples

### Example 1: Quick Incident Processing
```bash
python quick_incident.py "may sunog sa bahay"
```

### Example 2: Interactive Mode
```bash
python quick_incident.py --interactive
```

### Example 3: View Rankings Only
```bash
python quick_incident.py "flooding in area" --no-assign
```

### Example 4: Full Interactive System
```bash
python interactive_test.py
```

### Example 5: Multi-Incident Detection
```bash
# Detect multiple incidents in single input
python quick_incident.py "may sunog sa bahay at may baha sa kalsada" --multi

# Interactive mode with multi-incident detection
python quick_incident.py --interactive --multi
```

## 🔧 Command Line Options

### `quick_incident.py`
- `--no-rankings`: Skip showing volunteer rankings
- `--no-assign`: Skip assigning volunteers
- `--interactive` or `-i`: Run in interactive mode
- `--multi` or `-m`: Enable multi-incident detection mode

### `ai/swam_eftt.py`
- `--incident`: Disaster type (e.g., 'fire', 'flood')
- `--duration`: Estimated task duration in minutes
- `--top`: Number of results to show (0 for all)
- `--print`: Output format ('combined', 'swam', 'eftt')
- `--export`: Export path for CSV results
- `--w_skill`: SWAM weight for skill match (default: 0.7)
- `--w_will`: SWAM weight for willingness (default: 0.3)

## 📊 Output Files

The system automatically generates:
- `data/ranking.csv`: Top N ranked volunteers
- `data/rankings_full.csv`: All ranked volunteers
- `data/volunteer_availability.csv`: Updated volunteer status

## 🏷️ Supported Disaster Types

1. **fire** - Building fires, wildfires
2. **flood** - Flooding, water damage
3. **earthquake** - Seismic events
4. **landslide** - Land movements
5. **vehicular_accident** - Car crashes, traffic incidents
6. **stabbing** - Knife attacks
7. **fall** - Accidental falls
8. **drowning** - Water accidents
9. **explosion** - Explosions, blasts
10. **shooting** - Gun-related incidents
11. **robbery** - Theft, robbery
12. **typhoon** - Tropical storms
13. **tornado** - Twisters, whirlwinds
14. **power_outage** - Electrical failures
15. **aftershock** - Earthquake aftershocks
16. **collapsed_structure** - Building collapses
17. **medical_emergency** - Health crises
18. **flash_flood** - Sudden flooding
19. **electricity_accident** - Electrical accidents

## 🌐 Language Support

- **Filipino**: Native language support (Tagalog)
- **English**: Full English support
- **Multilingual**: Automatic language detection

## 🔍 How It Works

1. **Input**: User describes incident in Filipino or English
2. **Classification**: AI model predicts disaster category with confidence score
3. **Ranking**: Volunteers ranked using SWAM (skill + willingness) and EFTT (trust-based timing)
4. **Assignment**: Top-ranked available volunteers assigned to incident
5. **Output**: Assignment results and updated volunteer status

## 🔍 Multi-Incident Detection

The system can automatically detect and process multiple incidents from a single input:

- **Automatic Detection**: Uses keyword analysis and connector words to identify multiple incidents
- **Smart Splitting**: Separates incidents based on disaster keywords and natural language connectors
- **Individual Processing**: Each detected incident is processed separately with its own category prediction and volunteer assignment
- **Batch Results**: Shows results for all incidents in a single output

**Example Input**: "may sunog sa bahay at may baha sa kalsada"
**Detected Incidents**: 
- Incident 1: "may sunog sa bahay" → Category: fire
- Incident 2: "may baha sa kalsada" → Category: flood

## 🚨 Emergency Use

For emergency situations:
1. Use `python interactive_test.py` for full control
2. Use `python quick_incident.py --interactive` for rapid processing
3. Check volunteer availability with option 3 in interactive menu
4. Reset volunteers when needed with option 2

## 📞 Support

The system automatically handles:
- ✅ Incident classification
- ✅ Volunteer ranking
- ✅ Availability tracking
- ✅ Multi-language input
- ✅ Error handling
- ✅ CSV export

## 🎉 Ready to Use!

Your disaster classification and volunteer assignment system is fully trained and operational. Choose the script that best fits your needs and start processing incidents!
