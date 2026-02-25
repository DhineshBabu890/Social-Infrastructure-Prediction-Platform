# CivicAI - Infrastructure Maintenance Prediction System

## Project Summary

**CivicAI** is an AI-powered infrastructure maintenance prediction platform designed for Tamil Nadu's government to predict when bridges, roads, and highways need maintenance. The system combines machine learning with computer vision to analyze infrastructure condition and forecast maintenance requirements, helping optimize maintenance budgets and prevent infrastructure failures.

## Core Concept

The platform uses a **multi-modal learning approach** that fuses:
- **Tabular Data**: Age, traffic volume, condition metrics, material type
- **Image Analysis**: Computer vision to detect cracks, corrosion, spalling, and anomalies
- **ML Models**: Gradient Boosting, FT-Transformer, and Multi-Modal Transformers

This combination provides accurate, data-driven maintenance predictions with confidence scores and uncertainty bounds.

## System Architecture

### Frontend (Next.js + React + TypeScript)
- **Modern, professional UI** with clean design
- **Responsive design** for desktop, tablet, and mobile
- **5 main features**: Dashboard, Search, Upload, Location Lookup, Analysis
- **Real-time system monitoring** with health metrics

### Backend (FastAPI + Python)
- **20+ REST API endpoints** for predictions and data management
- **Vision service** for image analysis and defect detection
- **Continuous learning** with automatic retraining
- **Coordinate-based lookup** for field inspections
- **Dataset auto-update** from inspection findings

### ML Models
- **Gradient Boosting Regressor**: Primary prediction model
- **FT-Transformer**: Advanced tabular feature learning
- **Multi-Modal Transformer**: Combines tabular + image features
- **Vision Encoder**: Extracts condition scores from images

## Key Features

### 1. Dashboard
- System status overview with 4 key metrics
- Infrastructure assets count
- Images processed
- Vision service status
- Dataset status
- Quick action buttons

### 2. Infrastructure Search
- Search by name or ID
- Results with urgency badges (Critical/High/Medium/Low)
- Condition index, days until maintenance, age, traffic volume
- Click to view detailed analysis

### 3. Image Upload & Analysis
- Drag-and-drop image upload
- Automatic EXIF GPS extraction
- Condition scoring:
  - Crack score
  - Corrosion score
  - Spalling score
  - Anomaly score
- Optional asset ID and inspection notes
- Auto-updates dataset with findings

### 4. Location-Based Discovery
- GPS-based infrastructure discovery
- Enter latitude/longitude and search radius
- "Use Current Location" for mobile field inspections
- Returns nearby bridges with distance and condition
- Useful for field teams discovering infrastructure

### 5. Detailed Bridge Analysis
- Current status (condition index, age, traffic, last inspection)
- Defect analysis (crack severity, corrosion, anomalies)
- Maintenance prediction with confidence score
- Uncertainty bounds (lower/upper estimates)
- Historical inspection records with trends
- Actionable recommendations
- Trend analysis (improving/declining)

## Data & Models

### Dataset
- **90+ infrastructure assets** across Tamil Nadu
- **Chennai city bridges**: 5 records
- **Tamil Nadu highway bridges**: 85+ records

### Features Used
- Construction year & infrastructure age
- Current condition index (0-100)
- Annual traffic volume
- Days since last maintenance
- Material type (RCC, Steel, Composite, Prestressed)
- Bridge type
- Annual rainfall
- Heavy vehicle percentage
- Structural issues flag

### Prediction Output
- Days until maintenance required
- Urgency level (Critical/High/Medium/Low)
- Confidence score (0-1)
- Uncertainty bounds (lower/upper)
- Risk factors breakdown
- Actionable recommendations

## User Workflows

### Workflow 1: Quick Prediction (Desktop)
1. Open Dashboard to see system status
2. Click "Search Infrastructure" tab
3. Search for bridge name (e.g., "Napier")
4. Click result to view detailed analysis
5. See prediction: "45 days until maintenance" with urgency level

### Workflow 2: Field Inspection (Mobile)
1. Inspector takes photo of bridge
2. Opens "Image Upload" tab
3. Uploads photo (EXIF GPS auto-extracted)
4. System analyzes image for defects
5. Dataset auto-updates with findings
6. Inspector adds notes and asset ID

### Workflow 3: Location-Based Discovery
1. Inspector has GPS coordinates from field
2. Opens "Coordinate Lookup" tab
3. Enters coordinates or clicks "Use Current Location"
4. System finds all bridges within 5km radius
5. Shows each with distance, condition, and urgency
6. Clicks to view full analysis

### Workflow 4: Detailed Asset Analysis
1. Select any bridge from search/lookup
2. "Bridge Analysis" tab shows:
   - Current condition metrics
   - Defect breakdown
   - ML prediction with confidence bounds
   - Historical inspection trends
   - Specific maintenance recommendations
3. Update data from inspection findings

### Workflow 5: Continuous Improvement
1. System ingests images from field inspections
2. Vision service extracts condition scores
3. Dataset auto-updates with new data
4. Retraining orchestrator periodically retrains models
5. Predictions improve over time with more data

