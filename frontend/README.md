# Tamil Nadu Infrastructure Maintenance Prediction System - Frontend

A professional, clean web interface for predicting maintenance requirements for Tamil Nadu's infrastructure (roads, bridges, and highways).

## Design Features

### Visual Design
- **Black & White Theme**: Minimalist monochromatic color scheme with professional aesthetics
- **Soft Edges**: All components feature rounded corners (border-radius) for a modern, approachable look
- **Subtle Effects**: 
  - Smooth hover transitions on buttons and cards
  - Elegant box shadows for depth
  - Fade-in and slide-in animations
  - Progress bars with smooth transitions

### User Experience
- **Clean Layout**: Two-column responsive design
  - Left: Input form for infrastructure details
  - Right: Dynamic prediction results dashboard
- **Professional Typography**: Inter font family for clean, readable text
- **Intuitive Form**: Clear labels, placeholders, and validation
- **Real-time Feedback**: Loading states and error messages

## Features

### Input Form
- Bridge/Road Name
- Construction Year (1900-2026)
- Current Condition Index (0-100)
- Annual Traffic Volume
- Bridge Type (RCC, Steel, Composite, Prestressed)
- Material Type (Reinforced Concrete, Steel, Composite, Prestressed Concrete)
- Annual Rainfall (mm)

### Prediction Results
- **Days Until Maintenance**: Clear countdown with month conversion
- **Urgency Level**: Color-coded badges (Critical, High Priority, Medium Priority, Low Priority)
- **Confidence Score**: Model confidence percentage
- **Top Risk Factors**: Visual progress bars showing impact percentages
- **Recommendations**: Actionable maintenance suggestions

## Technology Stack

- **Framework**: Next.js 16 with TypeScript
- **Styling**: Custom CSS with design tokens
- **API Integration**: RESTful API calls to FastAPI backend
- **Responsive**: Mobile-friendly design

## Running the Frontend

### Prerequisites
- Node.js 20+ installed
- Backend server running on `http://localhost:8000`

### Installation & Start

```bash
cd frontend
npm install
npm run dev
```

The application will be available at `http://localhost:3000`

## API Integration

The frontend connects to the backend API at:
- **Endpoint**: `http://localhost:8000/predict`
- **Method**: POST
- **Content-Type**: application/json

### Request Payload
```json
{
  "bridge_name": "string",
  "construction_year": number,
  "current_condition_index": number,
  "annual_traffic_volume": number,
  "bridge_type": "string",
  "material_type": "string",
  "rainfall_annual_mm": number,
  "heavy_vehicle_percentage": number,
  "has_structural_issues": boolean,
  "days_since_last_maintenance": number
}
```

## Design Philosophy

This interface was designed to look **professional and human-crafted**, avoiding the generic appearance of AI-generated templates:

1. **Thoughtful Spacing**: Generous whitespace and consistent padding
2. **Custom Design System**: CSS variables for colors, spacing, and typography
3. **Smooth Interactions**: Subtle animations that enhance UX without being distracting
4. **Accessible**: High contrast ratios and clear visual hierarchy
5. **Professional**: Clean, minimalist design suitable for government infrastructure management

## File Structure

```
frontend/
├── app/
│   ├── globals.css          # Custom design system and utilities
│   ├── layout.tsx           # Root layout with metadata
│   └── page.tsx             # Main prediction interface
├── types/
│   └── api.ts              # TypeScript type definitions
└── package.json            # Dependencies and scripts
```

## Customization

### Colors
Edit CSS variables in `app/globals.css`:
```css
:root {
  --color-primary: #000000;
  --color-secondary: #ffffff;
  /* ... more color tokens */
}
```

### Animations
Adjust animation speeds in CSS variables:
```css
--transition-fast: 150ms;
--transition-base: 250ms;
--transition-slow: 350ms;
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Future Enhancements

- [ ] Batch prediction upload (CSV)
- [ ] Historical prediction tracking
- [ ] Interactive map visualization
- [ ] Export reports as PDF
- [ ] Dark mode toggle
- [ ] Multi-language support (Tamil, English)
