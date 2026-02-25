# CivicAI - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Frontend Dependencies
```bash
cd frontend
npm install
```

### Step 2: Start Backend Server
```bash
cd backend/infra_prediction
python api/app_multimodal.py
```

### Step 3: Start Frontend Server
```bash
cd frontend
npm run dev
```

### Step 4: Open Application
```
http://localhost:3000
```

### Step 5: Explore Features
- Dashboard: View system metrics
- Search: Find infrastructure by name
- Upload: Analyze infrastructure images
- Location: Discover nearby infrastructure
- Analysis: View detailed predictions

---

## 📁 Project Structure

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
    ├── PROJECT_OVERVIEW.md     # Complete overview
    ├── SETUP_GUIDE.md          # Setup instructions
    ├── DESIGN_SYSTEM.md        # Design specs
    ├── COMPONENT_GUIDE.md      # Component docs
    ├── REDESIGN_NOTES.md       # Redesign details
    └── QUICK_START.md          # This file
```

---

## 🎨 Design Highlights

### Color Palette
- **Primary**: Blue (#0284c7)
- **Background**: White
- **Text**: Gray (900)
- **Borders**: Gray (200)
- **Status**: Red, Orange, Yellow, Green

### Key Features
✅ Professional, clean design
✅ Minimal color usage
✅ Proper spacing and alignment
✅ Responsive design
✅ Smooth transitions
✅ Accessibility compliant

---

## 📱 Features

### Dashboard
- System metrics overview
- Quick action buttons
- System information

### Search
- Find infrastructure by name/ID
- View urgency levels
- Click to analyze

### Image Upload
- Drag-and-drop upload
- Automatic GPS extraction
- Condition scoring
- Dataset auto-update

### Location Lookup
- GPS-based discovery
- Search by coordinates
- Find nearby infrastructure
- Current location button

### Bridge Analysis
- Comprehensive details
- Prediction with confidence
- Defect analysis
- Recommendations
- Trend analysis

---

## 🔧 Technology Stack

### Frontend
- Next.js 16
- React 19
- TypeScript
- Tailwind CSS 4
- Lucide React

### Backend
- FastAPI
- Python 3.10+
- scikit-learn
- pandas

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| PROJECT_OVERVIEW.md | Complete project description |
| SETUP_GUIDE.md | Installation and setup |
| DESIGN_SYSTEM.md | Design specifications |
| COMPONENT_GUIDE.md | Component documentation |
| REDESIGN_NOTES.md | Redesign details |
| IMPLEMENTATION_CHECKLIST.md | Completion checklist |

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

## 📊 API Endpoints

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

## 🎯 Common Tasks

### Search for Infrastructure
1. Click "Search" tab
2. Enter bridge name
3. Click "Search"
4. Click result to analyze

### Upload Image
1. Click "Upload" tab
2. Drag image or click to select
3. Add optional asset ID and notes
4. Click "Upload & Analyze"

### Find by Location
1. Click "Location" tab
2. Enter coordinates or click "Use Current Location"
3. Set search radius
4. Click "Search"

### View Analysis
1. Search or find infrastructure
2. Click on result
3. View detailed analysis
4. Check predictions and recommendations

---

## ✨ What's New

### Redesigned UI
✅ Professional, clean appearance
✅ Minimal color palette
✅ Proper spacing and alignment
✅ Responsive design
✅ Smooth transitions

### Maintained Features
✅ All core functionality
✅ All API endpoints
✅ All user workflows
✅ All data processing

---

## 🚀 Deployment

### Frontend (Vercel)
```bash
cd frontend
npm run build
# Deploy to Vercel
```

### Backend (Production)
```bash
cd backend/infra_prediction
uvicorn api.app_multimodal:app --host 0.0.0.0 --port 8000
```

---

## 📞 Support

For issues or questions:
1. Check documentation files
2. Review API docs at `/docs`
3. Check browser console
4. Check terminal logs

---

## 🎉 You're Ready!

Your CivicAI infrastructure prediction system is ready to use.

**Next Steps:**
1. Install dependencies
2. Start backend server
3. Start frontend server
4. Open http://localhost:3000
5. Explore the features

---

**CivicAI v2.0** - Professional Infrastructure Maintenance Prediction System