## Technology Stack

### Frontend
- **Next.js 16**: React framework with SSR
- **React 19**: UI library
- **TypeScript**: Type safety
- **Tailwind CSS 4**: Utility-first CSS
- **Lucide React**: Icon library

### Backend
- **FastAPI**: Modern Python web framework
- **Python 3.10+**: Core language
- **pandas**: Data manipulation
- **scikit-learn**: ML models
- **joblib**: Model serialization
- **PIL/OpenCV**: Image processing

### Infrastructure
- **CORS-enabled**: Cross-origin requests
- **Logging**: File and console logging
- **RESTful API**: Standard HTTP methods

## API Endpoints

### Image Processing
- `POST /upload-image` - Upload and analyze infrastructure photos
- `GET /image-stats` - Statistics on processed images

### Predictions
- `POST /predict-multimodal` - Multi-modal prediction
- `GET /bridge/{bridge_id}/analysis` - Comprehensive analysis

### Continuous Learning
- `POST /trigger-retraining` - Manual retraining
- `GET /retraining-stats` - Retraining history

### Location & Data
- `POST /lookup-by-coordinates` - Find bridges by GPS
- `POST /bridge/{bridge_id}/update` - Update bridge data
- `POST /bridge/register-new` - Register new infrastructure
- `GET /bridge/{bridge_id}/history` - Historical records

### System
- `GET /health` - Health check
- `GET /system-status` - Comprehensive status
- `GET /search` - Legacy search

## Frontend Redesign - Professional & Clean UI

### Design Principles
✓ **Clean white background** with minimal color usage
✓ **Blue accent color** (#0284c7) for primary actions
✓ **Gray neutrals** for text and borders
✓ **Status colors only** for urgency/alerts (red, orange, yellow, green)
✓ **Proper alignment** with consistent spacing
✓ **Professional typography** with clear hierarchy
✓ **Responsive design** for all devices
✓ **Smooth transitions** and hover effects

### Color Palette
- **Primary**: Blue 600 (#0284c7)
- **Neutrals**: White, Gray 50-900
- **Status**: Red (Critical), Orange (High), Yellow (Medium), Green (Low)
- **Accents**: Purple for anomalies

### Component Design
- **Cards**: White background, gray border, hover shadow
- **Buttons**: Blue primary, gray secondary
- **Forms**: Clean inputs with focus ring
- **Badges**: Compact, color-coded
- **Progress bars**: Smooth, color-coded

### Layout
- **Max-width container** for optimal readability
- **Grid-based design** responsive to all devices
- **Consistent spacing** with 6px base unit
- **Proper alignment** of all elements
- **Sticky navigation** for easy access

## Installation & Setup

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Backend
```bash
cd backend/infra_prediction
pip install -r requirements.txt
python api/app_multimodal.py
```

## Project Structure

```
├── backend/
│   └── infra_prediction/
│       ├── api/
│       │   └── app_multimodal.py      # FastAPI application
│       ├── src/
│       │   ├── multimodal_model.py    # ML models
│       │   ├── vision_service.py      # Image analysis
│       │   ├── dataset_updater.py     # Data management
│       │   └── retraining_orchestrator.py
│       ├── data/
│       ├── models/
│       ├── notebooks/
│       └── requirements.txt
│
└── frontend/
    ├── app/
    │   ├── page.tsx                   # Main page
    │   ├── layout.tsx                 # Root layout
    │   └── globals.css                # Global styles
    ├── components/
    │   ├── Navigation.tsx             # Top navigation
    │   ├── Dashboard.tsx              # System overview
    │   ├── BridgeSearch.tsx           # Search feature
    │   ├── ImageUpload.tsx            # Image upload
    │   ├── CoordinateLookup.tsx       # Location search
    │   └── BridgeAnalysis.tsx         # Detailed analysis
    ├── tailwind.config.ts             # Tailwind config
    ├── package.json
    └── tsconfig.json
```

## Key Achievements

✓ **AI-powered predictions** with 12+ engineered features
✓ **Multi-modal learning** combining tabular + image data
✓ **Continuous learning** with automatic retraining
✓ **Field-friendly workflows** for mobile inspections
✓ **Professional UI** with clean, modern design
✓ **Responsive design** for all devices
✓ **Real-time monitoring** with system health metrics
✓ **Comprehensive analysis** with confidence bounds
✓ **Actionable recommendations** for maintenance teams

## Future Enhancements

- Dark mode support
- Advanced filtering and sorting
- Export/reporting features
- Real-time notifications
- Mobile app version
- Advanced analytics dashboard
- Historical data visualization
- Predictive trend charts
- Integration with maintenance scheduling systems
- Multi-language support

## Team & Support

For questions or support regarding the CivicAI platform, please refer to:
- Backend documentation: `backend/infra_prediction/README.md`
- Frontend design system: `frontend/DESIGN_SYSTEM.md`
- Redesign notes: `frontend/REDESIGN_NOTES.md`

---

**CivicAI v2.0** - Adaptive, Perception-Aware Infrastructure Prediction System
