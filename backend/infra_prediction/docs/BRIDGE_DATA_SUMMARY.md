# Tamil Nadu Highways & Bridges Dataset Summary

## Overview
This document provides a comprehensive summary of the bridge and flyover dataset used for infrastructure maintenance prediction.

## Dataset Information

### File Location
- **Path**: `data/raw/tn_highways_bridges.csv`
- **Total Records**: 90 infrastructure items
  - **Bridges**: 50 (BR001 - BR050)
  - **Flyovers**: 40 (FO001 - FO040)

### Data Quality
✅ **Status**: CSV formatting issues have been fixed (missing quotes in Maintenance_History field)
✅ **Completeness**: All 90 records are valid and loadable

## Dataset Features

The dataset includes the following 20 columns:

1. **Bridge_ID** - Unique identifier (BR001-BR050 for bridges, FO001-FO040 for flyovers)
2. **Road_Name** - Name and location of the infrastructure
3. **Location_Latitude** - Latitude coordinate
4. **Location_Longitude** - Longitude coordinate
5. **Construction_Year** - Year of construction (1987-2016)
6. **Bridge_Type** - Type of structure (RCC, Steel, Arch)
7. **Last_Inspection_Date** - Most recent inspection date (2024)
8. **Current_Condition_Index** - Overall condition score (0-100)
9. **Annual_Traffic_Volume** - Yearly traffic volume
10. **Average_Daily_Traffic** - Daily traffic count
11. **Rainfall_Annual_mm** - Annual rainfall in millimeters
12. **Maintenance_History** - Text description of past maintenance
13. **Days_Since_Last_Maintenance** - Days elapsed since last maintenance
14. **Cost_Last_Maintenance** - Cost of last maintenance in INR
15. **Material_Type** - Primary construction material (RCC, Steel, Stone)
16. **Structural_Issues** - Current structural problems (None, Minor Cracks, Cracks, Corrosion, Settlement)
17. **Surface_Condition** - Surface quality rating (0-10)
18. **Load_Capacity_Remaining** - Remaining load capacity percentage
19. **Environmental_Stress** - Environmental impact score (0-10)
20. **Maintenance_Required_Days** - **TARGET VARIABLE** - Predicted days until maintenance needed

## Geographic Coverage

### Major Cities Covered
- **Chennai**: Extensive coverage with 40+ structures
  - Bridges: Palar, Cooum, Adyar, Pennar, Kosasthalaiyar, Araniar, and tributaries
  - Flyovers: Kathipara, Gemini, Maduravoyal, Koyambedu, Alandur, Guindy, and many more

- **Trichy**: Cauvery Bridge, Kollidam River Bridge, Junction Flyover
- **Coimbatore**: Noyyal River Bridge, multiple flyovers (Gandhipuram, Ukkadam, Saibaba Colony)
- **Madurai**: Vaigai River Bridge, Bypass Flyover, Mattuthavani Flyover
- **Salem**: Bhavani River Bridge, Junction Flyover
- **Vellore**: Palar Tributary Bridge, Bypass Flyover
- **Tirunelveli**: Tamiraparani Bridge, Junction Flyover
- **Other Districts**: Cuddalore, Kanchipuram, Dindigul, Virudhunagar, Namakkal, Nilgiris, etc.

## Infrastructure Types Distribution

### By Material Type
- **RCC (Reinforced Cement Concrete)**: ~80 structures (majority)
- **Steel**: ~7 structures (mostly older flyovers and some bridges)
- **Arch (Stone)**: ~3 structures (heritage bridges like Cauvery, Kollidam, Thamirabarani)

### By Bridge Type
- **RCC**: Modern bridges and flyovers
- **Steel**: High-traffic urban flyovers
- **Arch**: Historic river bridges (1987-1994 construction era)

## Condition Analysis

### Current Condition Index Range
- **Excellent (85-90)**: ~25 structures
- **Good (75-84)**: ~30 structures
- **Fair (65-74)**: ~25 structures
- **Poor (55-64)**: ~10 structures

