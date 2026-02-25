# CivicAI Setup Guide

## Quick Start

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.10+ (for backend)
- npm or yarn (for frontend package management)
- pip (for Python packages)

## Frontend Setup

### 1. Install Dependencies
```bash
cd frontend
npm install
```

This will install:
- Next.js 16
- React 19
- TypeScript
- Tailwind CSS 4
- Lucide React (icons)

### 2. Run Development Server
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

### 3. Build for Production
```bash
npm run build
npm start
```

## Backend Setup

### 1. Install Dependencies
```bash
cd backend/infra_prediction
pip install -r requirements.txt
```

### 2. Run API Server
```bash
python api/app_multimodal.py
```

The backend API will be available at `http://localhost:8000`

### 3. API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI)

## Environment Configuration

### Frontend
No environment variables required for basic setup. The frontend connects to:
- Backend API: `http://localhost:8000`

### Backend
The backend uses default configuration. For production, consider:
- Setting `CORS_ORIGINS` for allowed domains
- Configuring logging levels
- Setting up database connections if needed

## Verification

### Frontend Health Check
1. Open `http://localhost:3000`
2. You should see the CivicAI dashboard
3. Navigation tabs should be visible
4. System metrics should display

### Backend Health Check
1. Open `http://localhost:8000/health`
2. You should see a health status response
3. Open `http://localhost:8000/system-status` for detailed status

## Common Issues

### Issue: "Cannot find module 'lucide-react'"
**Solution**: Run `npm install` in the frontend directory

### Issue: Backend API not responding
**Solution**: 
1. Ensure backend is running on port 8000
2. Check CORS configuration
3. Verify API endpoints are accessible

### Issue: Images not uploading
**Solution**:
1. Check backend is running
2. Verify file size limits
3. Check browser console for errors

## Development Workflow

### Frontend Development
```bash
cd frontend
npm run dev
```
- Hot reload enabled
- Changes reflect immediately
- TypeScript errors shown in terminal

### Backend Development
```bash
cd backend/infra_prediction
python api/app_multimodal.py
```
- API auto-reloads on file changes (if using uvicorn with --reload)
- Check logs for errors

## Project Structure

```
CivicAI/
├── frontend/                    # Next.js frontend
│   ├── app/                    # App directory
│   ├── components/             # React components
│   ├── package.json
│   └── tailwind.config.ts
│
├── backend/                    # Python backend
│   └── infra_prediction/
│       ├── api/               # FastAPI app
│       ├── src/               # ML models & services
│       ├── data/              # Datasets
│       ├── models/            # Trained models
│       └── requirements.txt
│
├── PROJECT_OVERVIEW.md        # Project documentation
└── SETUP_GUIDE.md            # This file
```

## Key Files

### Frontend
- `frontend/app/page.tsx` - Main application page
- `frontend/components/Navigation.tsx` - Top navigation
- `frontend/components/Dashboard.tsx` - System overview
- `frontend/components/BridgeSearch.tsx` - Search feature
- `frontend/components/ImageUpload.tsx` - Image upload
- `frontend/components/CoordinateLookup.tsx` - Location search
- `frontend/components/BridgeAnalysis.tsx` - Detailed analysis

### Backend
- `backend/infra_prediction/api/app_multimodal.py` - FastAPI application
- `backend/infra_prediction/src/multimodal_model.py` - ML models
- `backend/infra_prediction/src/vision_service.py` - Image analysis
- `backend/infra_prediction/src/dataset_updater.py` - Data management

## API Endpoints

### System
- `GET /health` - Health check
- `GET /system-status` - System status

### Search
- `GET /search?query=...` - Search infrastructure

### Predictions
- `POST /predict-multimodal` - Multi-modal prediction
- `GET /bridge/{bridge_id}/analysis` - Bridge analysis

### Images
- `POST /upload-image` - Upload and analyze image
- `GET /image-stats` - Image statistics

### Location
- `POST /lookup-by-coordinates` - Find by GPS coordinates

### Bridge Management
- `GET /bridge/{bridge_id}/history` - Historical records
- `POST /bridge/{bridge_id}/update` - Update bridge data
- `POST /bridge/register-new` - Register new infrastructure

### Retraining
- `POST /trigger-retraining` - Trigger model retraining
- `GET /retraining-stats` - Retraining statistics

## Testing

### Frontend Testing
```bash
cd frontend
npm run lint
```

### Backend Testing
```bash
cd backend/infra_prediction
pytest
```

## Deployment

### Frontend Deployment (Vercel)
```bash
cd frontend
npm run build
# Deploy to Vercel
```

### Backend Deployment
```bash
cd backend/infra_prediction
# Use gunicorn or uvicorn for production
uvicorn api.app_multimodal:app --host 0.0.0.0 --port 8000
```

## Documentation

- **Project Overview**: `PROJECT_OVERVIEW.md`
- **Design System**: `frontend/DESIGN_SYSTEM.md`
- **Redesign Notes**: `frontend/REDESIGN_NOTES.md`
- **Backend README**: `backend/infra_prediction/README.md`

## Support

For issues or questions:
1. Check the documentation files
2. Review API documentation at `/docs`
3. Check browser console for frontend errors
4. Check terminal logs for backend errors

## Next Steps

1. ✓ Install dependencies
2. ✓ Start backend server
3. ✓ Start frontend server
4. ✓ Open http://localhost:3000
5. ✓ Explore the dashboard
6. ✓ Try searching for infrastructure
7. ✓ Upload test images
8. ✓ View detailed analysis

---

**CivicAI v2.0** - Infrastructure Maintenance Prediction System
