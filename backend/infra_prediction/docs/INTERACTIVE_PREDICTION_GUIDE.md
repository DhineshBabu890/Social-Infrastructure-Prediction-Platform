# Interactive Infrastructure Prediction System

## Overview
This interactive command-line tool allows users to predict maintenance requirements for bridges and roads in Tamil Nadu by simply selecting the infrastructure type and entering its name.

## Features
✅ **Interactive Selection**: Choose between Bridge or Road prediction  
✅ **Smart Search**: Search by infrastructure name or ID  
✅ **Multiple Matches**: Handle multiple search results with selection  
✅ **ML-Powered Predictions**: Uses trained model or formula-based fallback  
✅ **Detailed Results**: Shows urgency level, recommendations, and infrastructure details  
✅ **Real Data Integration**: Works with actual Tamil Nadu infrastructure data  

## How to Use

### Quick Start
```bash
python interactive_predict.py
```

### Step-by-Step Guide

#### Step 1: Select Infrastructure Type
When prompted, choose the type of infrastructure:
- Enter `1` for **Bridge**
- Enter `2` for **Road**  
- Enter `3` to **Exit**

```
STEP 1: Select Infrastructure Type
----------------------------------------------------------------------
1. Bridge
2. Road
3. Exit

Enter your choice (1-3):
```

#### Step 2: Enter Infrastructure Name
Enter the name (or partial name) of the infrastructure:
- For bridges: "Napier", "Palar", "Kathipara", etc.
- For roads: Road name from the database

```
STEP 2: Enter BRIDGE Name
----------------------------------------------------------------------

Enter the bridge name (or 'back' to return):
```

#### Step 3: Select from Multiple Matches (if applicable)
If multiple matches are found, you'll see a list to choose from:

```
✓ Found 2 matches:
----------------------------------------------------------------------
1. Palar Bridge_Chennai-Kanchipuram NH (BR001)
2. Palar Tributary Bridge_Vellore (BR033)

Select bridge (1-2):
```

#### Step 4: View Prediction Results
The system will display comprehensive prediction results:

```
======================================================================
🏗️  INFRASTRUCTURE MAINTENANCE PREDICTION RESULTS
======================================================================

📍 Infrastructure Details:
   Name: Palar Bridge_Chennai-Kanchipuram NH
   Type: BRIDGE
   ID: BR001
   District: Chennai

📊 Current Status:
   Construction Year: 2010
   Condition Index: 78.5/100
   Days Since Last Maintenance: 425
   Annual Traffic Volume: 5,000,000

🔮 Prediction:
   Days Until Maintenance Required: 45 days
   Urgency Level: 🟠 HIGH

💡 Recommendations:
   1. Schedule inspection within 2 weeks
   2. Plan maintenance within 1 month
   3. Review structural integrity
   4. Prepare maintenance budget

======================================================================
```

## Available Infrastructure

### Sample Bridges
- **Napier Bridge** - Historic Chennai bridge (1869)
- **Adyar Bridge** - Chennai river crossing
- **Kathipara Flyover** - Major Chennai junction
- **Palar Bridge** - Chennai-Kanchipuram NH
- **Cooum River Bridge** - Anna Salai
- **Gemini Flyover** - Anna Salai Chennai
- And 80+ more bridges across Tamil Nadu

### Search Tips
1. **Partial names work**: Enter "Napier" instead of full name
2. **Case insensitive**: "napier", "NAPIER", or "Napier" all work
3. **Search by ID**: You can also search using Bridge ID (e.g., "BR001")
4. **Type 'back'**: Return to infrastructure type selection

## Urgency Levels

The system categorizes maintenance urgency into 4 levels:

| Icon | Level | Days Until Maintenance | Action Required |
|------|-------|----------------------|-----------------|
| 🔴 | CRITICAL | < 30 days | Immediate inspection required |
| 🟠 | HIGH | 30-90 days | Schedule within 2 weeks |
| 🟡 | MEDIUM | 90-180 days | Plan within 3 months |
| 🟢 | LOW | > 180 days | Continue regular monitoring |

## Technical Details

### Model Information
- **Primary**: Uses trained ML model (`models/best_model.pkl`)
- **Fallback**: Formula-based prediction if model unavailable
- **Features**: 12+ features including age, condition, traffic, weather

### Data Sources
- `data/raw/chennai_bridges.csv` - Chennai bridges
- `data/raw/tn_highways_bridges.csv` - Tamil Nadu highway bridges
- `data/raw/tn_roads.csv` - Tamil Nadu roads (if available)

### Feature Engineering
The system automatically calculates:
- Infrastructure age from construction year
- Estimated condition based on age
- Traffic patterns based on type and location
- Environmental stress factors
- Maintenance history analysis

## Examples

### Example 1: Search for Napier Bridge
```
Enter your choice (1-3): 1
Enter the bridge name: Napier

✓ Found: Napier Bridge
🔮 Making prediction...
[Results displayed]
```

### Example 2: Search with Multiple Results
```
Enter your choice (1-3): 1
Enter the bridge name: Palar

✓ Found 2 matches:
1. Palar Bridge_Chennai-Kanchipuram NH (BR001)
2. Palar Tributary Bridge_Vellore (BR033)

Select bridge (1-2): 1
[Results for selected bridge]
```

### Example 3: Search by ID
```
Enter your choice (1-3): 1
Enter the bridge name: BR001

✓ Found: Palar Bridge_Chennai-Kanchipuram NH
[Results displayed]
```

## Troubleshooting

### No matches found
- Check spelling of the infrastructure name
- Try a partial name (e.g., "Napier" instead of "Napier Bridge")
- Verify the infrastructure exists in the database
- Try searching by ID instead

### Model not loading
- The system will automatically use formula-based prediction
- Check if `models/best_model.pkl` exists
- Retrain the model if necessary using `train_enhanced.py`

### Data loading errors
- Ensure CSV files exist in `data/raw/` directory
- Check file permissions
- Verify CSV format is correct

## System Requirements
- Python 3.7+
- pandas
- numpy
- joblib (for model loading)
- scikit-learn (if using ML model)

## Exit the Program
- Select option `3` from the main menu
- Press `Ctrl+C` at any time
- Type `back` when entering infrastructure name

## Next Steps
After viewing predictions:
- Choose `y` to make another prediction
- Choose `n` to exit the program

---

**Note**: This system uses real data from Tamil Nadu's infrastructure database and provides predictions based on multiple factors including age, condition, traffic volume, and maintenance history.
