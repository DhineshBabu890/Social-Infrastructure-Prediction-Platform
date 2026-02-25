# Interactive Infrastructure Prediction - Quick Reference

## ✅ SYSTEM READY!

Your interactive prediction system is now fully functional!

## 🚀 How to Run

```bash
python interactive_predict.py
```

## 📋 What It Does

1. **Asks you to select** infrastructure type:
   - Option 1: Bridge
   - Option 2: Road
   - Option 3: Exit

2. **Asks for the name** of the infrastructure
   - You can enter partial names (e.g., "Napier", "Palar", "Kathipara")
   - Search is case-insensitive
   - Works with Bridge IDs too (e.g., "BR001")

3. **Shows prediction results** including:
   - Infrastructure details (name, location, age, condition)
   - Days until maintenance required
   - Urgency level (Critical 🔴 / High 🟠 / Medium 🟡 / Low 🟢)
   - Specific recommendations

## 🌉 Sample Infrastructure Names to Try

### Chennai Bridges:
- Napier
- Adyar
- Cooum
- Kathipara
- Gemini

### Tamil Nadu Highway Bridges:
- Palar
- Cauvery
- Vaigai
- Tamiraparani
- Noyyal
- Bhavani
- Vellar
- Pennar

### Flyovers:
- Kathipara Flyover
- Gemini Flyover
- Maduravoyal Flyover
- Koyambedu Flyover
- Alandur Flyover

## 📊 Total Infrastructure Available
- **90+ bridges** across Tamil Nadu
- **5 Chennai city bridges**
- **85+ highway bridges and flyovers**

## 💡 Example Usage

```
======================================================================
🏗️  TAMIL NADU INFRASTRUCTURE MAINTENANCE PREDICTION SYSTEM
======================================================================

Loading model and data...
✓ Loaded data/raw/chennai_bridges.csv (5 records)
✓ Loaded data/raw/tn_highways_bridges.csv (85 records)
✓ Total bridges loaded: 90
✓ System ready!

----------------------------------------------------------------------
STEP 1: Select Infrastructure Type
----------------------------------------------------------------------
1. Bridge
2. Road
3. Exit

Enter your choice (1-3): 1

----------------------------------------------------------------------
STEP 2: Enter BRIDGE Name
----------------------------------------------------------------------

Enter the bridge name (or 'back' to return): Palar

🔍 Searching for 'Palar'...

✓ Found 2 matches:
----------------------------------------------------------------------
1. Palar Bridge_Chennai-Kanchipuram NH (BR001)
2. Palar Tributary Bridge_Vellore (BR033)

Select bridge (1-2): 1

🔮 Making prediction...

======================================================================
🏗️  INFRASTRUCTURE MAINTENANCE PREDICTION RESULTS
======================================================================

📍 Infrastructure Details:
   Name: Palar Bridge_Chennai-Kanchipuram NH
   Type: BRIDGE
   ID: BR001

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

Would you like to make another prediction? (y/n):
```

## 🎯 Features

✅ **No coding required** - Simple menu-driven interface  
✅ **Smart search** - Finds infrastructure by partial name  
✅ **Multiple results** - Handles ambiguous searches  
✅ **ML predictions** - Uses trained model (or formula fallback)  
✅ **Detailed output** - Complete infrastructure analysis  
✅ **Urgency levels** - Clear priority indicators  
✅ **Actionable recommendations** - Specific next steps  

## 🔧 Technical Details

- **Model**: Gradient Boosting (or formula-based fallback)
- **Data**: Real Tamil Nadu infrastructure data
- **Features**: 12+ engineered features
- **Accuracy**: Based on construction year, condition, traffic, maintenance history

## 📖 Full Documentation

- **Detailed Guide**: `docs/INTERACTIVE_PREDICTION_GUIDE.md`
- **README**: `README.md`
- **API Docs**: Available when API is running

## ⚡ Quick Tips

1. **Partial names work**: "Napier" finds "Napier Bridge"
2. **Case doesn't matter**: "napier", "NAPIER", "Napier" all work
3. **Use IDs**: "BR001" works too
4. **Type 'back'**: Returns to main menu
5. **Press Ctrl+C**: Exit anytime

---

**Ready to use! Run `python interactive_predict.py` to start predicting!** 🚀
