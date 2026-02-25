# CivicAI Design System

## Color Palette

### Primary Colors
- **Blue 600**: `#0284c7` - Primary action, active states
- **Blue 50**: `#f0f9ff` - Light backgrounds, hover states

### Neutral Colors
- **White**: `#ffffff` - Backgrounds
- **Gray 50**: `#f9fafb` - Subtle backgrounds
- **Gray 100**: `#f3f4f6` - Input backgrounds
- **Gray 200**: `#e5e7eb` - Borders
- **Gray 600**: `#4b5563` - Secondary text
- **Gray 900**: `#111827` - Primary text

### Status Colors
- **Red 600**: `#dc2626` - Critical/Error
- **Orange 600**: `#ea580c` - High/Warning
- **Yellow 600**: `#ca8a04` - Medium/Caution
- **Green 600**: `#16a34a` - Low/Success
- **Purple 600**: `#9333ea` - Anomalies

## Typography

### Font Family
```
-apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto", "Oxygen",
"Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif
```

### Font Sizes & Weights
| Usage | Size | Weight | Class |
|-------|------|--------|-------|
| Page Title | 30px | Bold (700) | text-3xl font-bold |
| Section Title | 18px | Semibold (600) | text-lg font-semibold |
| Card Title | 16px | Semibold (600) | text-base font-semibold |
| Body Text | 14px | Regular (400) | text-sm |
| Small Text | 12px | Regular (400) | text-xs |
| Label | 12px | Medium (500) | text-xs font-medium |
| Button | 14px | Medium (500) | text-sm font-medium |

## Spacing System

Base unit: 4px (Tailwind default)

| Size | Value | Usage |
|------|-------|-------|
| xs | 2px | Minimal spacing |
| sm | 4px | Tight spacing |
| 1 | 4px | Padding/margin |
| 2 | 8px | Small gaps |
| 3 | 12px | Component spacing |
| 4 | 16px | Section spacing |
| 6 | 24px | Large gaps |
| 8 | 32px | Major sections |

## Component Specifications

### Cards
```
Background: white
Border: 1px solid #e5e7eb (gray-200)
Border Radius: 8px (rounded-lg)
Padding: 24px (p-6)
Hover: shadow-md, border-blue-300
Transition: all 0.2s ease
```

### Buttons

#### Primary Button
```
Background: #0284c7 (blue-600)
Text: white, 14px, medium
Padding: 8px 16px (py-2 px-4)
Border Radius: 6px (rounded-lg)
Hover: #0369a1 (blue-700)
Disabled: opacity-50
```

#### Secondary Button
```
Background: #f3f4f6 (gray-100)
Text: #111827 (gray-900), 14px, medium
Padding: 8px 16px (py-2 px-4)
Border Radius: 6px (rounded-lg)
Hover: #e5e7eb (gray-200)
```

### Input Fields
```
Background: white
Border: 1px solid #d1d5db (gray-300)
Border Radius: 6px (rounded-lg)
Padding: 8px 16px (px-4 py-2)
Focus: ring-2 ring-blue-500, border-transparent
Font: 14px, regular
```

### Badges
```
Padding: 4px 12px (px-3 py-1)
Border Radius: 9999px (rounded-full)
Font: 12px, medium
Display: inline-flex with gap-1
```

### Progress Bars
```
Background: #e5e7eb (gray-200)
Height: 8px (h-2)
Border Radius: 9999px (rounded-full)
Fill: Color-coded by metric
```

## Layout Grid

### Container
```
Max Width: 80rem (7xl)
Horizontal Padding: 24px (px-6)
Vertical Padding: 32px (py-8)
```

### Responsive Breakpoints
| Device | Width | Columns |
|--------|-------|---------|
| Mobile | < 640px | 1 |
| Tablet | 640px - 1024px | 2 |
| Desktop | > 1024px | 3-4 |

### Grid Gaps
```
Default: 24px (gap-6)
Compact: 16px (gap-4)
Tight: 8px (gap-2)
```

## Shadows

### Hover Shadow
```
box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
            0 2px 4px -1px rgba(0, 0, 0, 0.06)
Class: shadow-md
```

## Transitions

### Default Transition
```
transition: all 0.2s ease
```

### Specific Transitions
- Colors: `transition-colors`
- Shadows: `transition-shadow`
- All: `transition-all`

## Icon System

### Icon Library
Lucide React - Modern, consistent icons

### Icon Sizes
| Size | Usage |
|------|-------|
| 16px | Small inline icons |
| 18px | Navigation, badges |
| 20px | Form icons |
| 24px | Section headers |
| 32px | Empty states |
| 40px | Large displays |

## Accessibility

### Color Contrast
- Text on white: WCAG AA compliant
- Status colors: Paired with icons for clarity
- Focus states: 2px ring with blue-500

### Focus States
```
outline: none
ring: 2px
ring-color: #0284c7 (blue-500)
ring-offset: 0
```

### Keyboard Navigation
- Tab order: Logical flow
- Focus visible: Always visible
- Skip links: Available

## Responsive Design

### Mobile First Approach
```
Base styles: Mobile (< 640px)
md: 640px and up (tablet)
lg: 1024px and up (desktop)
```

### Responsive Classes
```
grid-cols-1 md:grid-cols-2 lg:grid-cols-4
px-4 md:px-6
text-sm md:text-base
```

## Dark Mode (Future)

Reserved for future implementation:
- Dark backgrounds: #0f172a
- Dark cards: #1e293b
- Dark text: #f1f5f9
- Accent: #3b82f6 (lighter blue)

## Animation Guidelines

### Smooth Transitions
- Duration: 200ms (0.2s)
- Easing: ease (cubic-bezier(0.25, 0.46, 0.45, 0.94))
- Properties: colors, shadows, transforms

### Loading States
- Spinner: Rotating animation
- Duration: 1s
- Color: Blue 600

### Hover Effects
- Subtle shadow increase
- Border color change
- Background color shift
- Cursor pointer

## Best Practices

1. **Consistency**: Use defined colors, spacing, and typography
2. **Hierarchy**: Clear visual hierarchy with size and weight
3. **Whitespace**: Generous spacing for breathing room
4. **Alignment**: Grid-based alignment for all elements
5. **Feedback**: Clear hover, focus, and active states
6. **Performance**: Minimal animations, optimized images
7. **Accessibility**: Proper contrast, keyboard navigation
8. **Responsiveness**: Mobile-first, tested on all devices

## Component Examples

### Status Badge - Critical
```tsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium bg-red-50 text-red-700">
  <AlertOctagon size={14} /> Critical
</span>
```

### Metric Card
```tsx
<div className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow">
  <p className="text-sm font-medium text-gray-600 mb-2">Label</p>
  <p className="text-2xl font-bold text-gray-900">Value</p>
</div>
```

### Form Input
```tsx
<input
  type="text"
  placeholder="Placeholder"
  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
/>
```

### Primary Button
```tsx
<button className="px-4 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors">
  Action
</button>
```
