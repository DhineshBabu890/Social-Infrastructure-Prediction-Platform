# CivicAI Component Guide

## Component Overview

All components follow a consistent design pattern with professional styling, proper alignment, and clean aesthetics.

## Navigation Component

### Purpose
Top navigation bar with logo and tab navigation

### Features
- Sticky positioning
- Logo with brand name
- Tab navigation with icons
- Active state highlighting
- Responsive design

### Usage
```tsx
<Navigation activeTab={activeTab} onTabChange={setActiveTab} />
```

### Props
- `activeTab`: Current active tab
- `onTabChange`: Callback when tab changes

### Styling
- Background: White
- Border: 1px gray-200 bottom border
- Height: 64px (h-16)
- Sticky: top-0 z-50

---

## Dashboard Component

### Purpose
System overview with key metrics and quick actions

### Features
- 4 metric cards (Assets, Images, Vision Service, Dataset)
- Quick action buttons
- System information panel
- Real-time status updates

### Usage
```tsx
<Dashboard onBridgeSelect={handleBridgeSelect} />
```

### Props
- `onBridgeSelect`: Callback when bridge is selected

### Sections
1. **Header**: Title and description
2. **Metrics Grid**: 4 cards with icons and values
3. **Quick Actions**: 3 action buttons
4. **System Info**: Platform details

### Styling
- Cards: White background, gray border, hover shadow
- Icons: Color-coded (blue, green, amber, purple)
- Grid: Responsive (1 col mobile → 4 col desktop)

---

## BridgeSearch Component

### Purpose
Search infrastructure by name or ID

### Features
- Search form with icon
- Results grid with urgency badges
- Condition metrics display
- Hover effects
- Empty state handling

### Usage
```tsx
<BridgeSearch onBridgeSelect={handleBridgeSelect} />
```

### Props
- `onBridgeSelect`: Callback when bridge is selected

### Sections
1. **Header**: Title and description
2. **Search Form**: Input field and search button
3. **Results**: Grid of bridge cards
4. **Empty State**: Message when no results

### Result Card Layout
- Bridge name and ID
- Urgency badge (color-coded)
- 4 metrics: Condition, Days, Age, Traffic

### Styling
- Search input: Gray border, blue focus ring
- Result cards: White background, hover shadow
- Urgency badges: Color-coded with icons

---

## ImageUpload Component

### Purpose
Upload and analyze infrastructure images

### Features
- Drag-and-drop upload
- Image preview
- Asset ID and notes fields
- Analysis results
- Condition scores with progress bars

### Usage
```tsx
<ImageUpload />
```

### Sections
1. **Upload Area**: Drag-and-drop or click to select
2. **Image Preview**: Shows selected image
3. **Form Fields**: Asset ID and inspection notes
4. **Results Panel**: Analysis results with scores

### Result Display
- Location (latitude, longitude, confidence)
- Condition scores:
  - Crack score (red progress bar)
  - Corrosion score (orange progress bar)
  - Spalling score (yellow progress bar)
  - Anomaly score (purple progress bar)

### Styling
- Upload area: Dashed border, gray background
- Progress bars: Color-coded by metric
- Results panel: White background, right sidebar

---

## CoordinateLookup Component

### Purpose
Find infrastructure by GPS coordinates

### Features
- Latitude/longitude input
- Search radius control
- Current location button
- Results grid with distance
- Location-based discovery

### Usage
```tsx
<CoordinateLookup onBridgeSelect={handleBridgeSelect} />
```

### Props
- `onBridgeSelect`: Callback when bridge is selected

### Sections
1. **Header**: Title and description
2. **Search Form**: Coordinate inputs and radius
3. **Results**: Grid of nearby infrastructure

### Result Card Layout
- Infrastructure name and ID
- Urgency level
- Distance, condition, status

### Styling
- Input fields: Gray border, blue focus ring
- Results: White background, hover effects
- Distance: Highlighted metric

---

## BridgeAnalysis Component

### Purpose
Detailed analysis of a specific bridge

### Features
- Bridge details and urgency alert
- Key metrics grid
- Prediction details with confidence
- Defect analysis
- Recommendations
- Trend indicators

### Usage
```tsx
<BridgeAnalysis bridgeId={selectedBridgeId} />
```

### Props
- `bridgeId`: ID of bridge to analyze

### Sections
1. **Header**: Bridge name and ID
2. **Urgency Alert**: Color-coded banner with days until maintenance
3. **Metrics Grid**: 4 key metrics (Condition, Age, Traffic, Last Inspection)
4. **Prediction Details**: Confidence score, uncertainty bounds, trend
5. **Defect Analysis**: Crack severity, corrosion level, anomalies
6. **Recommendations**: Actionable maintenance recommendations

### Styling
- Urgency banner: Color-coded background
- Metrics: Grid layout with icons
- Progress bars: Color-coded by metric
- Recommendations: Blue background with numbered list

