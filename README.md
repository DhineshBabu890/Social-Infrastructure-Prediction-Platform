# CivicAI - Infrastructure Maintenance Prediction System

## 🎉 Welcome to CivicAI v2.0

CivicAI is an **AI-powered infrastructure maintenance prediction platform** designed for Tamil Nadu's government to predict when bridges, roads, and highways need maintenance. The system combines machine learning with computer vision to analyze infrastructure condition and forecast maintenance requirements.

**Latest Update**: Complete frontend redesign with professional, clean UI (February 2026)

---

## 🚀 Quick Start

### Get Started in 5 Minutes

```bash
# 1. Install frontend dependencies
cd frontend
npm install

# 2. Start backend server
cd backend/infra_prediction
python api/app_multimodal.py

# 3. Start frontend server
cd frontend
npm run dev

# 4. Open application
# http://localhost:3000
```

See [QUICK_START.md](QUICK_START.md) for detailed instructions.

---

## 📚 Documentation

### Getting Started
- **[QUICK_START.md](QUICK_START.md)** - 5-minute quick start guide
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete installation and setup
- **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** - Complete project description

### Design & Development
- **[DESIGN_SYSTEM.md](frontend/DESIGN_SYSTEM.md)** - Design specifications
- **[COMPONENT_GUIDE.md](frontend/COMPONENT_GUIDE.md)** - Component documentation
- **[REDESIGN_NOTES.md](frontend/REDESIGN_NOTES.md)** - Redesign details

### Project Information
- **[REDESIGN_SUMMARY.md](REDESIGN_SUMMARY.md)** - Redesign overview
- **[DESIGN_TRANSFORMATION.md](DESIGN_TRANSFORMATION.md)** - Before/after comparison
- **[COMPLETION_REPORT.md](COMPLETION_REPORT.md)** - Project completion report
- **[IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md)** - Completion checklist

---

## ✨ Key Features

### Dashboard
- System status overview with 4 key metrics
- Infrastructure assets count
- Images processed
- Vision service status
- Dataset status

### Search Infrastructure
- Search by name or ID
- View urgency levels (Critical/High/Medium/Low)
- Condition metrics display
- Click to view detailed analysis

### Image Upload & Analysis
- Drag-and-drop image upload
- Automatic EXIF GPS extraction
- Condition scoring (cracks, corrosion, spalling, anomalies)
- Auto-updates dataset with findings

### Location-Based Discovery
- GPS-based infrastructure discovery
- Search by coordinates and radius
- "Use Current Location" for mobile field inspections
- Find nearby infrastructure

### Detailed Bridge Analysis
- Comprehensive bridge details
- Maintenance prediction with confidence scores
- Defect analysis (crack severity, corrosion, anomalies)
- Actionable recommendations
- Trend analysis (improving/declining)

---

## 🎨 Design Highlights

### Professional, Clean UI
✅ Clean white background
✅ Minimal color palette (blue + grays)
✅ Proper spacing and alignment
✅ Professional typography
✅ No visual clutter

### Responsive Design
✅ Mobile-friendly (< 640px)
✅ Tablet optimized (640px - 1024px)
✅ Desktop optimized (> 1024px)
✅ Touch-friendly interface

### Accessibility
✅ WCAG AA compliant
✅ Proper contrast ratios
✅ Keyboard navigation
✅ Focus states
✅ Icon + text labels

---

## 🏗️ Project Structure

```
CivicAI/
├── frontend/                    # Next.js frontend (redesigned)
│   ├── app/
│   │   ├── page.tsx            # Main page
│   │   ├── layout.tsx          # Root layout
│   │   └── globals.css         # Global styles
│   ├── components/             # React components
│   │   ├── Navigation.tsx      # Top navigation
│   │   ├── Dashboard.tsx       # System overview
│   │   ├── BridgeSearch.tsx    # Search feature
│   │   ├── ImageUpload.tsx     # Image upload
│   │   ├── CoordinateLookup.tsx # Location search
│   │   └── BridgeAnalysis.tsx  # Detailed analysis
│   ├── tailwind.config.ts      # Tailwind config
│   └── package.json
│
├── backend/                    # Python backend
│   └── infra_prediction/
│       ├── api/
│       │   └── app_multimodal.py
│       ├── src/
│       ├── data/
│       └── requirements.txt
│
└── Documentation/
    ├── README.md               # This file
    ├── QUICK_START.md          # Quick start guide
    ├── SETUP_GUIDE.md          # Setup instructions
    ├── PROJECT_OVERVIEW.md     # Project overview
    ├── DESIGN_SYSTEM.md        # Design specifications
    ├── COMPONENT_GUIDE.md      # Component docs
    ├── REDESIGN_NOTES.md       # Redesign details
    ├── REDESIGN_SUMMARY.md     # Redesign summary
    ├── DESIGN_TRANSFORMATION.md # Before/after
    ├── COMPLETION_REPORT.md    # Completion report
    └── IMPLEMENTATION_CHECKLIST.md # Checklist
```

---

## 🛠️ Technology Stack

### Frontend
- **Next.js 16** - React framework with SSR
- **React 19** - UI library
- **TypeScript** - Type safety
- **Tailwind CSS 4** - Utility-first CSS
- **Lucide React** - Icon library

### Backend
- **FastAPI** - Modern Python web framework
- **Python 3.10+** - Core language
- **scikit-learn** - ML models
- **pandas** - Data manipulation
- **PIL/OpenCV** - Image processing

---