### Structural Issues Distribution
- **None**: ~45 structures (50%)
- **Minor Cracks**: ~30 structures (33%)
- **Cracks**: ~8 structures (9%)
- **Corrosion**: ~5 structures (6%)
- **Settlement**: ~2 structures (2%)

## Traffic Volume Analysis

### High Traffic Structures (>10M annual)
- Kathipara Flyover: 12M (Chennai's busiest)
- Cooum River Bridge: 8.5M
- Gemini Flyover: 9.5M
- Maduravoyal Flyover: 7.8M

### Medium Traffic (5M-10M)
- Most Chennai flyovers and major city bridges

### Low Traffic (<3M)
- Rural and district bridges

## Maintenance Insights

### Days Since Last Maintenance
- **Recent (<100 days)**: ~30 structures - Well maintained
- **Moderate (100-200 days)**: ~35 structures - On schedule
- **Overdue (>300 days)**: ~15 structures - Need attention

### Maintenance Cost Range
- **Low (<₹100,000)**: Routine maintenance
- **Medium (₹100,000-₹300,000)**: Standard repairs
- **High (>₹300,000)**: Major rehabilitation

### Critical Structures Requiring Attention
1. **Kollidam River Bridge (BR021)** - 532 days since maintenance, Settlement issues
2. **Cauvery Bridge (BR004)** - 563 days, Settlement issues
3. **Thamirabarani Main Bridge (BR041)** - 456 days, Settlement issues
4. **Vellar Main Bridge (BR036)** - 420 days, Cracks
5. **Ponniyar River Bridge (BR012)** - 442 days, Cracks

## Usage in Prediction System

### Interactive Prediction
The system allows users to:
1. Select infrastructure type (bridge/flyover)
2. Search by name (fuzzy matching supported)
3. Get maintenance predictions based on:
   - Current condition
   - Days since last maintenance
   - Structural issues
   - Traffic volume
   - Environmental factors

### API Endpoints
- **GET /predict/{bridge_name}** - Get prediction for specific bridge
- **GET /bridges** - List all bridges
- **GET /health** - System health check

### Model Features
The prediction model uses all 19 input features to predict the target variable `Maintenance_Required_Days`.

## Data Validation

### Checks Performed
✅ All 90 records loaded successfully
✅ No missing critical fields
✅ Date formats validated (YYYY-MM-DD)
✅ Numeric ranges validated
✅ CSV formatting corrected

### Known Issues (Fixed)
- ✅ Missing closing quotes in Maintenance_History field (Lines 65-91) - **FIXED**
- ✅ All records now parse correctly

## Sample Bridge Records

### Example 1: Palar Bridge (BR001)
- Location: Chennai-Kanchipuram NH
- Construction: 2010
- Type: RCC
- Condition Index: 78.5
- Last Maintenance: 425 days ago
- Predicted Maintenance: 45 days

### Example 2: Kathipara Flyover (FO001)
- Location: Chennai (Major Junction)
- Construction: 2009
- Type: RCC
- Condition Index: 81.2
- Traffic: 12M annually (highest)
- Predicted Maintenance: 65 days

### Example 3: Cauvery Bridge (BR004)
- Location: Trichy-Thanjavur NH
- Construction: 1988 (Heritage)
- Type: Arch (Stone)
- Condition Index: 58.2 (Poor)
- Settlement Issues
- **URGENT**: Predicted Maintenance: 15 days

## Next Steps

1. **Run Interactive Prediction**: Use `python interactive_predict.py`
2. **Test API**: Access http://localhost:8000/docs
3. **Retrain Model**: If needed, use the updated dataset
4. **Monitor Critical Bridges**: Focus on structures with <30 days prediction

## Contact & Support

For questions about the dataset or prediction system, refer to:
- `README.md` - Project overview
- `QUICK_START.md` - Getting started guide
- `docs/INTERACTIVE_PREDICTION_GUIDE.md` - User guide