---

## Styling Patterns

### Card Pattern
```tsx
<div className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow">
  {/* Content */}
</div>
```

### Button Pattern
```tsx
<button className="px-4 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors">
  Action
</button>
```

### Input Pattern
```tsx
<input
  type="text"
  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
/>
```

### Badge Pattern
```tsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium bg-red-50 text-red-700">
  <Icon size={14} /> Label
</span>
```

### Progress Bar Pattern
```tsx
<div className="w-full bg-gray-200 rounded-full h-2">
  <div
    className="bg-blue-600 h-2 rounded-full"
    style={{ width: `${percentage}%` }}
  />
</div>
```

---

## Responsive Breakpoints

### Mobile (< 640px)
- Single column layout
- Full-width cards
- Stacked navigation
- Larger touch targets

### Tablet (640px - 1024px)
- 2 column layout
- Adjusted spacing
- Horizontal navigation
- Optimized for touch

### Desktop (> 1024px)
- 3-4 column layout
- Full spacing
- Horizontal navigation
- Optimized for mouse

---

## Color Usage

### Primary Actions
- Background: Blue 600 (#0284c7)
- Text: White
- Hover: Blue 700 (#0369a1)

### Secondary Actions
- Background: Gray 100 (#f3f4f6)
- Text: Gray 900 (#111827)
- Hover: Gray 200 (#e5e7eb)

### Status Indicators
- Critical: Red 600 (#dc2626)
- High: Orange 600 (#ea580c)
- Medium: Yellow 600 (#ca8a04)
- Low: Green 600 (#16a34a)

### Backgrounds
- Primary: White (#ffffff)
- Secondary: Gray 50 (#f9fafb)
- Tertiary: Gray 100 (#f3f4f6)

### Text
- Primary: Gray 900 (#111827)
- Secondary: Gray 600 (#4b5563)
- Tertiary: Gray 500 (#6b7280)

---

## Typography

### Headings
- Page title: 30px bold (text-3xl font-bold)
- Section title: 18px semibold (text-lg font-semibold)
- Card title: 16px semibold (text-base font-semibold)

### Body Text
- Regular: 14px regular (text-sm)
- Small: 12px regular (text-xs)
- Label: 12px medium (text-xs font-medium)

### Font Family
System fonts for optimal performance and loading speed

---

## Spacing

### Padding
- Card padding: 24px (p-6)
- Button padding: 8px 16px (py-2 px-4)
- Input padding: 8px 16px (px-4 py-2)
- Container padding: 24px (px-6)

### Margins
- Section spacing: 32px (mb-8)
- Component spacing: 24px (gap-6)
- Tight spacing: 16px (gap-4)

### Gaps
- Grid gap: 24px (gap-6)
- Flex gap: 12px (gap-3)
- Tight gap: 8px (gap-2)

---

## Transitions

### Default Transition
```css
transition: all 0.2s ease;
```

### Specific Transitions
- Colors: `transition-colors`
- Shadows: `transition-shadow`
- All: `transition-all`

---

## Icons

### Icon Library
Lucide React - Modern, consistent icons

### Icon Sizes
- Small: 14px (inline badges)
- Regular: 18px (navigation, forms)
- Medium: 20px (section headers)
- Large: 24px (metric cards)
- Extra Large: 32px (empty states)

### Icon Colors
- Primary: Blue 600
- Secondary: Gray 600
- Status: Color-coded (red, orange, yellow, green)

---

## Accessibility

### Focus States
```css
outline: none;
ring: 2px;
ring-color: #0284c7;
```

### Contrast Ratios
- Text on white: WCAG AA compliant
- Status colors: Paired with icons
- Badges: Sufficient contrast

### Keyboard Navigation
- Tab order: Logical flow
- Focus visible: Always visible
- Skip links: Available

---

## Best Practices

1. **Consistency**: Use defined colors, spacing, and typography
2. **Hierarchy**: Clear visual hierarchy with size and weight
3. **Whitespace**: Generous spacing for breathing room
4. **Alignment**: Grid-based alignment for all elements
5. **Feedback**: Clear hover, focus, and active states
6. **Performance**: Minimal animations, optimized images
7. **Accessibility**: Proper contrast, keyboard navigation
8. **Responsiveness**: Mobile-first, tested on all devices

---

## Component Checklist

When creating new components, ensure:
- ✅ Consistent spacing and alignment
- ✅ Proper color usage (blue primary, grays, status colors)
- ✅ Clear typography hierarchy
- ✅ Responsive design
- ✅ Hover and focus states
- ✅ Loading states
- ✅ Error handling
- ✅ Empty states
- ✅ Accessibility compliance
- ✅ TypeScript types

---

**CivicAI Component Guide** - Professional UI Components