## 📊 System Architecture

### Frontend
- Tab-based navigation
- Component-based architecture
- Real-time system monitoring
- Responsive design

### Backend
- 20+ REST API endpoints
- Multi-modal ML models
- Vision service for image analysis
- Continuous learning with auto-retraining
- Coordinate-based lookup

### ML Models
- Gradient Boosting Regressor
- FT-Transformer
- Multi-Modal Transformer
- Vision Encoder

---

## 🎯 User Workflows

### Workflow 1: Quick Prediction
1. Open Dashboard
2. Search for infrastructure
3. View detailed analysis
4. See maintenance prediction

### Workflow 2: Field Inspection
1. Take photo of infrastructure
2. Upload image
3. System analyzes defects
4. Dataset auto-updates

### Workflow 3: Location-Based Discovery
1. Enter GPS coordinates
2. Search nearby infrastructure
3. View results with distance
4. Click to analyze

### Workflow 4: Detailed Analysis
1. Select infrastructure
2. View comprehensive details
3. Check predictions and recommendations
4. Update data from inspection

---

## 🚀 Deployment

### Frontend
```bash
cd frontend
npm run build
# Deploy to Vercel or similar
```

### Backend
```bash
cd backend/infra_prediction
uvicorn api.app_multimodal:app --host 0.0.0.0 --port 8000
```

---

## 📱 API Endpoints

### System
- `GET /health` - Health check
- `GET /system-status` - System status

### Search
- `GET /search?query=...` - Search infrastructure

### Predictions
- `POST /predict-multimodal` - Multi-modal prediction
- `GET /bridge/{bridge_id}/analysis` - Bridge analysis

### Images
- `POST /upload-image` - Upload and analyze
- `GET /image-stats` - Image statistics

### Location
- `POST /lookup-by-coordinates` - Find by GPS

### Bridge Management
- `GET /bridge/{bridge_id}/history` - Historical records
- `POST /bridge/{bridge_id}/update` - Update data
- `POST /bridge/register-new` - Register new

### Retraining
- `POST /trigger-retraining` - Trigger retraining
- `GET /retraining-stats` - Retraining stats

---

## 🎨 Design System

### Color Palette
- **Primary**: Blue 600 (#0284c7)
- **Background**: White (#ffffff)
- **Text**: Gray 900 (#111827)
- **Borders**: Gray 200 (#e5e7eb)
- **Status**: Red, Orange, Yellow, Green

### Typography
- **Page Titles**: 30px bold
- **Section Titles**: 18px semibold
- **Body Text**: 14px regular
- **Labels**: 12px medium

### Spacing
- **Base Unit**: 4px
- **Small Gap**: 8px
- **Regular Gap**: 12px
- **Large Gap**: 24px

---

## ✅ What's New in v2.0

### Frontend Redesign
✅ Professional, clean design
✅ Minimal color palette
✅ Proper spacing and alignment
✅ Responsive design
✅ Accessibility compliant
✅ Comprehensive documentation

### Maintained Features
✅ All core functionality
✅ All API endpoints
✅ All user workflows
✅ All data processing

---

## 🐛 Troubleshooting

### Frontend not loading?
1. Check if backend is running on port 8000
2. Run `npm install` in frontend directory
3. Clear browser cache
4. Check browser console for errors

### Backend not responding?
1. Ensure Python 3.10+ is installed
2. Run `pip install -r requirements.txt`
3. Check if port 8000 is available
4. Check terminal for error messages

### Images not uploading?
1. Check backend is running
2. Verify file size limits
3. Check browser console for errors
4. Ensure CORS is configured

---

## 📞 Support

For issues or questions:
1. Check the documentation files
2. Review API documentation at `/docs`
3. Check browser console for frontend errors
4. Check terminal logs for backend errors

---

## 📈 Future Enhancements

- Dark mode support
- Advanced filtering options
- Export/reporting features
- Real-time notifications
- Mobile app version
- Advanced analytics dashboard
- Historical data visualization
- Predictive trend charts
- Integration with maintenance scheduling
- Multi-language support

---

## 📄 License

This project is part of the Tamil Nadu Infrastructure Maintenance Prediction System.

---

## 🎉 Get Started Now

1. **Read**: [QUICK_START.md](QUICK_START.md)
2. **Install**: `npm install` in frontend directory
3. **Run**: `npm run dev` to start development server
4. **Explore**: Open http://localhost:3000

---

## 📚 Documentation Index

| Document | Purpose |
|----------|---------|
| [QUICK_START.md](QUICK_START.md) | 5-minute quick start |
| [SETUP_GUIDE.md](SETUP_GUIDE.md) | Complete setup |
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Project description |
| [DESIGN_SYSTEM.md](frontend/DESIGN_SYSTEM.md) | Design specs |
| [COMPONENT_GUIDE.md](frontend/COMPONENT_GUIDE.md) | Component docs |
| [REDESIGN_NOTES.md](frontend/REDESIGN_NOTES.md) | Redesign details |
| [REDESIGN_SUMMARY.md](REDESIGN_SUMMARY.md) | Redesign summary |
| [DESIGN_TRANSFORMATION.md](DESIGN_TRANSFORMATION.md) | Before/after |
| [COMPLETION_REPORT.md](COMPLETION_REPORT.md) | Completion report |
| [IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md) | Checklist |

---

**CivicAI v2.0** - Professional Infrastructure Maintenance Prediction System

*Adaptive, Perception-Aware Infrastructure Intelligence Platform*
