# Tamil Nadu Infrastructure Maintenance Prediction System

## 🚀 Quick Start - Interactive Prediction

The easiest way to use the prediction system:

```bash
python interactive_predict.py
```

This launches an interactive command-line interface where you can:
1. Select infrastructure type (Bridge or Road)
2. Enter the infrastructure name
3. Get instant maintenance predictions

**Example:**
```
STEP 1: Select Infrastructure Type
1. Bridge
2. Road  
3. Exit

Enter your choice: 1

STEP 2: Enter BRIDGE Name
Enter the bridge name: Napier

✓ Found: Napier Bridge
🔮 Making prediction...

[Detailed prediction results with urgency level and recommendations]
```

📖 **Full Guide**: See [Interactive Prediction Guide](docs/INTERACTIVE_PREDICTION_GUIDE.md)

---

## Features

### ✨ Interactive CLI (NEW!)
- **User-friendly interface**: No coding required
- **Smart search**: Find infrastructure by name or ID
- **Real-time predictions**: Instant maintenance forecasts
- **Detailed insights**: Urgency levels, recommendations, and infrastructure details

### 🤖 ML-Powered Predictions
- Gradient Boosting model trained on real Tamil Nadu data
- 12+ engineered features for accurate predictions
- Formula-based fallback when model unavailable

### 🌐 REST API
- FastAPI-based web service
- Search by name or ID
- Batch predictions
- Real-time statistics

### 📊 Comprehensive Data
- 90+ bridges across Tamil Nadu
- Chennai city bridges
- Highway and flyover infrastructure
- Real construction, traffic, and maintenance data

---

## Installation

```bash
# Clone or navigate to the project
cd infra_prediction

# Install dependencies
pip install -r requirements.txt
```

---

## Usage Options

### Option 1: Interactive CLI (Recommended for beginners)
```bash
python interactive_predict.py
```

### Option 2: REST API (For applications)
```bash
# Start the API server
python -m uvicorn api.app_enhanced:app --host 0.0.0.0 --port 8000

# In another terminal, test it
curl "http://localhost:8000/search?q=Napier"
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"bridge_name": "Napier Bridge"}'
```

### Option 3: Python Script
```python
from interactive_predict import InfrastructurePredictionCLI

cli = InfrastructurePredictionCLI()
cli.load_model()
cli.load_data()

# Search for infrastructure
matches = cli.search_infrastructure("bridge", "Napier")
if matches is not None and len(matches) > 0:
    # Make prediction
    features = cli.prepare_features(matches.iloc[0])
    prediction = cli.predict_with_model(features)
    print(f"Days until maintenance: {prediction:.0f}")
```

---

## Project Structure

```
infra_prediction/
├── interactive_predict.py          # 🆕 Interactive CLI tool
├── demo_interactive.py             # Demo script
├── api/
│   └── app_enhanced.py            # REST API
├── src/
│   ├── data_loader.py             # Data loading utilities
│   ├── feature_engineering.py     # Feature creation
│   └── model_training.py          # Model training
├── data/
│   └── raw/
│       ├── chennai_bridges.csv    # Chennai bridges data
│       └── tn_highways_bridges.csv # TN highway bridges
├── models/
│   └── best_model.pkl             # Trained ML model
├── docs/
│   └── INTERACTIVE_PREDICTION_GUIDE.md  # Detailed guide
└── requirements.txt
```

---

## Available Infrastructure

The system includes data for 90+ infrastructure assets:

**Bridges:**
- Napier Bridge (1869) - Historic Chennai landmark
- Palar Bridge - Chennai-Kanchipuram NH
- Cauvery Bridge - Trichy-Thanjavur NH
- Adyar River Bridge - ECR
- And 40+ more bridges

**Flyovers:**
- Kathipara Flyover - Chennai's major junction
- Gemini Flyover - Anna Salai
- Maduravoyal Flyover
- Koyambedu Flyover
- And 40+ more flyovers

---

## Prediction Output

The system provides:

1. **Infrastructure Details**
   - Name, ID, Location, Type
   - Construction year and age
   - Current condition index

2. **Maintenance Prediction**
   - Days until maintenance required
   - Urgency level (Critical/High/Medium/Low)
   - Confidence score

3. **Recommendations**
   - Specific action items
   - Timeline for inspections
   - Budget planning guidance

4. **Risk Factors**
   - Top contributing factors
   - Feature importance scores

---

## API Endpoints

### Search Infrastructure
```
GET /search?q=Napier
```

### Get Infrastructure Details
```
GET /infrastructure/{bridge_id}
```

### Predict Maintenance
```
POST /predict
{
  "bridge_name": "Napier Bridge"
}
```

### List All Infrastructure
```
GET /list?limit=50&offset=0
```

### Statistics
```
GET /stats
```

---

## Model Performance

- **Algorithm**: Gradient Boosting Regressor
- **Features**: 12 engineered features
- **Training Data**: 90+ infrastructure records
- **Validation**: Cross-validation with time-based splits

**Key Features:**
- Construction year & age
- Current condition index
- Traffic volume (annual & daily)
- Maintenance history
- Environmental factors
- Material type & structural issues

---

## Development

### Train the Model
```bash
python train_enhanced.py
```

### Run Tests
```bash
pytest tests/
```

### Start Development API Server
```bash
python -m uvicorn api.app_enhanced:app --reload
```

---

## Examples

### Example 1: Quick Prediction
```bash
$ python interactive_predict.py
# Select 1 for Bridge
# Enter "Kathipara"
# View results
```

### Example 2: API Usage
```bash
# Search
curl "http://localhost:8000/search?q=Palar"

# Predict
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"bridge_id": "BR001"}'
```

---

## Documentation

- **[Interactive Prediction Guide](docs/INTERACTIVE_PREDICTION_GUIDE.md)** - Complete CLI usage guide
- **[API Documentation](http://localhost:8000/docs)** - Swagger UI (when API is running)
- **[HOW_TO_RUN.md](HOW_TO_RUN.md)** - Detailed setup instructions

---

## Requirements

- Python 3.7+
- pandas
- numpy
- scikit-learn
- joblib
- FastAPI (for API)
- uvicorn (for API)

---

## License

This project is for educational and governmental use in Tamil Nadu infrastructure management.

---

## Support

For issues or questions:
1. Check the [Interactive Prediction Guide](docs/INTERACTIVE_PREDICTION_GUIDE.md)
2. Review the API documentation at `/docs` endpoint
3. Examine the example scripts in the repository

---

## Changelog

### v2.0 (Latest)
- ✨ Added interactive CLI tool (`interactive_predict.py`)
- 🔍 Smart search by name or ID
- 📊 Enhanced prediction output with urgency levels
- 📖 Comprehensive documentation
- 🎯 User-friendly interface for non-technical users

### v1.0
- Initial release with API
- ML model training
- Basic prediction functionality

---

**Made with ❤️ for Tamil Nadu Infrastructure Management**
